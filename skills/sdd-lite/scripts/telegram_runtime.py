"""Host-side Telegram runtime protocol, event log, and checkout handoff locks.

Standard library only. Owns private $HOST_RUN/telegram records, versioned
events, single-use run/request/generation-scoped decisions, cooperative
pause/stop controls, and the shared per-checkout handoff lock.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
import time
import uuid

PROTOCOL_VERSION = 1
VALID_EVENTS = frozenset({
    "DELIVERED_AND_VERIFIED",
    "BOOTSTRAP_PAUSE",
    "BLOCKED",
    "DELIVERY_FAILED",
    "HOST_FINISHED",
})


def canonical_checkout(checkout: str | Path | None = None) -> str:
    return os.path.realpath(str(checkout) if checkout is not None else os.getcwd())


def checkout_hash(checkout: str | Path | None = None) -> str:
    canon = canonical_checkout(checkout)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()[:12]


def state_dir_for(checkout: str | Path | None = None, state_dir: str | Path | None = None) -> Path:
    if state_dir is not None:
        return Path(state_dir)
    env_dir = os.environ.get("SDD_STATE_DIR")
    if env_dir:
        return Path(env_dir)
    return Path(f"/tmp/sdd-lite-checkout-{checkout_hash(checkout)}")


def host_run_dir_for(checkout: str | Path | None = None, host_run: str | Path | None = None) -> Path:
    if host_run is not None:
        return Path(host_run)
    env_run = os.environ.get("SDD_HOST_RUN")
    if env_run:
        return Path(env_run)
    return Path(tempfile.gettempdir()) / f"sdd-lite-host-{checkout_hash(checkout)}"


def protocol_dir_for(checkout: str | Path | None = None, host_run: str | Path | None = None) -> Path:
    return host_run_dir_for(checkout, host_run) / "telegram"


def utc_now_iso(now: float | None = None) -> str:
    ts = time.time() if now is None else float(now)
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ensure_private_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(path, 0o700)
    except OSError:
        pass


def atomic_write_json(path: Path, data: object, mode: int = 0o600) -> None:
    _ensure_private_dir(path.parent)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, mode)
        os.replace(tmp_path, path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def _read_json(path: Path) -> dict | None:
    try:
        if path.is_symlink() or not path.is_file():
            return None
        if hasattr(os, "getuid") and path.stat().st_uid != os.getuid():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


@contextmanager
def handoff_lock(
    checkout: str | Path | None = None,
    state_dir: str | Path | None = None,
    *,
    blocking: bool = True,
):
    sdir = state_dir_for(checkout, state_dir)
    _ensure_private_dir(sdir)
    lock_path = sdir / "handoff.lock"
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        flags = fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB)
        fcntl.flock(fd, flags)
        try:
            yield lock_path
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def is_autopilot_locked(checkout: str | Path | None = None, state_dir: str | Path | None = None) -> bool:
    sdir = state_dir_for(checkout, state_dir)
    return (sdir / "lock.d").exists()


def _pid_alive(pid: object) -> bool:
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return True
    except ProcessLookupError:
        return False


def publish_daemon_state(
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    *,
    pid: int | None = None,
    generation: str,
    verified: bool,
    state: str,
    now: float | None = None,
) -> dict:
    pdir = protocol_dir_for(checkout, host_run)
    record = {
        "version": PROTOCOL_VERSION,
        "pid": os.getpid() if pid is None else int(pid),
        "generation": str(generation),
        "checkout": canonical_checkout(checkout),
        "repo_hash": checkout_hash(checkout),
        "verified": bool(verified),
        "state": str(state),
        "updated_at": utc_now_iso(now),
    }
    atomic_write_json(pdir / "daemon.json", record)
    return record


def read_daemon_state(checkout: str | Path | None = None, host_run: str | Path | None = None) -> dict | None:
    pdir = protocol_dir_for(checkout, host_run)
    return _read_json(pdir / "daemon.json")


def is_daemon_verified(checkout: str | Path | None = None, host_run: str | Path | None = None) -> tuple[bool, str | None]:
    data = read_daemon_state(checkout, host_run)
    if not data:
        return False, None
    if data.get("version") != PROTOCOL_VERSION:
        return False, None
    if data.get("verified") is not True or data.get("state") != "verified":
        return False, None
    if data.get("checkout") != canonical_checkout(checkout):
        return False, None
    generation = data.get("generation")
    if not isinstance(generation, str) or not generation:
        return False, None
    if not _pid_alive(data.get("pid")):
        return False, None
    return True, generation


def _cleanup_transient_protocol(pdir: Path) -> None:
    for subdir in ("requests", "responses", "controls"):
        d = pdir / subdir
        if d.is_dir():
            for child in d.iterdir():
                if child.is_file() or child.is_symlink():
                    child.unlink(missing_ok=True)
    (pdir / "used_nonces.json").unlink(missing_ok=True)


def run_start(
    run_id: str,
    pace: str,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    state_dir: str | Path | None = None,
    pid: int | None = None,
    now: float | None = None,
) -> dict:
    pdir = protocol_dir_for(checkout, host_run)
    ts = utc_now_iso(now)
    record = {
        "version": PROTOCOL_VERSION,
        "run_id": run_id,
        "pace": pace,
        "pid": os.getpid() if pid is None else int(pid),
        "checkout": canonical_checkout(checkout),
        "state": "running",
        "active_item": None,
        "safe_point": False,
        "started_at": ts,
        "updated_at": ts,
    }
    with handoff_lock(checkout, state_dir):
        _ensure_private_dir(pdir)
        _cleanup_transient_protocol(pdir)
        atomic_write_json(pdir / "run.json", record)
    return record


def read_run_state(checkout: str | Path | None = None, host_run: str | Path | None = None) -> dict | None:
    return _read_json(protocol_dir_for(checkout, host_run) / "run.json")


def run_update(
    run_id: str,
    *,
    state: str | None = None,
    active_item: str | None = None,
    clear_active_item: bool = False,
    safe_point: bool | None = None,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    now: float | None = None,
) -> dict | None:
    pdir = protocol_dir_for(checkout, host_run)
    run_path = pdir / "run.json"
    record = _read_json(run_path)
    if not record or record.get("run_id") != run_id:
        return None
    if state is not None:
        record["state"] = state
    if clear_active_item:
        record["active_item"] = None
    elif active_item is not None:
        record["active_item"] = active_item
    if safe_point is not None:
        record["safe_point"] = bool(safe_point)
    record["updated_at"] = utc_now_iso(now)
    atomic_write_json(run_path, record)
    return record


def run_end(
    run_id: str,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    now: float | None = None,
) -> None:
    pdir = protocol_dir_for(checkout, host_run)
    _cleanup_transient_protocol(pdir)
    run_path = pdir / "run.json"
    record = _read_json(run_path)
    if record and record.get("run_id") == run_id:
        record["state"] = "finished"
        record["active_item"] = None
        record["safe_point"] = False
        record["updated_at"] = utc_now_iso(now)
        atomic_write_json(run_path, record)


def emit_event(
    run_id: str,
    event_type: str,
    pace: str,
    *,
    item: str | None = None,
    branch: str | None = None,
    detail: str = "",
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    now: float | None = None,
) -> str:
    if event_type not in VALID_EVENTS:
        raise ValueError(f"unsupported event_type: {event_type}")
    pdir = protocol_dir_for(checkout, host_run)
    _ensure_private_dir(pdir)
    event_id = uuid.uuid4().hex
    payload = {
        "version": PROTOCOL_VERSION,
        "event_id": event_id,
        "run_id": run_id,
        "event_type": event_type,
        "pace": pace,
        "item": item,
        "branch": branch,
        "detail": detail,
        "timestamp": utc_now_iso(now),
    }
    line = json.dumps(payload, sort_keys=True) + "\n"
    events_path = pdir / "events.jsonl"
    fd = os.open(events_path, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            os.write(fd, line.encode("utf-8"))
            os.fsync(fd)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)
    return event_id


def read_events(
    cursor: dict | None = None,
    *,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
) -> tuple[list[dict], dict]:
    pdir = protocol_dir_for(checkout, host_run)
    events_path = pdir / "events.jsonl"
    if not events_path.is_file() or events_path.is_symlink():
        return [], {"inode": None, "offset": 0}
    stat = events_path.stat()
    inode = stat.st_ino
    offset = 0
    if cursor and cursor.get("inode") == inode and isinstance(cursor.get("offset"), int):
        if 0 <= cursor["offset"] <= stat.st_size:
            offset = cursor["offset"]
    events: list[dict] = []
    with events_path.open("rb") as handle:
        handle.seek(offset)
        chunk = handle.read()
    last_nl = chunk.rfind(b"\n")
    if last_nl == -1:
        return [], {"inode": inode, "offset": offset}
    complete = chunk[: last_nl + 1]
    new_offset = offset + len(complete)
    for raw_line in complete.decode("utf-8", errors="replace").splitlines():
        raw_line = raw_line.strip()
        if not raw_line:
            continue
        try:
            obj = json.loads(raw_line)
            if isinstance(obj, dict) and obj.get("version") == PROTOCOL_VERSION and obj.get("event_id"):
                events.append(obj)
        except ValueError:
            continue
    return events, {"inode": inode, "offset": new_offset}


def _used_nonces_path(pdir: Path) -> Path:
    return pdir / "used_nonces.json"


def _is_nonce_used(pdir: Path, nonce: str) -> bool:
    data = _read_json(_used_nonces_path(pdir))
    if not data:
        return False
    return nonce in data.get("nonces", [])


def _mark_nonce_used(pdir: Path, nonce: str) -> None:
    path = _used_nonces_path(pdir)
    data = _read_json(path) or {"version": PROTOCOL_VERSION, "nonces": []}
    nonces = list(data.get("nonces", []))
    if nonce not in nonces:
        nonces.append(nonce)
    atomic_write_json(path, {"version": PROTOCOL_VERSION, "nonces": nonces[-500:]})


def _retire_request(pdir: Path, request_id: str) -> None:
    req_path = pdir / "requests" / f"{request_id}.json"
    resp_path = pdir / "responses" / f"{request_id}.json"
    req_path.unlink(missing_ok=True)
    resp_path.unlink(missing_ok=True)


def publish_request(
    run_id: str,
    kind: str,
    pace: str,
    choices: list[str],
    *,
    item: str | None = None,
    reason: str = "",
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    now: float | None = None,
) -> dict | None:
    verified, generation = is_daemon_verified(checkout, host_run)
    if not verified or not generation:
        return None
    pdir = protocol_dir_for(checkout, host_run)
    request_id = uuid.uuid4().hex
    record = {
        "version": PROTOCOL_VERSION,
        "request_id": request_id,
        "kind": kind,
        "run_id": run_id,
        "pace": pace,
        "item": item,
        "reason": reason,
        "choices": list(choices),
        "nonce": secrets.token_urlsafe(16),
        "daemon_generation": generation,
        "status": "pending",
        "created_at": utc_now_iso(now),
    }
    atomic_write_json(pdir / "requests" / f"{request_id}.json", record)
    return record


def submit_decision(
    run_id: str,
    request_id: str,
    choice: str,
    nonce: str,
    daemon_generation: str,
    *,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    now: float | None = None,
) -> tuple[bool, str]:
    verified, current_gen = is_daemon_verified(checkout, host_run)
    if not verified or current_gen != daemon_generation:
        return False, "daemon_unavailable_or_generation_mismatch"
    pdir = protocol_dir_for(checkout, host_run)
    run_rec = read_run_state(checkout, host_run)
    if not run_rec or run_rec.get("run_id") != run_id or run_rec.get("state") == "finished":
        return False, "stale_or_wrong_run"
    req = _read_json(pdir / "requests" / f"{request_id}.json")
    if not req or req.get("status") != "pending":
        return False, "stale_or_missing_request"
    if req.get("run_id") != run_id or req.get("daemon_generation") != current_gen:
        return False, "request_scope_mismatch"
    if not nonce or req.get("nonce") != nonce or _is_nonce_used(pdir, nonce):
        return False, "invalid_or_replayed_nonce"
    if choice not in req.get("choices", []):
        return False, "invalid_choice"
    resp_path = pdir / "responses" / f"{request_id}.json"
    if resp_path.exists():
        return False, "duplicate_response"
    atomic_write_json(resp_path, {
        "version": PROTOCOL_VERSION,
        "run_id": run_id,
        "request_id": request_id,
        "daemon_generation": current_gen,
        "nonce": nonce,
        "choice": choice,
        "responded_at": utc_now_iso(now),
    })
    return True, "accepted"


def set_control(
    run_id: str,
    action: str,
    daemon_generation: str,
    nonce: str,
    *,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    now: float | None = None,
) -> tuple[bool, str]:
    if action not in ("pause", "stop"):
        return False, "unsupported_action"
    verified, current_gen = is_daemon_verified(checkout, host_run)
    if not verified or current_gen != daemon_generation:
        return False, "daemon_unavailable_or_generation_mismatch"
    run_rec = read_run_state(checkout, host_run)
    if not run_rec or run_rec.get("run_id") != run_id or run_rec.get("state") == "finished":
        return False, "no_matching_active_run"
    pdir = protocol_dir_for(checkout, host_run)
    if not nonce or _is_nonce_used(pdir, nonce):
        return False, "invalid_or_replayed_nonce"
    _mark_nonce_used(pdir, nonce)
    ctrl_path = pdir / "controls" / "control.json"
    ctrl = _read_json(ctrl_path) or {
        "version": PROTOCOL_VERSION,
        "run_id": run_id,
        "pause_requested": False,
        "stop_requested": False,
    }
    if ctrl.get("run_id") != run_id:
        ctrl = {
            "version": PROTOCOL_VERSION,
            "run_id": run_id,
            "pause_requested": False,
            "stop_requested": False,
        }
    if action == "pause":
        ctrl["pause_requested"] = True
    else:
        ctrl["stop_requested"] = True
    ctrl["updated_at"] = utc_now_iso(now)
    atomic_write_json(ctrl_path, ctrl)
    return True, "accepted"


def check_controls(
    run_id: str,
    *,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
) -> dict[str, bool]:
    pdir = protocol_dir_for(checkout, host_run)
    ctrl_path = pdir / "controls" / "control.json"
    ctrl = _read_json(ctrl_path)
    if not ctrl or ctrl.get("run_id") != run_id:
        return {"pause": False, "stop": False}
    pause = bool(ctrl.get("pause_requested"))
    stop = bool(ctrl.get("stop_requested"))
    verified, _ = is_daemon_verified(checkout, host_run)
    if not verified and pause:
        ctrl["pause_requested"] = False
        atomic_write_json(ctrl_path, ctrl)
        pause = False
    return {"pause": pause, "stop": stop}


def clear_pause(
    run_id: str,
    *,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
) -> None:
    pdir = protocol_dir_for(checkout, host_run)
    ctrl_path = pdir / "controls" / "control.json"
    ctrl = _read_json(ctrl_path)
    if ctrl and ctrl.get("run_id") == run_id and ctrl.get("pause_requested"):
        ctrl["pause_requested"] = False
        atomic_write_json(ctrl_path, ctrl)


def retire_on_daemon_unavailable(
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
) -> None:
    pdir = protocol_dir_for(checkout, host_run)
    for subdir in ("requests", "responses"):
        d = pdir / subdir
        if d.is_dir():
            for child in d.iterdir():
                if child.is_file() or child.is_symlink():
                    child.unlink(missing_ok=True)
    ctrl_path = pdir / "controls" / "control.json"
    ctrl = _read_json(ctrl_path)
    if ctrl and ctrl.get("pause_requested"):
        ctrl["pause_requested"] = False
        atomic_write_json(ctrl_path, ctrl)


def wait_for_decision(
    run_id: str,
    kind: str,
    pace: str,
    choices: list[str],
    *,
    item: str | None = None,
    reason: str = "",
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    poll_interval: float = 0.25,
    timeout: float | None = None,
) -> str | None:
    req = publish_request(
        run_id,
        kind,
        pace,
        choices,
        item=item,
        reason=reason,
        checkout=checkout,
        host_run=host_run,
    )
    if req is None:
        return None
    pdir = protocol_dir_for(checkout, host_run)
    request_id = req["request_id"]
    deadline = (time.monotonic() + timeout) if timeout is not None else None
    try:
        while True:
            ctrls = check_controls(run_id, checkout=checkout, host_run=host_run)
            if ctrls["stop"]:
                return "Parar execução" if "Parar execução" in choices else None
            verified, current_gen = is_daemon_verified(checkout, host_run)
            if not verified or current_gen != req["daemon_generation"]:
                return None
            resp_path = pdir / "responses" / f"{request_id}.json"
            resp = _read_json(resp_path)
            if resp is not None:
                valid = (
                    resp.get("version") == PROTOCOL_VERSION
                    and resp.get("run_id") == run_id
                    and resp.get("request_id") == request_id
                    and resp.get("daemon_generation") == current_gen
                    and resp.get("nonce") == req["nonce"]
                    and not _is_nonce_used(pdir, req["nonce"])
                    and resp.get("choice") in choices
                )
                if valid:
                    _mark_nonce_used(pdir, req["nonce"])
                    return str(resp["choice"])
                resp_path.unlink(missing_ok=True)
            if deadline is not None and time.monotonic() >= deadline:
                return None
            time.sleep(poll_interval)
    finally:
        _retire_request(pdir, request_id)


def safe_point_enter(
    run_id: str,
    *,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    state_dir: str | Path | None = None,
) -> None:
    with handoff_lock(checkout, state_dir):
        run_update(run_id, state="safe_point", clear_active_item=True, safe_point=True, checkout=checkout, host_run=host_run)


def safe_point_leave(
    run_id: str,
    *,
    checkout: str | Path | None = None,
    host_run: str | Path | None = None,
    state_dir: str | Path | None = None,
) -> None:
    with handoff_lock(checkout, state_dir):
        run_update(run_id, state="running", safe_point=False, checkout=checkout, host_run=host_run)


def _cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="telegram_runtime.py")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_start = sub.add_parser("run-start")
    p_start.add_argument("--run-id", required=True)
    p_start.add_argument("--pace", required=True)
    p_start.add_argument("--pid", type=int, default=None)

    p_upd = sub.add_parser("run-update")
    p_upd.add_argument("--run-id", required=True)
    p_upd.add_argument("--state", default=None)
    p_upd.add_argument("--active-item", default=None)
    p_upd.add_argument("--clear-active-item", action="store_true")

    p_end = sub.add_parser("run-end")
    p_end.add_argument("--run-id", required=True)

    p_ev = sub.add_parser("emit-event")
    p_ev.add_argument("--run-id", required=True)
    p_ev.add_argument("--event", required=True)
    p_ev.add_argument("--pace", required=True)
    p_ev.add_argument("--item", default=None)
    p_ev.add_argument("--branch", default=None)
    p_ev.add_argument("--detail", default="")

    p_wait = sub.add_parser("wait-decision")
    p_wait.add_argument("--run-id", required=True)
    p_wait.add_argument("--kind", required=True)
    p_wait.add_argument("--pace", required=True)
    p_wait.add_argument("--item", default=None)
    p_wait.add_argument("--reason", default="")
    p_wait.add_argument("--choices", required=True)

    p_ctrl = sub.add_parser("check-controls")
    p_ctrl.add_argument("--run-id", required=True)

    p_cp = sub.add_parser("clear-pause")
    p_cp.add_argument("--run-id", required=True)

    p_sp_enter = sub.add_parser("safe-point-enter")
    p_sp_enter.add_argument("--run-id", required=True)

    p_sp_leave = sub.add_parser("safe-point-leave")
    p_sp_leave.add_argument("--run-id", required=True)

    args = parser.parse_args(argv)
    if args.cmd == "run-start":
        run_start(args.run_id, args.pace, pid=args.pid)
        return 0
    if args.cmd == "run-update":
        run_update(args.run_id, state=args.state, active_item=args.active_item, clear_active_item=args.clear_active_item)
        return 0
    if args.cmd == "run-end":
        run_end(args.run_id)
        return 0
    if args.cmd == "emit-event":
        emit_event(args.run_id, args.event, args.pace, item=args.item, branch=args.branch, detail=args.detail)
        return 0
    if args.cmd == "wait-decision":
        choices = [c for c in args.choices.split("|") if c]
        poll = float(os.environ.get("SDD_TELEGRAM_POLL_INTERVAL", "0.25"))
        choice = wait_for_decision(
            args.run_id,
            args.kind,
            args.pace,
            choices,
            item=args.item,
            reason=args.reason,
            poll_interval=poll,
        )
        if choice is None:
            return 2
        print(choice)
        return 0
    if args.cmd == "check-controls":
        ctrls = check_controls(args.run_id)
        print(f"{1 if ctrls['pause'] else 0} {1 if ctrls['stop'] else 0}")
        return 0
    if args.cmd == "clear-pause":
        clear_pause(args.run_id)
        return 0
    if args.cmd == "safe-point-enter":
        safe_point_enter(args.run_id)
        return 0
    if args.cmd == "safe-point-leave":
        safe_point_leave(args.run_id)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(_cli(sys.argv[1:]))
