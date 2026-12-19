"""Sandboxed `/sdd` command delegation, candidate diff review, safe apply, and local commit.

Standard library only. Enforces S024-06:
- Strict command allowlist and nested-instruction rejection.
- Owner-only `~/.config/sdd-lite/telegram_cli.json` config validation.
- OS-enforced sandbox (`linux-bwrap` / `macos-sandbox-exec`) + endpoint broker with
  fail-closed preflight and no unrestricted fallback.
- Disposable `.git`-free workspace export and host-side stage-owned path validation.
- Private candidate snapshots with baseline HEAD/index/file-hash verification under
  `telegram_runtime.handoff_lock` + Autopilot `lock.d` check.
- Temporary-index local commits with hooks disabled, never staging unrelated edits.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass, field
import difflib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import tarfile
import tempfile
import time
import uuid

import telegram_runtime
from telegram_sandbox import EndpointBroker, SandboxBackend, parse_allowed_endpoints, select_backend

DELEGATED_COMMANDS = frozenset({"backlog", "init", "refine", "spec", "plan", "bug", "review"})
NATIVE_COMMANDS = frozenset({"status"})
AUTOPILOT_CONTROLS = frozenset({"status", "pause", "stop"})
VALID_BACKENDS = frozenset({"auto", "linux-bwrap", "macos-sandbox-exec"})

TELEGRAM_CHUNK_LIMIT = 3800
DEFAULT_CANDIDATE_TTL = 1800  # 30 minutes

_FORBIDDEN_ARG_PATTERNS = (
    re.compile(r"[;&|`\r\n]"),
    re.compile(r"\$\("),
    re.compile(r"(?:^|\s)/sdd\b", re.IGNORECASE),
    re.compile(r"(?:^|\s)\$sdd-lite\b", re.IGNORECASE),
    re.compile(r"(?:^|\s)/sdd-lite\b", re.IGNORECASE),
)

_FORBIDDEN_AUTH_SUBSTRINGS = (
    "/.ssh",
    "/.gitconfig",
    "docker.sock",
    "/.git",
    "/etc/shadow",
)

_STAGE_SPEC_RE = re.compile(r"^\.sdd-lite/specs/([0-9]{3}-[A-Za-z0-9._-]+)/(spec\.md|plan\.md|review\.md|pr\.md|pocs/.+)$")
_STAGE_BUG_RE = re.compile(r"^\.sdd-lite/bugs/([0-9]{3}-[A-Za-z0-9._-]+)/(bug\.md|review\.md)$")


class DelegateConfigError(ValueError):
    """Raised when telegram_cli.json is missing, insecure, or invalid."""


@dataclass
class ParsedSddCommand:
    allowed: bool
    command: str = ""
    subcommand: str = ""
    args: str = ""
    is_native: bool = False
    error: str = ""


@dataclass
class DelegateResult:
    ok: bool
    text: str
    candidate_id: str | None = None
    nonce: str | None = None
    choices: list[str] = field(default_factory=list)
    changed_paths: list[str] = field(default_factory=list)
    diff_chunks: list[str] = field(default_factory=list)
    commit_hash: str | None = None


def resolve_config_dir() -> Path:
    override = os.environ.get("SDD_TELEGRAM_CONFIG_DIR")
    if override:
        return Path(override)
    return Path.home() / ".config" / "sdd-lite"


def default_cli_config_path() -> Path:
    return resolve_config_dir() / "telegram_cli.json"


def default_candidate_dir(checkout: str | Path | None = None) -> Path:
    repo_hash = telegram_runtime.checkout_hash(checkout)
    return resolve_config_dir() / "candidates" / repo_hash


def parse_sdd_command(raw_text: str) -> ParsedSddCommand:
    """Parse and strictly validate a `/sdd ...` invocation."""
    if not isinstance(raw_text, str):
        return ParsedSddCommand(allowed=False, error="Invalid command input.")
    text = raw_text.strip()
    if text.lower().startswith("/sdd"):
        rest = text[4:]
        if rest and not rest[0].isspace():
            return ParsedSddCommand(allowed=False, error="Unsupported command.")
        text = rest.strip()
    if not text:
        return ParsedSddCommand(allowed=False, error="Empty /sdd command.")

    for pat in _FORBIDDEN_ARG_PATTERNS:
        if pat.search(text):
            return ParsedSddCommand(
                allowed=False,
                error="Rejected: nested instructions, shell metacharacters, or multiline arguments are not allowed.",
            )

    parts = text.split(None, 1)
    cmd = parts[0].lower()
    args = parts[1].strip() if len(parts) > 1 else ""

    if cmd == "code":
        return ParsedSddCommand(allowed=False, error="Rejected: `code` is excluded from Telegram control.")

    if cmd == "autopilot":
        sub_parts = args.split()
        if len(sub_parts) != 1 or sub_parts[0].lower() not in AUTOPILOT_CONTROLS:
            return ParsedSddCommand(
                allowed=False,
                error="Rejected: only `autopilot status`, `autopilot pause`, and `autopilot stop` are allowed.",
            )
        return ParsedSddCommand(
            allowed=True,
            command="autopilot",
            subcommand=sub_parts[0].lower(),
            args="",
            is_native=True,
        )

    if cmd in NATIVE_COMMANDS:
        if args:
            return ParsedSddCommand(allowed=False, error=f"Rejected: `{cmd}` does not accept arguments.")
        return ParsedSddCommand(allowed=True, command=cmd, args="", is_native=True)

    if cmd in DELEGATED_COMMANDS:
        if len(args) > 500:
            return ParsedSddCommand(allowed=False, error="Rejected: arguments exceed 500 characters.")
        return ParsedSddCommand(allowed=True, command=cmd, args=args, is_native=False)

    return ParsedSddCommand(allowed=False, error=f"Rejected: unsupported command `{cmd}`.")


def _check_owner_only_file(path: Path) -> None:
    if not os.path.lexists(path):
        raise DelegateConfigError(f"CLI config not found at {path}; configure telegram_cli.json (mode 0600) first.")
    if path.is_symlink() or not path.is_file():
        raise DelegateConfigError(f"CLI config {path} must be a regular file, not a symlink.")
    st = path.stat()
    if hasattr(os, "getuid") and st.st_uid != os.getuid():
        raise DelegateConfigError(f"CLI config {path} is not owned by the current user.")
    if stat.S_IMODE(st.st_mode) & 0o077:
        raise DelegateConfigError(f"CLI config {path} has insecure permissions ({oct(stat.S_IMODE(st.st_mode))}); require 0600.")


def load_cli_config(config_path: str | Path | None = None) -> dict:
    """Load and validate `~/.config/sdd-lite/telegram_cli.json` (mode 0600)."""
    path = Path(config_path) if config_path is not None else default_cli_config_path()
    _check_owner_only_file(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DelegateConfigError(f"Failed to parse CLI config {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise DelegateConfigError("CLI config must be a JSON object.")

    command = data.get("command")
    if not isinstance(command, list) or not command or not all(isinstance(x, str) and x for x in command):
        raise DelegateConfigError("CLI config requires non-empty `command` argv list.")

    env = data.get("env", {})
    if not isinstance(env, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in env.items()):
        raise DelegateConfigError("CLI config `env` must be an object mapping strings to strings.")

    strip_env = data.get("strip_env", [])
    if not isinstance(strip_env, list) or not all(isinstance(x, str) for x in strip_env):
        raise DelegateConfigError("CLI config `strip_env` must be a list of strings.")

    auth_paths = data.get("auth_paths")
    if not isinstance(auth_paths, list) or not all(isinstance(x, str) and x.strip() for x in auth_paths):
        raise DelegateConfigError("CLI config requires `auth_paths` list (may be empty).")
    for ap in auth_paths:
        expanded = os.path.realpath(os.path.expanduser(ap)).replace("\\", "/")
        raw_norm = ap.replace("\\", "/")
        for bad in _FORBIDDEN_AUTH_SUBSTRINGS:
            if bad in expanded or bad in raw_norm or expanded.endswith("/.git"):
                raise DelegateConfigError(f"CLI config `auth_paths` forbids sensitive path: {ap}")

    allowed_endpoints = data.get("allowed_endpoints")
    try:
        parse_allowed_endpoints(allowed_endpoints)
    except ValueError as exc:
        raise DelegateConfigError(f"CLI config `allowed_endpoints` invalid: {exc}") from exc

    backend = data.get("sandbox_backend", "auto")
    if not isinstance(backend, str) or backend not in VALID_BACKENDS:
        raise DelegateConfigError(f"CLI config `sandbox_backend` must be one of {sorted(VALID_BACKENDS)}.")

    return {
        "command": list(command),
        "env": dict(env),
        "strip_env": list(strip_env),
        "auth_paths": list(auth_paths),
        "allowed_endpoints": list(allowed_endpoints),
        "sandbox_backend": backend,
    }


def check_migration_guard(checkout: Path) -> str | None:
    marker = checkout / ".sdd-lite-migration.json"
    specs = checkout / ".specs"
    sdd = checkout / ".sdd-lite"
    if os.path.lexists(marker):
        return "Migration interrupted (.sdd-lite-migration.json exists); run `$sdd-lite init` in a terminal to resume."
    has_specs = os.path.lexists(specs)
    has_sdd = os.path.lexists(sdd)
    if has_specs and not has_sdd:
        return "Legacy `.specs/` layout detected; run `$sdd-lite init` in a terminal first."
    if has_specs and has_sdd:
        return "Layout collision: both `.specs/` and `.sdd-lite/` exist without a migration marker; resolve in a terminal."
    return None


def _strip_dot_slash(path: str) -> str:
    while path.startswith("./"):
        path = path[2:]
    return path


def _resolve_backlog_path(checkout: Path) -> str:
    ctx = checkout / ".sdd-lite" / "project-context.md"
    if ctx.is_file() and not ctx.is_symlink():
        try:
            text = ctx.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"\*\*Backlog path:\*\*\s*`([^`]+)`", text)
            if m:
                rel = _strip_dot_slash(m.group(1).strip())
                if rel and ".." not in Path(rel).parts and not rel.startswith("/"):
                    return rel
        except OSError:
            pass
    return ".sdd-lite/backlog.md"


def _find_spec_or_bug_folder(base: Path, query: str) -> Path | None:
    if not base.is_dir():
        return None
    q = query.strip().split()[0] if query.strip() else ""
    if not q:
        return None
    exact = base / q
    if exact.is_dir():
        return exact
    matches = sorted(p for p in base.iterdir() if p.is_dir() and (p.name == q or p.name.startswith(q + "-") or p.name.startswith(q)))
    return matches[0] if len(matches) == 1 else None


def check_stage_gates(command: str, args: str, checkout: Path) -> str | None:
    """Verify SDD Lite stage gates before delegating."""
    if command == "plan":
        folder = _find_spec_or_bug_folder(checkout / ".sdd-lite" / "specs", args)
        if folder is None:
            return f"Stage gate: no matching spec folder found for `plan {args}`."
        spec_file = folder / "spec.md"
        if not spec_file.is_file():
            return f"Stage gate: `{spec_file.relative_to(checkout)}` is missing."
        text = spec_file.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"\*\*Status:\*\*\s*approved\b|^Status:\s*approved\b", text, flags=re.MULTILINE):
            return f"Stage gate: `{spec_file.relative_to(checkout)}` is not approved (`Status: approved` required before `plan`)."
    elif command == "review" and args.strip():
        spec_folder = _find_spec_or_bug_folder(checkout / ".sdd-lite" / "specs", args)
        bug_folder = _find_spec_or_bug_folder(checkout / ".sdd-lite" / "bugs", args)
        if spec_folder is None and bug_folder is None:
            return f"Stage gate: no matching spec or bug folder found for `review {args}`."
    return None


def _run_git(checkout: Path, *args: str, env_override: dict[str, str] | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    if env_override:
        env.update(env_override)
    return subprocess.run(
        ["git", *args],
        cwd=str(checkout),
        env=env,
        text=True,
        capture_output=True,
        check=check,
    )


def _select_local_ref(checkout: Path, command: str) -> str:
    if command in ("spec", "bug", "refine"):
        # Prefer already-available local integration ref without fetching origin
        for ref in ("origin/main", "HEAD"):
            probe = _run_git(checkout, "rev-parse", "--verify", "--quiet", ref, check=False)
            if probe.returncode == 0:
                return ref
    return "HEAD"


def export_disposable_workspace(checkout: Path, dest: Path, local_ref: str = "HEAD") -> dict[str, bytes]:
    """Export a clean `.git`-free snapshot of tracked project files into `dest`."""
    dest.mkdir(parents=True, exist_ok=True)
    os.chmod(dest, 0o700)
    proc = subprocess.run(
        ["git", "archive", "--format=tar", local_ref],
        cwd=str(checkout),
        capture_output=True,
        check=True,
    )
    snapshot: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as tf:
        for member in tf.getmembers():
            name = _strip_dot_slash(member.name)
            if not name or name == ".git" or name.startswith(".git/"):
                continue
            parts = Path(name).parts
            if ".." in parts or name.startswith("/"):
                continue
            if member.isdir():
                (dest / name).mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                extracted = tf.extractfile(member)
                if extracted is None:
                    continue
                data = extracted.read()
                target = dest / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                snapshot[name] = data
    return snapshot


def is_path_allowed_for_command(rel_path: str, command: str, backlog_path: str) -> bool:
    """Enforce SDD Lite stage-owned artifact write boundaries."""
    norm = _strip_dot_slash(rel_path.replace("\\", "/"))
    if not norm or norm.startswith("/") or ".." in Path(norm).parts:
        return False
    if norm == ".git" or norm.startswith(".git/"):
        return False

    if command == "init":
        if norm.endswith("/pr.md") or norm == "pr.md":
            return False
        return norm in (".sdd-lite/project-context.md", ".sdd-lite/implementation.md", backlog_path)

    if command == "backlog":
        return norm in (backlog_path, ".sdd-lite/project-context.md")

    if command == "refine":
        return (
            norm in (backlog_path, ".sdd-lite/project-context.md", ".sdd-lite/implementation.md")
            or norm.startswith(".autopilot/")
            or norm.startswith(".sdd-lite/pocs/")
        )

    if command == "spec":
        if norm == ".sdd-lite/project-context.md":
            return True
        m = _STAGE_SPEC_RE.match(norm)
        return bool(m and (m.group(2) == "spec.md" or m.group(2).startswith("pocs/")))

    if command == "plan":
        m = _STAGE_SPEC_RE.match(norm)
        return bool(m and m.group(2) == "plan.md")

    if command == "bug":
        m = _STAGE_BUG_RE.match(norm)
        return bool(m and m.group(2) == "bug.md")

    if command == "review":
        ms = _STAGE_SPEC_RE.match(norm)
        if ms and ms.group(2) in ("review.md", "pr.md"):
            return True
        mb = _STAGE_BUG_RE.match(norm)
        return bool(mb and mb.group(2) == "review.md")

    return False


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str | None:
    if not os.path.lexists(path):
        return None
    if path.is_symlink():
        raise ValueError(f"Symlink encountered at host path: {path}")
    if not path.is_file():
        raise ValueError(f"Non-regular file at host path: {path}")
    return _sha256_bytes(path.read_bytes())


def validate_and_diff_workspace(
    workspace: Path,
    pre_snapshot: dict[str, bytes],
    command: str,
    backlog_path: str,
) -> tuple[bool, str, list[dict], str]:
    """Compare workspace against pre-run snapshot and enforce stage-owned path boundaries."""
    post_files: dict[str, bytes] = {}
    ws_real = os.path.realpath(workspace)
    for root, dirs, files in os.walk(workspace, followlinks=False):
        root_p = Path(root)
        for dname in list(dirs):
            dp = root_p / dname
            if dp.is_symlink():
                return False, f"Rejected: symlink directory created in workspace ({dp.relative_to(workspace)}).", [], ""
        for fname in files:
            fp = root_p / fname
            rel = fp.relative_to(workspace).as_posix()
            if fp.is_symlink():
                return False, f"Rejected: symlink created in workspace ({rel}).", [], ""
            if not os.path.realpath(fp).startswith(ws_real + os.sep):
                return False, f"Rejected: path escapes workspace ({rel}).", [], ""
            post_files[rel] = fp.read_bytes()

    all_paths = sorted(set(pre_snapshot.keys()) | set(post_files.keys()))
    changes: list[dict] = []
    diff_parts: list[str] = []

    for rel in all_paths:
        before = pre_snapshot.get(rel)
        after = post_files.get(rel)
        if before == after:
            continue
        if not is_path_allowed_for_command(rel, command, backlog_path):
            return (
                False,
                f"Rejected: proposed change to `{rel}` is outside allowed stage-owned paths for `{command}`.",
                [],
                "",
            )
        if before is None and after is not None:
            kind = "add"
        elif before is not None and after is None:
            kind = "delete"
        else:
            kind = "modify"
        changes.append({
            "path": rel,
            "kind": kind,
            "content_b64": base64.b64encode(after).decode("ascii") if after is not None else None,
            "sha256": _sha256_bytes(after) if after is not None else None,
        })
        before_lines = (before.decode("utf-8", errors="replace").splitlines(keepends=True) if before is not None else [])
        after_lines = (after.decode("utf-8", errors="replace").splitlines(keepends=True) if after is not None else [])
        udiff = "".join(
            difflib.unified_diff(
                before_lines,
                after_lines,
                fromfile=f"a/{rel}" if before is not None else "/dev/null",
                tofile=f"b/{rel}" if after is not None else "/dev/null",
            )
        )
        if udiff:
            diff_parts.append(udiff)

    return True, "", changes, "".join(diff_parts)


def chunk_text(text: str, limit: int = TELEGRAM_CHUNK_LIMIT) -> list[str]:
    if not text:
        return []
    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for line in text.splitlines(keepends=True):
        if len(line) > limit:
            if cur:
                chunks.append("".join(cur))
                cur = []
                cur_len = 0
            for i in range(0, len(line), limit):
                chunks.append(line[i : i + limit])
            continue
        if cur_len + len(line) > limit and cur:
            chunks.append("".join(cur))
            cur = [line]
            cur_len = len(line)
        else:
            cur.append(line)
            cur_len += len(line)
    if cur:
        chunks.append("".join(cur))
    return chunks


def _capture_git_baseline(checkout: Path, paths: list[str]) -> tuple[bool, str, dict]:
    head_p = _run_git(checkout, "rev-parse", "HEAD", check=False)
    if head_p.returncode != 0:
        return False, "Cannot determine git HEAD.", {}
    head = head_p.stdout.strip()

    staged_p = _run_git(checkout, "diff", "--cached", "--name-only", check=False)
    if staged_p.returncode != 0 or staged_p.stdout.strip():
        return False, "Git index must be empty (no staged changes) before candidate capture/apply/commit.", {}

    tree_p = _run_git(checkout, "write-tree", check=False)
    if tree_p.returncode != 0:
        return False, "Cannot read git index tree.", {}
    index_tree = tree_p.stdout.strip()

    path_hashes: dict[str, str | None] = {}
    for rel in paths:
        target = checkout / rel
        try:
            path_hashes[rel] = _sha256_file(target)
        except ValueError as exc:
            return False, str(exc), {}

    return True, "", {
        "base_head": head,
        "base_index_tree": index_tree,
        "base_path_hashes": path_hashes,
    }


def _candidate_path(candidate_dir: Path, candidate_id: str) -> Path:
    if not isinstance(candidate_id, str) or not re.fullmatch(r"[0-9a-f]{32}", candidate_id):
        raise ValueError("invalid candidate_id")
    return candidate_dir / f"{candidate_id}.json"


def _load_candidate(candidate_dir: Path, candidate_id: str) -> dict | None:
    try:
        path = _candidate_path(candidate_dir, candidate_id)
    except ValueError:
        return None
    if not path.is_file() or path.is_symlink():
        return None
    try:
        if hasattr(os, "getuid") and path.stat().st_uid != os.getuid():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _save_candidate(candidate_dir: Path, record: dict) -> None:
    path = _candidate_path(candidate_dir, record["candidate_id"])
    telegram_runtime.atomic_write_json(path, record, mode=0o600)


def _invalidate_candidate(candidate_dir: Path, candidate_id: str, status: str = "rejected") -> None:
    rec = _load_candidate(candidate_dir, candidate_id)
    if rec is not None:
        rec["status"] = status
        rec["changes"] = []
        rec["nonce"] = ""
        rec["commit_nonce"] = ""
        _save_candidate(candidate_dir, rec)
        try:
            _candidate_path(candidate_dir, candidate_id).unlink(missing_ok=True)
        except OSError:
            pass


def cleanup_candidates(candidate_dir: str | Path, *, now: float | None = None) -> int:
    cdir = Path(candidate_dir)
    if not cdir.is_dir():
        return 0
    ts = time.time() if now is None else float(now)
    removed = 0
    for child in list(cdir.glob("*.json")):
        try:
            data = json.loads(child.read_text(encoding="utf-8"))
            if data.get("status") in ("committed", "kept_uncommitted", "rejected", "expired") or ts >= float(data.get("expires_at", 0)):
                child.unlink(missing_ok=True)
                removed += 1
        except (OSError, ValueError):
            child.unlink(missing_ok=True)
            removed += 1
    return removed


def cleanup_all_candidates(candidate_dir: str | Path) -> int:
    cdir = Path(candidate_dir)
    if not cdir.is_dir():
        return 0
    removed = 0
    for child in list(cdir.glob("*.json")):
        child.unlink(missing_ok=True)
        removed += 1
    return removed


def _build_cli_argv(template: list[str], command: str, args: str, workspace: Path) -> list[str]:
    prompt = f"$sdd-lite {command} {args}".strip()
    repl = {
        "{command}": command,
        "{args}": args,
        "{prompt}": prompt,
        "{workspace}": str(workspace),
    }
    out: list[str] = []
    for token in template:
        val = token
        for k, v in repl.items():
            if k in val:
                val = val.replace(k, v)
        out.append(val)
    return out


def _build_sanitized_env(cli_config: dict) -> dict[str, str]:
    env = dict(os.environ)
    for key in cli_config.get("strip_env", []):
        env.pop(key, None)
    # Never expose Telegram bot token or daemon secrets to the delegated CLI
    for key in list(env.keys()):
        if key.startswith("TELEGRAM_") or key == "SDD_TELEGRAM_TOKEN":
            env.pop(key, None)
    env.update(cli_config.get("env", {}))
    return env


def run_delegated_command(
    raw_text: str,
    *,
    checkout: str | Path | None = None,
    config_path: str | Path | None = None,
    candidate_dir: str | Path | None = None,
    state_dir: str | Path | None = None,
    backend: SandboxBackend | None = None,
    timeout: float = 120.0,
    now: float | None = None,
) -> DelegateResult:
    """Execute an allowlisted `/sdd` command inside the OS-enforced sandbox."""
    parsed = parse_sdd_command(raw_text)
    if not parsed.allowed:
        return DelegateResult(ok=False, text=parsed.error)
    if parsed.is_native:
        return DelegateResult(ok=False, text=f"`{parsed.command}` is a native daemon operation, not a delegated CLI command.")

    repo = Path(telegram_runtime.canonical_checkout(checkout))
    cdir = Path(candidate_dir) if candidate_dir is not None else default_candidate_dir(repo)
    cleanup_candidates(cdir, now=now)

    if parsed.command != "init":
        mig_err = check_migration_guard(repo)
        if mig_err:
            return DelegateResult(ok=False, text=mig_err)

    gate_err = check_stage_gates(parsed.command, parsed.args, repo)
    if gate_err:
        return DelegateResult(ok=False, text=gate_err)

    try:
        cli_config = load_cli_config(config_path)
    except DelegateConfigError as exc:
        return DelegateResult(ok=False, text=f"Delegation unavailable: {exc}")

    selected_backend = backend
    if selected_backend is None:
        selected_backend, sel_err = select_backend(cli_config)
        if selected_backend is None:
            return DelegateResult(ok=False, text=sel_err)

    ok_pre, pre_err = selected_backend.preflight_check(cli_config)
    if not ok_pre:
        return DelegateResult(ok=False, text=pre_err or "unsupported-backend: sandbox preflight failed")

    backlog_path = _resolve_backlog_path(repo)
    local_ref = _select_local_ref(repo, parsed.command)

    with tempfile.TemporaryDirectory(prefix="sdd-delegate-") as td:
        td_path = Path(td)
        os.chmod(td_path, 0o700)
        ws = td_path / "workspace"
        pre_snapshot = export_disposable_workspace(repo, ws, local_ref=local_ref)

        use_uds = selected_backend.name == "linux-bwrap"
        uds_path = (td_path / "broker" / "broker.sock") if use_uds else None
        with EndpointBroker(
            cli_config["allowed_endpoints"],
            bind_tcp=("127.0.0.1", 0),
            bind_uds=uds_path,
        ) as brk:
            assert brk.tcp_address is not None
            broker_url = f"http://{brk.tcp_address[0]}:{brk.tcp_address[1]}"
            argv = _build_cli_argv(cli_config["command"], parsed.command, parsed.args, ws)
            run_env = _build_sanitized_env(cli_config)
            run_env["SDD_LOCAL_REF"] = local_ref
            run_env["SDD_OFFLINE_ORIGIN"] = "1"
            sb_res = selected_backend.run(
                argv=argv,
                workspace=ws,
                cli_config=cli_config,
                env=run_env,
                broker_url=broker_url,
                broker_uds=brk.uds_path,
                timeout=timeout,
            )

        output = (sb_res.stdout or "").strip()
        err_out = (sb_res.stderr or "").strip()
        if sb_res.timed_out:
            return DelegateResult(ok=False, text="Delegated command timed out inside sandbox.")
        if sb_res.returncode != 0:
            detail = err_out or output or f"exit code {sb_res.returncode}"
            return DelegateResult(ok=False, text=f"Delegated command failed: {detail}")

        valid, v_err, changes, diff_text = validate_and_diff_workspace(ws, pre_snapshot, parsed.command, backlog_path)
        if not valid:
            return DelegateResult(ok=False, text=v_err)

    if not changes:
        return DelegateResult(ok=True, text=output or f"`{parsed.command}` completed with no file changes.")

    changed_paths = [c["path"] for c in changes]
    base_ok, base_err, baseline = _capture_git_baseline(repo, changed_paths)
    if not base_ok:
        return DelegateResult(ok=False, text=f"Cannot prepare candidate: {base_err}")

    ts = time.time() if now is None else float(now)
    cid = uuid.uuid4().hex
    nonce = secrets.token_urlsafe(16)
    diff_chunks = chunk_text(diff_text)
    record = {
        "version": 1,
        "candidate_id": cid,
        "command": parsed.command,
        "args": parsed.args,
        "checkout": str(repo),
        "status": "pending_apply",
        "nonce": nonce,
        "commit_nonce": "",
        "base_head": baseline["base_head"],
        "base_index_tree": baseline["base_index_tree"],
        "base_path_hashes": baseline["base_path_hashes"],
        "applied_path_hashes": {},
        "changes": changes,
        "changed_paths": changed_paths,
        "created_at": ts,
        "expires_at": ts + DEFAULT_CANDIDATE_TTL,
    }
    _save_candidate(cdir, record)

    summary_lines = [output] if output else []
    summary_lines.append("Changed paths:\n" + "\n".join(f"- {p}" for p in changed_paths))
    return DelegateResult(
        ok=True,
        text="\n\n".join(summary_lines),
        candidate_id=cid,
        nonce=nonce,
        choices=["Apply", "Reject"],
        changed_paths=changed_paths,
        diff_chunks=diff_chunks,
    )


def apply_candidate(
    candidate_id: str,
    nonce: str,
    *,
    checkout: str | Path | None = None,
    candidate_dir: str | Path | None = None,
    state_dir: str | Path | None = None,
    now: float | None = None,
) -> DelegateResult:
    """Apply a reviewed candidate patch atomically under the shared checkout handoff lock."""
    repo = Path(telegram_runtime.canonical_checkout(checkout))
    cdir = Path(candidate_dir) if candidate_dir is not None else default_candidate_dir(repo)
    rec = _load_candidate(cdir, candidate_id)
    if rec is None:
        return DelegateResult(ok=False, text="Candidate not found or already cleaned up.")
    ts = time.time() if now is None else float(now)
    if ts >= float(rec.get("expires_at", 0)):
        _invalidate_candidate(cdir, candidate_id, "expired")
        return DelegateResult(ok=False, text="Candidate expired; re-run the command.")
    if rec.get("status") != "pending_apply" or not nonce or rec.get("nonce") != nonce:
        return DelegateResult(ok=False, text="Stale, duplicate, or invalid Apply confirmation.")
    if rec.get("checkout") != str(repo):
        return DelegateResult(ok=False, text="Candidate checkout mismatch.")

    with telegram_runtime.handoff_lock(repo, state_dir):
        if telegram_runtime.is_autopilot_locked(repo, state_dir):
            return DelegateResult(ok=False, text="Refused: Autopilot lock is currently held for this checkout.")

        base_ok, base_err, current = _capture_git_baseline(repo, rec["changed_paths"])
        if not base_ok:
            return DelegateResult(ok=False, text=f"Refused: {base_err}")
        if current["base_head"] != rec["base_head"]:
            return DelegateResult(ok=False, text="Refused: git HEAD changed since candidate was reviewed.")
        if current["base_index_tree"] != rec["base_index_tree"]:
            return DelegateResult(ok=False, text="Refused: git index changed since candidate was reviewed.")
        if current["base_path_hashes"] != rec["base_path_hashes"]:
            return DelegateResult(ok=False, text="Refused: one or more affected files changed since review.")

        applied_hashes: dict[str, str | None] = {}
        for change in rec["changes"]:
            rel = change["path"]
            target = repo / rel
            if os.path.lexists(target) and target.is_symlink():
                return DelegateResult(ok=False, text=f"Refused: target path is a symlink ({rel}).")
            if change["kind"] == "delete":
                target.unlink(missing_ok=True)
                applied_hashes[rel] = None
            else:
                raw = base64.b64decode(change["content_b64"].encode("ascii"))
                target.parent.mkdir(parents=True, exist_ok=True)
                fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=str(target.parent))
                tmp_p = Path(tmp_name)
                try:
                    with os.fdopen(fd, "wb") as handle:
                        handle.write(raw)
                        handle.flush()
                        os.fsync(handle.fileno())
                    os.replace(tmp_p, target)
                except BaseException:
                    tmp_p.unlink(missing_ok=True)
                    raise
                applied_hashes[rel] = _sha256_bytes(raw)

        commit_nonce = secrets.token_urlsafe(16)
        rec["status"] = "applied"
        rec["nonce"] = ""  # invalidate apply nonce (single-use)
        rec["commit_nonce"] = commit_nonce
        rec["applied_path_hashes"] = applied_hashes
        _save_candidate(cdir, rec)

    return DelegateResult(
        ok=True,
        text="Applied reviewed changes (uncommitted). Choose Commit or Keep uncommitted.",
        candidate_id=candidate_id,
        nonce=commit_nonce,
        choices=["Commit", "Keep uncommitted"],
        changed_paths=list(rec["changed_paths"]),
    )


def commit_candidate(
    candidate_id: str,
    nonce: str,
    *,
    checkout: str | Path | None = None,
    candidate_dir: str | Path | None = None,
    state_dir: str | Path | None = None,
    commit_message: str | None = None,
    now: float | None = None,
) -> DelegateResult:
    """Create one local commit of ONLY the exact reviewed candidate paths using a temporary index."""
    repo = Path(telegram_runtime.canonical_checkout(checkout))
    cdir = Path(candidate_dir) if candidate_dir is not None else default_candidate_dir(repo)
    rec = _load_candidate(cdir, candidate_id)
    if rec is None:
        return DelegateResult(ok=False, text="Candidate not found or already finalized.")
    ts = time.time() if now is None else float(now)
    if ts >= float(rec.get("expires_at", 0)):
        _invalidate_candidate(cdir, candidate_id, "expired")
        return DelegateResult(ok=False, text="Commit confirmation expired; user work left intact.")
    if rec.get("status") != "applied" or not nonce or rec.get("commit_nonce") != nonce:
        return DelegateResult(ok=False, text="Stale, duplicate, or invalid Commit confirmation.")
    if rec.get("checkout") != str(repo):
        _invalidate_candidate(cdir, candidate_id)
        return DelegateResult(ok=False, text="Candidate checkout mismatch; confirmation invalidated.")

    with telegram_runtime.handoff_lock(repo, state_dir):
        if telegram_runtime.is_autopilot_locked(repo, state_dir):
            _invalidate_candidate(cdir, candidate_id)
            return DelegateResult(ok=False, text="Refused: Autopilot lock acquired; confirmation invalidated, work left intact.")

        base_ok, base_err, current = _capture_git_baseline(repo, rec["changed_paths"])
        if not base_ok:
            _invalidate_candidate(cdir, candidate_id)
            return DelegateResult(ok=False, text=f"Refused: {base_err}; confirmation invalidated, work left intact.")
        if current["base_head"] != rec["base_head"]:
            _invalidate_candidate(cdir, candidate_id)
            return DelegateResult(ok=False, text="Refused: git HEAD changed; confirmation invalidated, work left intact.")
        if current["base_index_tree"] != rec["base_index_tree"]:
            _invalidate_candidate(cdir, candidate_id)
            return DelegateResult(ok=False, text="Refused: git index changed; confirmation invalidated, work left intact.")
        if current["base_path_hashes"] != rec["applied_path_hashes"]:
            _invalidate_candidate(cdir, candidate_id)
            return DelegateResult(ok=False, text="Refused: one or more candidate files changed after Apply; confirmation invalidated, work left intact.")

        # Stage ONLY explicit reviewed paths in a temporary index; never git add -A; hooks disabled.
        with tempfile.TemporaryDirectory(prefix="sdd-tmp-index-") as td:
            tmp_index = str(Path(td) / "index")
            idx_env = {"GIT_INDEX_FILE": tmp_index}
            _run_git(repo, "read-tree", rec["base_head"], env_override=idx_env)

            for change in rec["changes"]:
                rel = change["path"]
                if change["kind"] == "delete":
                    _run_git(repo, "update-index", "--force-remove", "--", rel, env_override=idx_env)
                else:
                    _run_git(repo, "update-index", "--add", "--", rel, env_override=idx_env)

            staged_names = sorted(
                line.strip()
                for line in _run_git(repo, "diff", "--cached", "--name-only", rec["base_head"], env_override=idx_env).stdout.splitlines()
                if line.strip()
            )
            expected_names = sorted(rec["changed_paths"])
            if staged_names != expected_names:
                _invalidate_candidate(cdir, candidate_id)
                return DelegateResult(
                    ok=False,
                    text="Refused: staged diff paths do not match reviewed candidate; confirmation invalidated.",
                )

            # Verify staged blob contents match reviewed candidate SHA-256 exactly
            for change in rec["changes"]:
                rel = change["path"]
                if change["kind"] == "delete":
                    ls_p = _run_git(repo, "ls-files", "--", rel, env_override=idx_env, check=False)
                    if ls_p.stdout.strip():
                        _invalidate_candidate(cdir, candidate_id)
                        return DelegateResult(ok=False, text=f"Refused: deletion mismatch for {rel}; confirmation invalidated.")
                else:
                    blob_p = subprocess.run(
                        ["git", "cat-file", "blob", f":0:{rel}"],
                        cwd=str(repo),
                        env={**os.environ, **idx_env},
                        capture_output=True,
                        check=False,
                    )
                    if blob_p.returncode != 0 or _sha256_bytes(blob_p.stdout) != change["sha256"]:
                        _invalidate_candidate(cdir, candidate_id)
                        return DelegateResult(ok=False, text=f"Refused: staged content hash mismatch for {rel}; confirmation invalidated.")

            new_tree = _run_git(repo, "write-tree", env_override=idx_env).stdout.strip()
            msg = commit_message or f"docs(sdd): apply reviewed {rec['command']} changes"
            # git commit-tree never executes hooks and never pushes
            commit_hash = _run_git(
                repo,
                "-c",
                "core.hooksPath=/dev/null",
                "commit-tree",
                new_tree,
                "-p",
                rec["base_head"],
                "-m",
                msg,
            ).stdout.strip()
            # Compare-and-swap HEAD update
            upd = _run_git(repo, "update-ref", "HEAD", commit_hash, rec["base_head"], check=False)
            if upd.returncode != 0:
                _invalidate_candidate(cdir, candidate_id)
                return DelegateResult(ok=False, text="Refused: concurrent HEAD update detected; confirmation invalidated.")

            # Refresh ONLY the committed paths in the real index so unrelated edits stay untouched
            _run_git(repo, "reset", "--mixed", "HEAD", "--", *rec["changed_paths"], check=False)

        _invalidate_candidate(cdir, candidate_id, "committed")

    return DelegateResult(
        ok=True,
        text=f"Committed reviewed changes locally as {commit_hash[:12]}.",
        candidate_id=candidate_id,
        changed_paths=list(rec["changed_paths"]),
        commit_hash=commit_hash,
    )


def keep_uncommitted(
    candidate_id: str,
    nonce: str,
    *,
    candidate_dir: str | Path,
) -> DelegateResult:
    cdir = Path(candidate_dir)
    rec = _load_candidate(cdir, candidate_id)
    if rec is None or rec.get("status") != "applied" or not nonce or rec.get("commit_nonce") != nonce:
        return DelegateResult(ok=False, text="Stale or invalid Keep uncommitted confirmation.")
    _invalidate_candidate(cdir, candidate_id, "kept_uncommitted")
    return DelegateResult(ok=True, text="Kept applied changes uncommitted; candidate cleaned up.", candidate_id=candidate_id)


def reject_candidate(
    candidate_id: str,
    nonce: str,
    *,
    candidate_dir: str | Path,
) -> DelegateResult:
    cdir = Path(candidate_dir)
    rec = _load_candidate(cdir, candidate_id)
    if rec is None or rec.get("status") != "pending_apply" or not nonce or rec.get("nonce") != nonce:
        return DelegateResult(ok=False, text="Stale or invalid Reject confirmation.")
    _invalidate_candidate(cdir, candidate_id, "rejected")
    return DelegateResult(ok=True, text="Candidate rejected and temporary data removed.", candidate_id=candidate_id)
