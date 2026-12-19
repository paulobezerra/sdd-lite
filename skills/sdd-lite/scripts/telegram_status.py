#!/usr/bin/env python3
"""Read-only, AI-free live status reader for SDD Lite Telegram control (S024-03)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

SNAPSHOT_STALE_SECONDS = 180
QUOTA_STALE_SECONDS = 3600
DEFAULT_TIMEOUT = 10
DEFAULT_TAIL_LINES = 20
DEFAULT_COMMIT_LIMIT = 5
MAX_SNAPSHOT_BYTES = 262144
MAX_LOGBOOK_BYTES = 2097152

_QUOTA_ARROW_RE = re.compile(
    r"^-\s+(?P<time>\d{2}:\d{2}:\d{2})\s+.*?\[(?P<cli>[^\s\]]+)(?:\s+(?P<model>[^\]]+))?\]:\s+\d+s,\s+quota\s+(?P<before>\S+)\s+->\s+(?P<after>\S+)"
)
_QUOTA_UNREADABLE_RE = re.compile(
    r"^-\s+(?P<time>\d{2}:\d{2}:\d{2})\s+quota unreadable for\s+(?P<cli>[^:]+):\s*(?P<reason>.*)$"
)
_HOST_EVENT_TS_RE = re.compile(r"^-\s+(\d{2}:\d{2}:\d{2})\s+(.*)$")

_CONTAINER_READER_SCRIPT = r"""
import json, pathlib, re

run_dir = pathlib.Path("/run")
snap_path = run_dir / "status-snapshot.json"
log_path = run_dir / "logbook.md"

out = {
    "snapshot_exists": False,
    "snapshot_raw": None,
    "snapshot_error": None,
    "logbook_exists": False,
    "logbook_tail": [],
    "logbook_quota_lines": [],
    "logbook_error": None,
}

if snap_path.is_file():
    out["snapshot_exists"] = True
    try:
        raw = snap_path.read_bytes()[:262144]
        out["snapshot_raw"] = raw.decode("utf-8", errors="replace")
    except OSError as exc:
        out["snapshot_error"] = str(exc)

if log_path.is_file():
    out["logbook_exists"] = True
    try:
        raw = log_path.read_bytes()
        if len(raw) > 2097152:
            raw = raw[-2097152:]
        lines = raw.decode("utf-8", errors="replace").splitlines()
        out["logbook_tail"] = lines[-20:]
        quota_pat = re.compile(r"(?:,\s*quota\s+|quota unreadable for\s+)")
        out["logbook_quota_lines"] = [ln for ln in lines if quota_pat.search(ln)][-50:]
    except OSError as exc:
        out["logbook_error"] = str(exc)

print(json.dumps(out))
""".strip()


def _default_run_cmd(cmd: list[str], *, cwd: Path | None = None, timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _default_now() -> datetime:
    return datetime.now(timezone.utc)


def _format_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso_utc(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def repo_hash(project_dir: Path) -> str:
    """Match host-deliver.sh canonical checkout hash (first 12 hex chars of SHA-256)."""
    canonical = str(project_dir.resolve())
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]


def resolve_host_run_dir(project_dir: Path, host_run_dir: Path | str | None = None) -> Path:
    if host_run_dir is not None:
        return Path(host_run_dir)
    env_dir = os.environ.get("SDD_HOST_RUN")
    if env_dir:
        return Path(env_dir)
    return Path(tempfile.gettempdir()) / f"sdd-lite-host-{repo_hash(project_dir)}"


def _strip_yaml_scalar(raw: str) -> str:
    text = raw.split("#", 1)[0].strip()
    if len(text) >= 2 and ((text[0] == '"' and text[-1] == '"') or (text[0] == "'" and text[-1] == "'")):
        return text[1:-1]
    return text


def _parse_compose_yaml_fallback(compose_path: Path, project_dir: Path) -> dict[str, Any]:
    """Minimal Compose YAML parser for name, service image, and /workspace/run volume."""
    text = compose_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    project_name: str | None = None
    section: str | None = None
    current_service: str | None = None
    in_service_volumes = False
    current_volume: str | None = None

    services: dict[str, dict[str, Any]] = {}
    volumes: dict[str, dict[str, Any]] = {}

    for raw_line in lines:
        stripped = raw_line.split("#", 1)[0].rstrip()
        if not stripped.strip():
            continue
        indent = len(stripped) - len(stripped.lstrip(" "))
        content = stripped.strip()

        if indent == 0:
            current_service = None
            in_service_volumes = False
            current_volume = None
            if content.startswith("name:"):
                project_name = _strip_yaml_scalar(content[5:])
                section = None
            elif content == "services:":
                section = "services"
            elif content == "volumes:":
                section = "volumes"
            else:
                section = None
            continue

        if section == "services":
            if indent == 2 and content.endswith(":"):
                current_service = content[:-1].strip()
                services.setdefault(current_service, {"image": None, "volumes": []})
                in_service_volumes = False
            elif current_service and indent == 4:
                in_service_volumes = False
                if content.startswith("image:"):
                    services[current_service]["image"] = _strip_yaml_scalar(content[6:])
                elif content == "volumes:":
                    in_service_volumes = True
            elif current_service and in_service_volumes and indent >= 6 and content.startswith("- "):
                services[current_service]["volumes"].append(_strip_yaml_scalar(content[2:]))
        elif section == "volumes":
            if indent == 2 and content.endswith(":"):
                current_volume = content[:-1].strip()
                volumes.setdefault(current_volume, {"name": None})
            elif current_volume and indent >= 4 and content.startswith("name:"):
                volumes[current_volume]["name"] = _strip_yaml_scalar(content[5:])

    if not project_name:
        project_name = re.sub(r"[^a-z0-9_-]", "", project_dir.resolve().name.lower()) or "autopilot"

    chosen_svc: str | None = None
    vol_key: str | None = None
    for svc_name, svc_data in services.items():
        for spec in svc_data["volumes"]:
            parts = spec.split(":")
            if len(parts) >= 2 and parts[1] == "/workspace/run":
                chosen_svc = svc_name
                vol_key = parts[0]
                break
        if chosen_svc:
            break

    if not chosen_svc and "agent" in services:
        chosen_svc = "agent"
    if not vol_key and "run" in volumes:
        vol_key = "run"

    if not chosen_svc or not vol_key:
        return {
            "available": False,
            "volume": None,
            "image": None,
            "project_name": project_name,
            "error": "compose configuration does not define a /workspace/run volume",
        }

    explicit_vol = volumes.get(vol_key, {}).get("name")
    volume_name = explicit_vol or f"{project_name}_{vol_key}"
    image_name = services[chosen_svc].get("image") or f"{project_name}-{chosen_svc}"
    return {
        "available": True,
        "volume": volume_name,
        "image": image_name,
        "project_name": project_name,
        "error": None,
    }


def resolve_compose_target(
    project_dir: Path,
    compose_file: Path | None = None,
    *,
    run_cmd: Callable[..., subprocess.CompletedProcess[str]] = _default_run_cmd,
    docker_bin: str = "docker",
    timeout: int = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Resolve the runner's Compose named volume and image from .autopilot/compose.yml."""
    compose_path = compose_file or (project_dir / ".autopilot" / "compose.yml")
    if not compose_path.is_file():
        return {
            "available": False,
            "volume": None,
            "image": None,
            "project_name": None,
            "error": f"compose file not found: {compose_path}",
        }

    try:
        proc = run_cmd(
            [docker_bin, "compose", "-f", str(compose_path), "config", "--format", "json"],
            cwd=project_dir,
            timeout=timeout,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            cfg = json.loads(proc.stdout)
            project_name = cfg.get("name") or project_dir.resolve().name
            services = cfg.get("services") or {}
            volumes_cfg = cfg.get("volumes") or {}

            chosen_svc: str | None = None
            vol_key: str | None = None
            for svc_name, svc_data in services.items():
                for mount in svc_data.get("volumes") or []:
                    if isinstance(mount, dict) and mount.get("target") == "/workspace/run":
                        chosen_svc = svc_name
                        vol_key = mount.get("source")
                        break
                    if isinstance(mount, str):
                        parts = mount.split(":")
                        if len(parts) >= 2 and parts[1] == "/workspace/run":
                            chosen_svc = svc_name
                            vol_key = parts[0]
                            break
                if chosen_svc:
                    break

            if chosen_svc and vol_key:
                vol_entry = volumes_cfg.get(vol_key) or {}
                volume_name = (vol_entry.get("name") if isinstance(vol_entry, dict) else None) or f"{project_name}_{vol_key}"
                image_name = services[chosen_svc].get("image") or f"{project_name}-{chosen_svc}"
                return {
                    "available": True,
                    "volume": volume_name,
                    "image": image_name,
                    "project_name": project_name,
                    "error": None,
                }
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        pass

    return _parse_compose_yaml_fallback(compose_path, project_dir)


def parse_logbook_lines(lines: list[str], tail_count: int = DEFAULT_TAIL_LINES) -> dict[str, Any]:
    """Extract recent lines and all quota observations (even beyond recent tail) from logbook lines."""
    recent = list(lines[-tail_count:]) if tail_count > 0 else []
    observations: list[dict[str, Any]] = []

    for line in lines:
        m = _QUOTA_ARROW_RE.match(line.strip())
        if m:
            after_raw = m.group("after")
            remaining_pct: float | None = None
            obs_status = "unknown"
            if after_raw.endswith("%"):
                try:
                    remaining_pct = float(after_raw[:-1])
                    obs_status = "ok"
                except ValueError:
                    pass
            observations.append({
                "time": m.group("time"),
                "cli": m.group("cli"),
                "model": m.group("model"),
                "remaining_pct": remaining_pct,
                "status": obs_status,
                "raw": line.strip(),
            })
            continue

        m_un = _QUOTA_UNREADABLE_RE.match(line.strip())
        if m_un:
            observations.append({
                "time": m_un.group("time"),
                "cli": m_un.group("cli").strip(),
                "model": None,
                "remaining_pct": None,
                "status": "unknown",
                "raw": line.strip(),
            })

    return {
        "recent_lines": recent,
        "quota_observations": observations,
    }


def _evaluate_quota_entry(entry: Any, now: datetime) -> dict[str, Any]:
    if not isinstance(entry, dict):
        return {
            "status": "unknown",
            "remaining_pct": None,
            "reserve_pct": None,
            "resets_at": None,
            "sampled_at": None,
            "freshness": "unknown",
            "stale": False,
            "unknown": True,
        }

    status = entry.get("status")
    if status not in ("ok", "unlimited", "unknown"):
        status = "unknown"
    remaining_pct = entry.get("remaining_pct")
    reserve_pct = entry.get("reserve_pct")
    resets_at_raw = entry.get("resets_at")
    sampled_at_raw = entry.get("sampled_at")

    sampled_dt = _parse_iso_utc(sampled_at_raw)
    resets_dt = _parse_iso_utc(resets_at_raw)

    if status == "unknown" or sampled_dt is None:
        freshness = "unknown"
        stale = False
        unknown = True
    else:
        age = (now - sampled_dt).total_seconds()
        is_past_reset = resets_dt is not None and resets_dt <= now
        if age > QUOTA_STALE_SECONDS or is_past_reset:
            freshness = "stale"
            stale = True
            unknown = False
        else:
            freshness = "current"
            stale = False
            unknown = False

    return {
        "status": status,
        "remaining_pct": remaining_pct,
        "reserve_pct": reserve_pct,
        "resets_at": resets_at_raw if isinstance(resets_at_raw, str) else None,
        "sampled_at": sampled_at_raw if isinstance(sampled_at_raw, str) else None,
        "freshness": freshness,
        "stale": stale,
        "unknown": unknown,
    }


def evaluate_snapshot(raw: str | None, *, exists: bool, now: datetime) -> dict[str, Any]:
    """Parse and evaluate /workspace/run/status-snapshot.json per S024-03 schema and staleness rules."""
    if not exists or raw is None:
        return {
            "available": False,
            "freshness": "unavailable",
            "stale": False,
            "partial": False,
            "updated_at": None,
            "data": None,
            "error": "status-snapshot.json not found",
        }

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        return {
            "available": False,
            "freshness": "unavailable",
            "stale": False,
            "partial": True,
            "updated_at": None,
            "data": None,
            "error": f"invalid snapshot JSON: {exc}",
        }

    if not isinstance(parsed, dict):
        return {
            "available": False,
            "freshness": "unavailable",
            "stale": False,
            "partial": True,
            "updated_at": None,
            "data": None,
            "error": "snapshot root must be a JSON object",
        }

    expected_keys = ("version", "run_id", "state", "updated_at", "active_item", "stage", "wave", "tasks", "cli", "model", "quotas")
    partial = any(k not in parsed for k in expected_keys)

    state = parsed.get("state")
    if state not in ("active", "idle"):
        state = "unknown"
        partial = True

    updated_at_raw = parsed.get("updated_at") if isinstance(parsed.get("updated_at"), str) else None
    updated_dt = _parse_iso_utc(updated_at_raw)

    if state == "active":
        if updated_dt is None:
            freshness = "unknown"
            stale = True
        elif (now - updated_dt).total_seconds() > SNAPSHOT_STALE_SECONDS:
            freshness = "stale"
            stale = True
        else:
            freshness = "current"
            stale = False
    elif state == "idle":
        if updated_dt is None:
            freshness = "unknown"
            stale = False
        else:
            freshness = "idle"
            stale = False
    else:
        freshness = "unknown"
        stale = True

    raw_tasks = parsed.get("tasks")
    tasks = [str(t) for t in raw_tasks] if isinstance(raw_tasks, list) else []
    if not isinstance(raw_tasks, list):
        partial = True

    raw_quotas = parsed.get("quotas")
    quotas: dict[str, dict[str, Any]] = {}
    if isinstance(raw_quotas, dict):
        for cli_name, entry in raw_quotas.items():
            quotas[str(cli_name)] = _evaluate_quota_entry(entry, now)
    else:
        partial = True

    data = {
        "version": parsed.get("version"),
        "run_id": parsed.get("run_id"),
        "state": state,
        "updated_at": updated_at_raw,
        "active_item": parsed.get("active_item"),
        "stage": parsed.get("stage"),
        "wave": parsed.get("wave"),
        "tasks": tasks,
        "cli": parsed.get("cli"),
        "model": parsed.get("model"),
        "quotas": quotas,
    }

    return {
        "available": True,
        "freshness": freshness,
        "stale": stale,
        "partial": partial,
        "updated_at": updated_at_raw,
        "data": data,
        "error": None,
    }


def read_container_run_state(
    volume_name: str,
    image_name: str,
    *,
    run_cmd: Callable[..., subprocess.CompletedProcess[str]] = _default_run_cmd,
    docker_bin: str = "docker",
    timeout: int = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Run bounded, networkless, read-only Docker helper to read /run from the named volume."""
    cmd = [
        docker_bin,
        "run",
        "--rm",
        "--network",
        "none",
        "-v",
        f"{volume_name}:/run:ro",
        "--entrypoint",
        "python3",
        image_name,
        "-c",
        _CONTAINER_READER_SCRIPT,
    ]
    try:
        proc = run_cmd(cmd, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {
            "available": False,
            "status": "unavailable",
            "payload": None,
            "error": f"Docker helper timed out after {timeout}s",
        }
    except FileNotFoundError:
        return {
            "available": False,
            "status": "unavailable",
            "payload": None,
            "error": f"Docker binary not found: {docker_bin}",
        }
    except OSError as exc:
        return {
            "available": False,
            "status": "unavailable",
            "payload": None,
            "error": f"Docker invocation failed: {exc}",
        }

    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip() or f"exit code {proc.returncode}"
        return {
            "available": False,
            "status": "unavailable",
            "payload": None,
            "error": detail,
        }

    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {
            "available": False,
            "status": "unavailable",
            "payload": None,
            "error": f"Invalid Docker helper JSON output: {exc}",
        }

    if not isinstance(payload, dict):
        return {
            "available": False,
            "status": "unavailable",
            "payload": None,
            "error": "Docker helper output must be a JSON object",
        }

    return {
        "available": True,
        "status": "ok",
        "payload": payload,
        "error": None,
    }


def read_host_logbook(host_run_dir: Path, tail_count: int = DEFAULT_TAIL_LINES) -> dict[str, Any]:
    log_path = host_run_dir / "logbook.md"
    if not log_path.is_file():
        return {
            "available": False,
            "path": str(log_path),
            "recent_lines": [],
            "last_time": None,
            "error": "host logbook not found",
        }
    try:
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        return {
            "available": False,
            "path": str(log_path),
            "recent_lines": [],
            "last_time": None,
            "error": str(exc),
        }

    recent = lines[-tail_count:] if tail_count > 0 else []
    last_time = None
    for line in reversed(recent):
        m = _HOST_EVENT_TS_RE.match(line.strip())
        if m:
            last_time = m.group(1)
            break

    return {
        "available": True,
        "path": str(log_path),
        "recent_lines": recent,
        "last_time": last_time,
        "error": None,
    }


def read_recent_commits(
    project_dir: Path,
    limit: int = DEFAULT_COMMIT_LIMIT,
    *,
    run_cmd: Callable[..., subprocess.CompletedProcess[str]] = _default_run_cmd,
    timeout: int = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    cmd = ["git", "-C", str(project_dir), "log", "-n", str(limit), "--format=%h|%cI|%s"]
    try:
        proc = run_cmd(cmd, cwd=project_dir, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"available": False, "commits": [], "error": str(exc)}

    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip() or f"exit code {proc.returncode}"
        return {"available": False, "commits": [], "error": detail}

    commits = []
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("|", 2)
        if len(parts) == 3:
            commits.append({"hash": parts[0], "date": parts[1], "subject": parts[2]})
    return {"available": True, "commits": commits, "error": None}


def get_status(
    *,
    project_dir: Path | str = ".",
    host_run_dir: Path | str | None = None,
    compose_file: Path | None = None,
    run_cmd: Callable[..., subprocess.CompletedProcess[str]] = _default_run_cmd,
    now_fn: Callable[[], datetime] = _default_now,
    docker_bin: str = "docker",
    timeout: int = DEFAULT_TIMEOUT,
    tail_lines: int = DEFAULT_TAIL_LINES,
    commit_limit: int = DEFAULT_COMMIT_LIMIT,
) -> dict[str, Any]:
    """Gather structured live status without AI calls or credential mounts."""
    proj = Path(project_dir).resolve()
    now = now_fn().astimezone(timezone.utc)
    resolved_host_run = resolve_host_run_dir(proj, host_run_dir)

    host_logbook = read_host_logbook(resolved_host_run, tail_count=tail_lines)
    recent_commits = read_recent_commits(proj, limit=commit_limit, run_cmd=run_cmd, timeout=timeout)
    compose_target = resolve_compose_target(
        proj,
        compose_file=compose_file,
        run_cmd=run_cmd,
        docker_bin=docker_bin,
        timeout=timeout,
    )

    last_known_at: str | None = None
    if host_logbook.get("last_time"):
        last_known_at = f"host logbook {host_logbook['last_time']}"

    if not compose_target["available"]:
        return {
            "checked_at": _format_utc(now),
            "project_dir": str(proj),
            "compose": compose_target,
            "container": {
                "available": False,
                "status": "unavailable",
                "error": compose_target["error"],
                "last_known_at": last_known_at,
            },
            "snapshot": {
                "available": False,
                "freshness": "unavailable",
                "stale": False,
                "partial": False,
                "updated_at": None,
                "data": None,
                "error": compose_target["error"],
            },
            "container_logbook": {
                "available": False,
                "recent_lines": [],
                "quota_observations": [],
                "error": compose_target["error"],
            },
            "host_logbook": host_logbook,
            "recent_commits": recent_commits,
        }

    container_res = read_container_run_state(
        compose_target["volume"],
        compose_target["image"],
        run_cmd=run_cmd,
        docker_bin=docker_bin,
        timeout=timeout,
    )

    if not container_res["available"]:
        return {
            "checked_at": _format_utc(now),
            "project_dir": str(proj),
            "compose": compose_target,
            "container": {
                "available": False,
                "status": "unavailable",
                "error": container_res["error"],
                "last_known_at": last_known_at,
            },
            "snapshot": {
                "available": False,
                "freshness": "unavailable",
                "stale": False,
                "partial": False,
                "updated_at": None,
                "data": None,
                "error": container_res["error"],
            },
            "container_logbook": {
                "available": False,
                "recent_lines": [],
                "quota_observations": [],
                "error": container_res["error"],
            },
            "host_logbook": host_logbook,
            "recent_commits": recent_commits,
        }

    payload = container_res["payload"]
    snapshot = evaluate_snapshot(
        payload.get("snapshot_raw"),
        exists=bool(payload.get("snapshot_exists")),
        now=now,
    )
    if snapshot.get("updated_at"):
        last_known_at = snapshot["updated_at"]

    logbook_exists = bool(payload.get("logbook_exists"))
    logbook_tail = payload.get("logbook_tail") or []
    logbook_quota_lines = payload.get("logbook_quota_lines") or []
    parsed_quota = parse_logbook_lines(logbook_quota_lines, tail_count=0)

    container_logbook = {
        "available": logbook_exists,
        "recent_lines": list(logbook_tail)[-tail_lines:],
        "quota_observations": parsed_quota["quota_observations"],
        "error": payload.get("logbook_error") or (None if logbook_exists else "container logbook.md not found"),
    }

    return {
        "checked_at": _format_utc(now),
        "project_dir": str(proj),
        "compose": compose_target,
        "container": {
            "available": True,
            "status": "ok",
            "error": None,
            "last_known_at": last_known_at,
        },
        "snapshot": snapshot,
        "container_logbook": container_logbook,
        "host_logbook": host_logbook,
        "recent_commits": recent_commits,
    }


def format_status(status: dict[str, Any]) -> str:
    """Format structured status for human/Telegram output with explicit availability/staleness."""
    lines = [f"Status checked: {status.get('checked_at', 'unknown')}"]

    container = status.get("container") or {}
    snap = status.get("snapshot") or {}

    if not container.get("available"):
        last_known = container.get("last_known_at") or "unknown"
        lines.append(
            f"Runner volume: unavailable ({container.get('error') or 'unknown error'}; last known: {last_known})"
        )
    elif not snap.get("available"):
        lines.append(f"Snapshot: unavailable ({snap.get('error') or 'missing'})")
    else:
        data = snap.get("data") or {}
        freshness = snap.get("freshness", "unknown")
        tags = [freshness]
        if snap.get("partial"):
            tags.append("partial")
        lines.append(
            f"Runner: {data.get('state', 'unknown')} [{', '.join(tags)}] (updated: {snap.get('updated_at') or 'unknown'})"
        )
        if data.get("run_id"):
            lines.append(f"Run ID: {data['run_id']}")
        if data.get("active_item") or data.get("stage"):
            lines.append(
                f"Item: {data.get('active_item') or 'none'} · Stage: {data.get('stage') or 'unknown'} · Wave: {data.get('wave') if data.get('wave') is not None else 'none'}"
            )
        if data.get("tasks"):
            lines.append(f"Tasks: {', '.join(data['tasks'])}")
        if data.get("cli") or data.get("model"):
            lines.append(f"CLI: {data.get('cli') or 'none'} · Model: {data.get('model') or 'none'}")

        quotas = data.get("quotas") or {}
        if quotas:
            lines.append("Quotas (5h):")
            for cli_name, q in quotas.items():
                rem = f"{q['remaining_pct']}%" if q.get("remaining_pct") is not None else "n/a"
                res = f"reserve {q['reserve_pct']}%" if q.get("reserve_pct") is not None else "no reserve"
                sampled = q.get("sampled_at") or "unknown"
                reset = q.get("resets_at") or "n/a"
                lines.append(
                    f"  - {cli_name}: {q.get('status', 'unknown')} {rem} ({res}) [{q.get('freshness', 'unknown')}] sampled={sampled} resets={reset}"
                )

    c_log = status.get("container_logbook") or {}
    if c_log.get("quota_observations"):
        lines.append("Container logbook quota readings:")
        for obs in c_log["quota_observations"][-5:]:
            val = f"{obs['remaining_pct']}%" if obs.get("remaining_pct") is not None else obs.get("status", "unknown")
            lines.append(f"  - {obs.get('time', '??:??:??')} {obs.get('cli', 'unknown')}: {val} [logbook-only]")

    h_log = status.get("host_logbook") or {}
    if h_log.get("available"):
        lines.append("Host logbook (recent):")
        for ln in h_log.get("recent_lines", [])[-5:]:
            lines.append(f"  {ln}")
    else:
        lines.append(f"Host logbook: unavailable ({h_log.get('error') or 'missing'})")

    commits = status.get("recent_commits") or {}
    if commits.get("available") and commits.get("commits"):
        lines.append("Recent commits:")
        for c in commits["commits"]:
            lines.append(f"  - {c['hash']} {c['subject']} ({c['date']})")
    elif not commits.get("available"):
        lines.append(f"Recent commits: unavailable ({commits.get('error') or 'git error'})")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only live status for SDD Lite runner")
    parser.add_argument("--project-dir", default=".", help="Project checkout directory")
    parser.add_argument("--host-run", default=None, help="Override host run directory")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="Command timeout in seconds")
    parser.add_argument("--json", action="store_true", help="Output raw JSON status")
    args = parser.parse_args(argv)

    result = get_status(
        project_dir=args.project_dir,
        host_run_dir=args.host_run,
        timeout=args.timeout,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_status(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
