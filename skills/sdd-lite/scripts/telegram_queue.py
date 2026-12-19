#!/usr/bin/env python3
"""Durable host-side Telegram backlog idea queue and crash-safe flush (S024-05).

Standard library only. Queues validated ideas outside the checkout under
~/.config/sdd-lite/queues/<repo-hash>.json and flushes them to the configured
in-project backlog under the shared checkout handoff lock.
"""

from __future__ import annotations

import contextlib
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from typing import Any, Callable
import uuid

import telegram_runtime


MAX_IDEA_LENGTH = 1000
QUEUE_VERSION = 1
_QUEUE_ID_RE = re.compile(r"<!--\s*sdd-queue-id:\s*([0-9a-fA-F-]+)\s*-->")
_ITEM_NUM_RE = re.compile(r"(?m)^###\s+(\d{3})-")


def resolve_config_dir(config_dir: str | Path | None = None) -> Path:
    if config_dir is not None:
        return Path(config_dir)
    override = os.environ.get("SDD_TELEGRAM_CONFIG_DIR")
    if override:
        return Path(override)
    return Path.home() / ".config" / "sdd-lite"


def queue_path_for(checkout: str | Path, config_dir: str | Path | None = None) -> Path:
    repo_hash = telegram_runtime.checkout_hash(checkout)
    return resolve_config_dir(config_dir) / "queues" / f"{repo_hash}.json"


def _utc_now_iso(now: float | None = None) -> str:
    ts = time.time() if now is None else float(now)
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ensure_private_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(path, 0o700)
    except OSError:
        pass


def _atomic_write_text(path: Path, content: str, mode: int | None = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        if mode is not None:
            os.fchmod(fd, mode)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


@contextlib.contextmanager
def _queue_lock(qpath: Path):
    _ensure_private_dir(qpath.parent)
    lock_path = qpath.with_suffix(".lock")
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        os.fchmod(fd, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def _read_queue_locked(qpath: Path, repo_hash: str) -> dict[str, Any]:
    if not qpath.exists():
        return {"version": QUEUE_VERSION, "repo_hash": repo_hash, "items": []}
    if qpath.is_symlink() or not qpath.is_file():
        raise PermissionError(f"Unsafe queue path: {qpath}")
    raw = json.loads(qpath.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("items"), list):
        return {"version": QUEUE_VERSION, "repo_hash": repo_hash, "items": []}
    return {
        "version": QUEUE_VERSION,
        "repo_hash": raw.get("repo_hash", repo_hash),
        "items": [it for it in raw["items"] if isinstance(it, dict) and it.get("id") and it.get("text")],
    }


def _write_queue_locked(qpath: Path, data: dict[str, Any]) -> None:
    _atomic_write_text(qpath, json.dumps(data, indent=2) + "\n", mode=0o600)


def validate_idea_text(raw_text: str) -> tuple[bool, str]:
    if not isinstance(raw_text, str):
        return False, "Idea text must be a non-empty string."
    cleaned = " ".join(raw_text.strip().split())
    if not cleaned:
        return False, "Usage: /backlog <idea> (non-empty text required)."
    if len(cleaned) > MAX_IDEA_LENGTH:
        return False, f"Idea text is too long ({len(cleaned)} > {MAX_IDEA_LENGTH} characters)."
    return True, cleaned


def enqueue_idea(
    checkout: str | Path,
    raw_text: str,
    *,
    config_dir: str | Path | None = None,
    now: float | None = None,
) -> dict[str, Any]:
    """Validate and durably queue an idea outside the checkout."""
    ok, cleaned_or_err = validate_idea_text(raw_text)
    if not ok:
        return {"ok": False, "error": cleaned_or_err}

    repo = telegram_runtime.canonical_checkout(checkout)
    repo_hash = telegram_runtime.compute_repo_hash(repo) if hasattr(telegram_runtime, "compute_repo_hash") else telegram_runtime.checkout_hash(repo)
    qpath = queue_path_for(repo, config_dir)
    item_id = uuid.uuid4().hex
    entry = {
        "id": item_id,
        "text": cleaned_or_err,
        "created_at": _utc_now_iso(now),
    }

    with _queue_lock(qpath):
        data = _read_queue_locked(qpath, repo_hash)
        data["items"].append(entry)
        _write_queue_locked(qpath, data)
        count = len(data["items"])

    return {
        "ok": True,
        "id": item_id,
        "text": cleaned_or_err,
        "count": count,
        "queue_path": str(qpath),
    }


def list_queued_ideas(checkout: str | Path, *, config_dir: str | Path | None = None) -> list[dict[str, Any]]:
    repo = telegram_runtime.canonical_checkout(checkout)
    repo_hash = telegram_runtime.checkout_hash(repo)
    qpath = queue_path_for(repo, config_dir)
    if not qpath.exists():
        return []
    with _queue_lock(qpath):
        return list(_read_queue_locked(qpath, repo_hash)["items"])


def _check_migration_guard(repo: Path) -> str | None:
    if os.path.lexists(repo / ".sdd-lite-migration.json"):
        return "Migration interrupted (.sdd-lite-migration.json exists); run $sdd-lite init to resume."
    has_specs = os.path.lexists(repo / ".specs")
    has_sdd = os.path.lexists(repo / ".sdd-lite")
    if has_specs and not has_sdd:
        return "Legacy .specs/ layout detected; run $sdd-lite init first."
    if has_specs and has_sdd:
        return "Layout collision: both .specs/ and .sdd-lite/ exist."
    return None


def resolve_backlog_target(checkout: str | Path) -> tuple[bool, Path | None, str, str | None]:
    """Resolve and validate the configured in-project backlog path."""
    repo = Path(telegram_runtime.canonical_checkout(checkout))
    mig_err = _check_migration_guard(repo)
    if mig_err:
        return False, None, "", mig_err

    ctx_path = repo / ".sdd-lite" / "project-context.md"
    rel_path = ".sdd-lite/backlog.md"
    if ctx_path.is_file() and not ctx_path.is_symlink():
        text = ctx_path.read_text(encoding="utf-8", errors="replace")
        if re.search(r"(?im)^-\s*\*\*Project backlog:\*\*\s*disabled\b", text):
            return False, None, "", "Project backlog is disabled in .sdd-lite/project-context.md."
        m = re.search(r"(?im)^-\s*\*\*Backlog path:\*\*\s*`?([^`\n]+?)`?\s*$", text)
        if m:
            rel_path = m.group(1).strip()

    if not rel_path or rel_path.startswith("/") or ".." in Path(rel_path).parts:
        return False, None, rel_path, f"Unsafe backlog path: {rel_path}"

    target = repo / rel_path
    if not os.path.lexists(target):
        return False, None, rel_path, f"Backlog file missing: {rel_path}"
    if target.is_symlink() or not target.is_file():
        return False, None, rel_path, f"Unsafe backlog target (not a regular file): {rel_path}"

    resolved = Path(os.path.realpath(target))
    repo_real = Path(os.path.realpath(repo))
    try:
        resolved.relative_to(repo_real)
    except ValueError:
        return False, None, rel_path, f"Backlog path escapes checkout: {rel_path}"

    if not os.access(resolved, os.R_OK | os.W_OK):
        return False, None, rel_path, f"Backlog file is not readable/writable: {rel_path}"

    return True, resolved, rel_path, None


def extract_queue_ids_in_backlog(backlog_text: str) -> set[str]:
    return {m.group(1).lower() for m in _QUEUE_ID_RE.finditer(backlog_text)}


def next_backlog_id(backlog_text: str) -> int:
    nums = [int(m.group(1)) for m in _ITEM_NUM_RE.finditer(backlog_text)]
    return (max(nums) + 1) if nums else 1


def slugify_idea(text: str) -> str:
    words = re.findall(r"[a-z0-9]+", text.lower())
    slug = "-".join(words[:5])[:40].strip("-")
    return slug or "idea"


def format_backlog_entry(item_num: int, item: dict[str, Any]) -> str:
    slug = slugify_idea(item["text"])
    qid = item["id"]
    return (
        f"### {item_num:03d}-{slug} · `pending`\n\n"
        f"<!-- sdd-queue-id: {qid} -->\n"
        f"- **Need:** {item['text']}\n"
        f"- **Open:** None.\n"
    )


def _is_worktree_clean(repo: Path) -> tuple[bool, str]:
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"git status failed: {exc}"
    if res.returncode != 0:
        return False, res.stderr.strip() or f"git status exited {res.returncode}"
    if res.stdout.strip():
        return False, "uncommitted changes in worktree"
    return True, ""


def _remove_ids_from_queue(qpath: Path, repo_hash: str, ids_to_remove: set[str]) -> int:
    if not ids_to_remove:
        return 0
    with _queue_lock(qpath):
        data = _read_queue_locked(qpath, repo_hash)
        before = len(data["items"])
        data["items"] = [it for it in data["items"] if it["id"].lower() not in ids_to_remove]
        removed = before - len(data["items"])
        if removed > 0:
            _write_queue_locked(qpath, data)
        return removed


def flush_queue_if_eligible(
    checkout: str | Path,
    *,
    config_dir: str | Path | None = None,
    host_run: str | Path | None = None,
    state_dir: str | Path | None = None,
    on_after_backlog_write: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Flush queued ideas to the project backlog when safe under the handoff lock."""
    repo = Path(telegram_runtime.canonical_checkout(checkout))
    repo_hash = telegram_runtime.checkout_hash(repo)
    qpath = queue_path_for(repo, config_dir)

    if not qpath.exists():
        return {"status": "empty", "flushed": 0, "recovered": 0}

    with _queue_lock(qpath):
        initial_items = list(_read_queue_locked(qpath, repo_hash)["items"])
    if not initial_items:
        return {"status": "empty", "flushed": 0, "recovered": 0}

    with telegram_runtime.handoff_lock(repo, state_dir):
        if telegram_runtime.is_autopilot_locked(repo, state_dir):
            run_state = telegram_runtime.read_run_state(repo, host_run)
            if not (run_state and run_state.get("safe_point") is True):
                return {"status": "deferred", "reason": "autopilot_active", "flushed": 0, "recovered": 0}

        with _queue_lock(qpath):
            items = list(_read_queue_locked(qpath, repo_hash)["items"])
        if not items:
            return {"status": "empty", "flushed": 0, "recovered": 0}

        ok_target, backlog_path, rel_path, target_err = resolve_backlog_target(repo)
        if not ok_target or backlog_path is None:
            return {"status": "error", "reason": target_err or "backlog unavailable", "flushed": 0, "recovered": 0}

        backlog_text = backlog_path.read_text(encoding="utf-8")
        present_ids = extract_queue_ids_in_backlog(backlog_text)
        recovered = _remove_ids_from_queue(
            qpath,
            repo_hash,
            {it["id"].lower() for it in items if it["id"].lower() in present_ids},
        )
        pending = [it for it in items if it["id"].lower() not in present_ids]
        if not pending:
            return {
                "status": "recovered",
                "flushed": 0,
                "recovered": recovered,
                "backlog_path": rel_path,
            }

        clean, dirty_reason = _is_worktree_clean(repo)
        if not clean:
            return {
                "status": "dirty",
                "reason": dirty_reason,
                "flushed": 0,
                "recovered": recovered,
                "pending": len(pending),
                "backlog_path": rel_path,
            }

        next_num = next_backlog_id(backlog_text)
        entries = []
        for idx, item in enumerate(pending):
            entries.append(format_backlog_entry(next_num + idx, item))

        prefix = backlog_text.rstrip("\n")
        separator = "\n\n" if prefix else ""
        new_backlog_text = prefix + separator + "\n".join(entries)
        mode = backlog_path.stat().st_mode & 0o777
        _atomic_write_text(backlog_path, new_backlog_text, mode=mode)

        if on_after_backlog_write is not None:
            on_after_backlog_write()

        confirmed_ids = extract_queue_ids_in_backlog(backlog_path.read_text(encoding="utf-8"))
        flushed_ids = [it["id"] for it in pending if it["id"].lower() in confirmed_ids]
        _remove_ids_from_queue(qpath, repo_hash, {fid.lower() for fid in flushed_ids})

    return {
        "status": "flushed",
        "flushed": len(flushed_ids),
        "recovered": recovered,
        "flushed_ids": flushed_ids,
        "backlog_path": rel_path,
    }
