#!/usr/bin/env python3
"""Host-only Telegram control daemon for SDD Lite (S024-01, S024-02)."""

from __future__ import annotations

import argparse
import errno
import fcntl
import getpass
import hashlib
import json
import os
import pathlib
import re
import secrets
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any, Callable

_SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import telegram_delegate
import telegram_queue
import telegram_runtime
import telegram_status


DEFAULT_OTP_TTL_SECONDS = 300.0
OTP_MAX_ATTEMPTS = 3
POLL_TIMEOUT_SECONDS = 15
DEFAULT_API_BASE = "https://api.telegram.org"


def canonical_checkout(project_dir: str | pathlib.Path) -> str:
    return os.path.realpath(str(project_dir))


def compute_repo_hash(checkout_path: str) -> str:
    return hashlib.sha256(checkout_path.encode("utf-8")).hexdigest()[:12]


def resolve_host_run(repo_hash: str) -> pathlib.Path:
    override = os.environ.get("SDD_HOST_RUN")
    if override:
        return pathlib.Path(override)
    tmpdir = os.environ.get("TMPDIR") or "/tmp"
    return pathlib.Path(tmpdir) / f"sdd-lite-host-{repo_hash}"


def resolve_config_dir() -> pathlib.Path:
    override = os.environ.get("SDD_TELEGRAM_CONFIG_DIR")
    if override:
        return pathlib.Path(override)
    return pathlib.Path.home() / ".config" / "sdd-lite"


def check_migration_guard(project_dir: str | pathlib.Path) -> str | None:
    """Return an error message if project_dir has an unmigrated or colliding layout."""
    root = pathlib.Path(project_dir)
    marker = root / ".sdd-lite-migration.json"
    specs = root / ".specs"
    sdd = root / ".sdd-lite"
    if os.path.lexists(marker):
        return "Migration interrupted (.sdd-lite-migration.json exists); run $sdd-lite init to resume."
    has_specs = os.path.lexists(specs)
    has_sdd = os.path.lexists(sdd)
    if has_specs and not has_sdd:
        return "Legacy .specs/ layout detected; run $sdd-lite init first."
    if has_specs and has_sdd:
        return "Layout collision: both .specs/ and .sdd-lite/ exist; resolve the collision before retrying."
    return None


def ensure_private_dir(path: pathlib.Path) -> None:
    """Create directory with 0700 permissions and verify ownership and mode."""
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    st = path.lstat()
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise PermissionError(f"Unsafe directory path (not a real directory): {path}")
    if st.st_uid != os.getuid():
        raise PermissionError(f"Directory {path} is not owned by current user")
    if stat.S_IMODE(st.st_mode) & 0o077:
        os.chmod(path, 0o700)
        st = path.lstat()
        if stat.S_IMODE(st.st_mode) & 0o077:
            raise PermissionError(f"Directory {path} must have 0700 permissions")


def validate_private_file(path: pathlib.Path) -> None:
    """Verify an existing file is regular, owned by current user, and mode 0600."""
    st = path.lstat()
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise PermissionError(f"Refusing non-regular file or symlink: {path}")
    if st.st_uid != os.getuid():
        raise PermissionError(f"File {path} is not owned by current user")
    if stat.S_IMODE(st.st_mode) & 0o077:
        raise PermissionError(f"Insecure permissions on {path}; expected mode 600 (0600)")


def atomic_write_private(path: pathlib.Path, content: str, mode: int = 0o600) -> None:
    """Atomically write a private file with restrictive permissions."""
    ensure_private_dir(path.parent)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def load_env_file(env_path: pathlib.Path) -> dict[str, str]:
    if not env_path.exists():
        return {}
    validate_private_file(env_path)
    data: dict[str, str] = {}
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        data[k.strip()] = v.strip()
    return data


def save_env_file(env_path: pathlib.Path, values: dict[str, str]) -> None:
    lines = [f"{k}={v}" for k, v in values.items() if v is not None and v != ""]
    atomic_write_private(env_path, "\n".join(lines) + "\n", mode=0o600)


def get_process_start_token(pid: int) -> str | None:
    """Return a platform-specific start-time/identity token for pid, or None if unreadable."""
    stat_path = pathlib.Path(f"/proc/{pid}/stat")
    if stat_path.exists():
        try:
            text = stat_path.read_text(encoding="utf-8", errors="replace")
            rparen = text.rfind(")")
            if rparen != -1:
                fields = text[rparen + 2 :].split()
                if len(fields) >= 20:
                    return f"linux:{fields[19]}"
        except OSError:
            return None
    try:
        res = subprocess.run(
            ["ps", "-p", str(pid), "-o", "uid=,lstart="],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if res.returncode == 0 and res.stdout.strip():
            return f"ps:{res.stdout.strip()}"
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def verify_process_identity(pid: int, expected_start_token: str | None = None) -> bool:
    """Verify pid is alive, owned by current user, running telegram_daemon.py, and matches start token."""
    if not isinstance(pid, int) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False

    cmdline_path = pathlib.Path(f"/proc/{pid}/cmdline")
    if cmdline_path.exists():
        try:
            st = cmdline_path.stat()
            if st.st_uid != os.getuid():
                return False
            cmdline = cmdline_path.read_bytes().replace(b"\x00", b" ").decode("utf-8", errors="replace")
            if "telegram_daemon.py" not in cmdline:
                return False
        except OSError:
            return False
    else:
        try:
            res = subprocess.run(
                ["ps", "-p", str(pid), "-o", "uid=,command="],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if res.returncode != 0 or not res.stdout.strip():
                return False
            parts = res.stdout.strip().split(None, 1)
            if len(parts) < 2 or int(parts[0]) != os.getuid() or "telegram_daemon.py" not in parts[1]:
                return False
        except (OSError, ValueError, subprocess.SubprocessError):
            return False

    if expected_start_token:
        actual = get_process_start_token(pid)
        if actual != expected_start_token:
            return False
    return True


class TelegramClient:
    """Minimal stdlib HTTP client for Telegram Bot API."""

    def __init__(self, token: str, api_base: str | None = None) -> None:
        self.token = token
        base = api_base or os.environ.get("SDD_TELEGRAM_API_BASE") or DEFAULT_API_BASE
        self.base_url = base.rstrip("/")

    def _call(self, method: str, payload: dict[str, Any] | None = None, timeout: float = 20.0) -> Any:
        url = f"{self.base_url}/bot{self.token}/{method}"
        body = json.dumps(payload or {}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                parsed = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Telegram API {method} HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Telegram API {method} network error: {exc.reason}") from exc
        if not parsed.get("ok"):
            raise RuntimeError(f"Telegram API {method} failed: {parsed.get('description', 'unknown error')}")
        return parsed.get("result")

    def get_me(self) -> dict[str, Any]:
        return self._call("getMe", timeout=10.0)

    def get_updates(self, offset: int = 0, timeout: int = POLL_TIMEOUT_SECONDS) -> list[dict[str, Any]]:
        res = self._call(
            "getUpdates",
            {"offset": offset, "timeout": timeout, "allowed_updates": ["message", "callback_query"]},
            timeout=float(timeout) + 5.0,
        )
        return res if isinstance(res, list) else []

    def send_message(self, chat_id: int, text: str, reply_markup: dict[str, Any] | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {"chat_id": chat_id, "text": text}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        return self._call("sendMessage", payload, timeout=10.0)

    def answer_callback_query(self, callback_query_id: str, text: str | None = None) -> Any:
        payload: dict[str, Any] = {"callback_query_id": callback_query_id}
        if text:
            payload["text"] = text
        return self._call("answerCallbackQuery", payload, timeout=10.0)


class AuthenticatedRouter:
    """Routes verified private-chat commands and callbacks to registered handlers."""

    def __init__(self) -> None:
        self._commands: dict[str, Callable[[dict[str, Any]], Any]] = {}
        self._callbacks: list[tuple[str, Callable[[dict[str, Any]], Any]]] = []

    def register_command(self, name: str, handler: Callable[[dict[str, Any]], Any]) -> None:
        self._commands[name.lstrip("/").lower()] = handler

    def register_callback(self, prefix: str, handler: Callable[[dict[str, Any]], Any]) -> None:
        self._callbacks.append((prefix, handler))

    @staticmethod
    def is_eligible_chat(chat: dict[str, Any] | None, paired_chat_id: int | None) -> bool:
        if not chat or paired_chat_id is None:
            return False
        return chat.get("type") == "private" and chat.get("id") == paired_chat_id

    def dispatch_message(
        self,
        message: dict[str, Any],
        *,
        paired_chat_id: int | None,
        state: str,
    ) -> bool:
        if state != "verified":
            return False
        chat = message.get("chat")
        if not self.is_eligible_chat(chat, paired_chat_id):
            return False
        text = (message.get("text") or "").strip()
        if not text.startswith("/"):
            return False
        parts = text.split(None, 1)
        cmd = parts[0][1:].split("@", 1)[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        handler = self._commands.get(cmd)
        if handler is None:
            return False
        handler({"chat_id": chat["id"], "command": cmd, "args": args, "message": message})
        return True

    def dispatch_callback(
        self,
        callback_query: dict[str, Any],
        *,
        paired_chat_id: int | None,
        state: str,
    ) -> bool:
        if state != "verified":
            return False
        message = callback_query.get("message") or {}
        chat = message.get("chat")
        if not self.is_eligible_chat(chat, paired_chat_id):
            return False
        data = callback_query.get("data") or ""
        for prefix, handler in self._callbacks:
            if data.startswith(prefix):
                handler(
                    {
                        "chat_id": chat["id"],
                        "callback_id": callback_query.get("id"),
                        "data": data,
                        "callback_query": callback_query,
                    }
                )
                return True
        return False


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _otp_ttl_seconds() -> float:
    raw = os.environ.get("SDD_TELEGRAM_OTP_TTL")
    if raw:
        try:
            val = float(raw)
            if val > 0:
                return val
        except ValueError:
            pass
    return DEFAULT_OTP_TTL_SECONDS


class DaemonService:
    """Single-poller host daemon managing pairing, OTP verification, IPC, and state."""

    def __init__(self, project_dir: str, config_dir: pathlib.Path) -> None:
        self.project = canonical_checkout(project_dir)
        self.repo_hash = compute_repo_hash(self.project)
        self.host_run = resolve_host_run(self.repo_hash)
        self.state_dir = telegram_runtime.state_dir_for(self.project)
        self.config_dir = config_dir
        self.env_path = config_dir / "telegram.env"
        self.lock_path = config_dir / "daemon.lock"
        self.state_path = config_dir / "daemon.json"
        self.sock_path = config_dir / "daemon.sock"
        self.log_path = config_dir / "daemon.log"
        self.host_state_path = self.host_run / "daemon-state.json"
        self.cursor_path = telegram_runtime.protocol_dir_for(self.project, self.host_run) / "daemon_cursor.json"
        self.cli_config_path = self.config_dir / "telegram_cli.json"
        self.candidate_dir = self.config_dir / "candidates" / self.repo_hash

        ensure_private_dir(self.config_dir)
        ensure_private_dir(self.host_run)

        env_data = load_env_file(self.env_path)
        self.token = env_data.get("TELEGRAM_BOT_TOKEN", "")
        if not self.token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is missing from telegram.env")
        self.bot_username = env_data.get("TELEGRAM_BOT_USERNAME", "")
        raw_chat = env_data.get("TELEGRAM_CHAT_ID", "")
        self.paired_chat_id: int | None = int(raw_chat) if raw_chat else None

        self.client = TelegramClient(self.token)
        self.router = AuthenticatedRouter()
        self.generation = secrets.token_hex(8)
        self.state = "locked"
        self.pid = os.getpid()
        self.proc_start_token = get_process_start_token(self.pid)
        self.started_at = _utc_now_iso()

        self._lock = threading.RLock()
        self._tick_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._activation_cv = threading.Condition(self._lock)
        self._otp_code: str | None = None
        self._otp_expires_at: float = 0.0
        self._otp_attempts_left: int = 0
        self._activation_result: str | None = None
        self._activation_seq: int = 0
        self._lock_fd: int | None = None
        self._server_sock: socket.socket | None = None
        self._update_offset: int = 0
        self._callback_tokens: dict[str, dict[str, Any]] = {}
        self._sent_requests: set[str] = set()
        self._last_flush_notice: str | None = None

        self._register_handlers()

    def _sanitize(self, text: str) -> str:
        out = text.replace(self.token, "[REDACTED_TOKEN]")
        if self._otp_code:
            out = out.replace(self._otp_code, "[REDACTED_OTP]")
        return out

    def log(self, message: str) -> None:
        line = f"{_utc_now_iso()} [pid={self.pid}] {self._sanitize(message)}\n"
        with self._lock:
            ensure_private_dir(self.config_dir)
            fd = os.open(self.log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                os.fchmod(fd, 0o600)
                os.write(fd, line.encode("utf-8"))
            finally:
                os.close(fd)

    def acquire_global_lock(self) -> None:
        fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o600)
        os.fchmod(fd, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            os.close(fd)
            raise RuntimeError("Another Telegram daemon instance already holds daemon.lock") from exc
        self._lock_fd = fd

    def write_state_files(self) -> None:
        with self._lock:
            payload = {
                "pid": self.pid,
                "proc_start_token": self.proc_start_token,
                "project": self.project,
                "repo_hash": self.repo_hash,
                "host_run": str(self.host_run),
                "generation": self.generation,
                "state": self.state,
                "paired": self.paired_chat_id is not None,
                "started_at": self.started_at,
                "updated_at": _utc_now_iso(),
                "socket_path": str(self.sock_path),
            }
            atomic_write_private(self.state_path, json.dumps(payload, indent=2) + "\n", mode=0o600)
            host_payload = {
                "pid": self.pid,
                "proc_start_token": self.proc_start_token,
                "project": self.project,
                "repo_hash": self.repo_hash,
                "generation": self.generation,
                "state": self.state,
                "available": self.state == "verified" and self.paired_chat_id is not None,
                "updated_at": _utc_now_iso(),
            }
            atomic_write_private(self.host_state_path, json.dumps(host_payload, indent=2) + "\n", mode=0o600)
            telegram_runtime.publish_daemon_state(
                self.project,
                self.host_run,
                pid=self.pid,
                generation=self.generation,
                verified=(self.state == "verified" and self.paired_chat_id is not None),
                state=self.state,
            )

    def clear_state_files(self) -> None:
        telegram_runtime.retire_on_daemon_unavailable(checkout=self.project, host_run=self.host_run)
        proto_daemon = telegram_runtime.protocol_dir_for(self.project, self.host_run) / "daemon.json"
        for p in (self.sock_path, self.state_path, self.host_state_path, proto_daemon):
            try:
                p.unlink()
            except OSError:
                pass

    def _begin_activation(self) -> dict[str, Any]:
        with self._lock:
            self.generation = secrets.token_hex(8)
            self.state = "locked"
            self._otp_code = f"{secrets.randbelow(1_000_000):06d}"
            self._otp_expires_at = time.monotonic() + _otp_ttl_seconds()
            self._otp_attempts_left = OTP_MAX_ATTEMPTS
            self._activation_result = None
            self._activation_seq += 1
            self._callback_tokens.clear()
            self._sent_requests.clear()
            otp = self._otp_code
            paired = self.paired_chat_id is not None
            self.write_state_files()
            telegram_runtime.retire_on_daemon_unavailable(checkout=self.project, host_run=self.host_run)
            self._activation_cv.notify_all()

        self.log("Activation started; daemon locked pending OTP verification")
        if paired and self.paired_chat_id is not None:
            try:
                self.client.send_message(
                    self.paired_chat_id,
                    "SDD Lite activation requested. Reply with the 6-digit verification code shown in your terminal.",
                )
            except Exception as exc:
                self.log(f"Failed to send reactivation prompt: {exc}")

        return {
            "ok": True,
            "otp": otp,
            "bot_username": self.bot_username,
            "paired": paired,
            "generation": self.generation,
            "seq": self._activation_seq,
        }

    def _wait_activation(self, seq: int) -> dict[str, Any]:
        with self._activation_cv:
            while not self._stop_event.is_set():
                if seq != self._activation_seq:
                    return {"ok": False, "status": "superseded"}
                if self._activation_result is not None:
                    return {"ok": self._activation_result == "verified", "status": self._activation_result}
                if self._otp_code is not None:
                    remaining = self._otp_expires_at - time.monotonic()
                    if remaining <= 0:
                        self._expire_otp_locked()
                        return {"ok": False, "status": "expired"}
                    self._activation_cv.wait(timeout=min(remaining, 0.25))
                else:
                    return {"ok": False, "status": self._activation_result or "cancelled"}
            return {"ok": False, "status": "daemon_stopped"}

    def _cancel_activation(self, seq: int | None = None) -> dict[str, Any]:
        with self._activation_cv:
            if seq is None or seq == self._activation_seq:
                self._otp_code = None
                self._otp_expires_at = 0.0
                self._otp_attempts_left = 0
                if self._activation_result is None:
                    self._activation_result = "cancelled"
                self._activation_cv.notify_all()
        self.log("Pending activation cancelled")
        return {"ok": True}

    def _expire_otp_locked(self) -> None:
        self._otp_code = None
        self._otp_expires_at = 0.0
        self._otp_attempts_left = 0
        self._activation_result = "expired"
        self._activation_cv.notify_all()

    def _handle_otp_submission(self, chat_id: int, candidate: str) -> None:
        notify_text: str | None = None
        with self._activation_cv:
            if self._otp_code is None:
                return
            if time.monotonic() > self._otp_expires_at:
                self._expire_otp_locked()
                notify_text = "Verification code expired. Re-run $sdd-lite telegram-bot status=on in your terminal."
            elif secrets.compare_digest(candidate, self._otp_code):
                self._otp_code = None
                self._otp_expires_at = 0.0
                self._otp_attempts_left = 0
                self.paired_chat_id = chat_id
                self.state = "verified"
                self._activation_result = "verified"
                save_env_file(
                    self.env_path,
                    {
                        "TELEGRAM_BOT_TOKEN": self.token,
                        "TELEGRAM_BOT_USERNAME": self.bot_username,
                        "TELEGRAM_CHAT_ID": str(chat_id),
                    },
                )
                self.write_state_files()
                self._activation_cv.notify_all()
                notify_text = (
                    f"Verified and bound to project: {self.project}\n"
                    "Commands: /status, /backlog <idea>, /sdd status, "
                    "/sdd autopilot status|pause|stop, /sdd <backlog|spec|plan|bug|review|init|refine>"
                )
            else:
                self._otp_attempts_left -= 1
                if self._otp_attempts_left <= 0:
                    self._otp_code = None
                    self._otp_expires_at = 0.0
                    self._activation_result = "attempts_exhausted"
                    self._activation_cv.notify_all()
                    notify_text = "Too many invalid attempts. Re-run $sdd-lite telegram-bot status=on in your terminal."
                else:
                    notify_text = f"Invalid verification code ({self._otp_attempts_left} attempts remaining)."

        if notify_text:
            try:
                self.client.send_message(chat_id, notify_text)
            except Exception as exc:
                self.log(f"Failed to send verification response: {exc}")

    def _process_update(self, update: dict[str, Any]) -> None:
        if "message" in update:
            msg = update["message"]
            chat = msg.get("chat") or {}
            if chat.get("type") != "private":
                return
            chat_id = chat.get("id")
            if not isinstance(chat_id, int):
                return
            if self.paired_chat_id is not None and chat_id != self.paired_chat_id:
                return

            text = (msg.get("text") or "").strip()
            with self._lock:
                has_pending_otp = self._otp_code is not None

            if has_pending_otp:
                m_start = re.match(r"^/start(?:@\S+)?\s+(\d{6})$", text)
                m_code = re.match(r"^(\d{6})$", text)
                if m_start:
                    self._handle_otp_submission(chat_id, m_start.group(1))
                    return
                if m_code:
                    self._handle_otp_submission(chat_id, m_code.group(1))
                    return
                if re.match(r"^/start(?:@\S+)?$", text):
                    try:
                        self.client.send_message(
                            chat_id,
                            "Please reply with the 6-digit verification code shown in your terminal.",
                        )
                    except Exception as exc:
                        self.log(f"Failed to prompt for code: {exc}")
                    return

            if self.state != "verified":
                return

            if not self.router.dispatch_message(msg, paired_chat_id=self.paired_chat_id, state=self.state):
                if re.match(r"^/(start|help)(?:@\S+)?$", text):
                    try:
                        self.client.send_message(
                            chat_id,
                            f"Connected to {self.project}. Use /help to see available commands.",
                        )
                    except Exception as exc:
                        self.log(f"Failed to reply to {text}: {exc}")

        elif "callback_query" in update:
            cb = update["callback_query"]
            msg = cb.get("message") or {}
            chat = msg.get("chat") or {}
            if chat.get("type") != "private":
                return
            chat_id = chat.get("id")
            if self.paired_chat_id is None or chat_id != self.paired_chat_id:
                return
            if self.state != "verified":
                return
            self.router.dispatch_callback(cb, paired_chat_id=self.paired_chat_id, state=self.state)

    def _register_handlers(self) -> None:
        self.router.register_command("start", self._handle_help_command)
        self.router.register_command("help", self._handle_help_command)
        self.router.register_command("status", self._handle_status_command)
        self.router.register_command("backlog", self._handle_backlog_command)
        self.router.register_command("sdd", self._handle_sdd_command)
        self.router.register_callback("", self._handle_callback)

    def _send_chunked(self, chat_id: int, text: str, reply_markup: dict[str, Any] | None = None) -> None:
        chunks = telegram_delegate.chunk_text(text) if text else ["(empty)"]
        for idx, chunk in enumerate(chunks):
            rm = reply_markup if idx == len(chunks) - 1 else None
            self.client.send_message(chat_id, chunk, reply_markup=rm)

    def _register_callback(self, payload: dict[str, Any]) -> str:
        tok = secrets.token_urlsafe(12)
        with self._lock:
            self._callback_tokens[tok] = payload
            if len(self._callback_tokens) > 500:
                oldest = next(iter(self._callback_tokens))
                self._callback_tokens.pop(oldest, None)
        return tok

    def _inline_keyboard(self, buttons: list[tuple[str, dict[str, Any]]]) -> dict[str, Any]:
        row = [{"text": label, "callback_data": self._register_callback(payload)} for label, payload in buttons]
        return {"inline_keyboard": [row]}

    def _handle_help_command(self, ctx: dict[str, Any]) -> None:
        chat_id = ctx["chat_id"]
        msg = (
            f"Connected to {self.project}.\n"
            "Available commands:\n"
            "- /status — live runner & quota status\n"
            "- /backlog <idea> — queue an idea for safe backlog flush\n"
            "- /sdd status — live runner & quota status\n"
            "- /sdd autopilot status|pause|stop — monitor or control live run\n"
            "- /sdd <backlog|spec|plan|bug|review|init|refine> [args] — sandboxed planning command"
        )
        self.client.send_message(chat_id, msg)

    def _handle_status_command(self, ctx: dict[str, Any]) -> None:
        chat_id = ctx["chat_id"]
        st = telegram_status.get_status(project_dir=self.project, host_run_dir=self.host_run)
        self._send_chunked(chat_id, telegram_status.format_status(st))

    def _handle_backlog_command(self, ctx: dict[str, Any]) -> None:
        chat_id = ctx["chat_id"]
        res = telegram_queue.enqueue_idea(self.project, ctx.get("args", ""), config_dir=self.config_dir)
        if not res.get("ok"):
            self.client.send_message(chat_id, res.get("error", "Failed to queue idea."))
            return
        short_id = res["id"][:8]
        fres = telegram_queue.flush_queue_if_eligible(
            self.project,
            config_dir=self.config_dir,
            host_run=self.host_run,
            state_dir=self.state_dir,
        )
        status = fres.get("status")
        if status == "flushed":
            self.client.send_message(
                chat_id,
                f"Queued idea {short_id} and flushed {fres['flushed']} item(s) to {fres['backlog_path']}.",
            )
            self._last_flush_notice = None
        elif status == "dirty":
            self.client.send_message(
                chat_id,
                f"Queued idea {short_id}. Worktree has uncommitted changes; will flush automatically when clean.",
            )
        elif status == "deferred":
            self.client.send_message(
                chat_id,
                f"Queued idea {short_id}. Autopilot run is active; will flush at the next safe point or after run ends.",
            )
        elif status == "error":
            self.client.send_message(
                chat_id,
                f"Queued idea {short_id}; backlog flush deferred: {fres.get('reason')}",
            )
        else:
            self.client.send_message(chat_id, f"Queued idea {short_id}.")

    def _handle_autopilot_control(self, chat_id: int, subcommand: str) -> None:
        run_rec = telegram_runtime.read_run_state(self.project, self.host_run)
        locked = telegram_runtime.is_autopilot_locked(self.project, self.state_dir)
        active = bool(run_rec and run_rec.get("state") != "finished" and locked)

        if subcommand == "status":
            if not active or not run_rec:
                self.client.send_message(chat_id, "Autopilot status: idle (no active run).")
                return
            ctrls = telegram_runtime.check_controls(run_rec["run_id"], checkout=self.project, host_run=self.host_run)
            lines = [
                f"Autopilot run: {run_rec['run_id']}",
                f"Pace: {run_rec.get('pace')} · State: {run_rec.get('state')}",
                f"Active item: {run_rec.get('active_item') or 'none'} · Safe point: {bool(run_rec.get('safe_point'))}",
                f"Pending controls: pause={ctrls['pause']}, stop={ctrls['stop']}",
            ]
            self.client.send_message(chat_id, "\n".join(lines))
            return

        if not active or not run_rec:
            self.client.send_message(chat_id, f"No active Autopilot run; `{subcommand}` not queued.")
            return

        nonce = secrets.token_urlsafe(16)
        ok, reason = telegram_runtime.set_control(
            run_rec["run_id"],
            subcommand,
            self.generation,
            nonce,
            checkout=self.project,
            host_run=self.host_run,
        )
        if ok:
            self.client.send_message(
                chat_id,
                f"Acknowledged `{subcommand}` for run {run_rec['run_id'][:8]}; takes effect at next safe boundary.",
            )
        else:
            self.client.send_message(chat_id, f"Control `{subcommand}` rejected ({reason}).")

    def _handle_sdd_command(self, ctx: dict[str, Any]) -> None:
        chat_id = ctx["chat_id"]
        args = ctx.get("args", "").strip()
        raw_text = f"/sdd {args}".strip()
        parsed = telegram_delegate.parse_sdd_command(raw_text)
        if not parsed.allowed:
            self.client.send_message(chat_id, parsed.error)
            return
        if parsed.is_native:
            if parsed.command == "status":
                self._handle_status_command(ctx)
                return
            if parsed.command == "autopilot":
                self._handle_autopilot_control(chat_id, parsed.subcommand)
                return
            self.client.send_message(chat_id, f"Unsupported native command: {parsed.command}")
            return

        res = telegram_delegate.run_delegated_command(
            raw_text,
            checkout=self.project,
            config_path=self.cli_config_path,
            candidate_dir=self.candidate_dir,
            state_dir=self.state_dir,
        )
        self._send_chunked(chat_id, res.text)
        for chunk in res.diff_chunks:
            self.client.send_message(chat_id, chunk)
        if res.ok and res.candidate_id and res.choices:
            kb = self._inline_keyboard(
                [
                    (
                        ch,
                        {
                            "kind": "candidate",
                            "candidate_id": res.candidate_id,
                            "nonce": res.nonce,
                            "choice": ch,
                            "generation": self.generation,
                        },
                    )
                    for ch in res.choices
                ]
            )
            self.client.send_message(
                chat_id,
                f"Candidate {res.candidate_id[:8]} ready. Choose an action:",
                reply_markup=kb,
            )

    def _handle_callback(self, ctx: dict[str, Any]) -> None:
        chat_id = ctx["chat_id"]
        cb_id = ctx.get("callback_id") or ""
        data = ctx.get("data") or ""
        with self._lock:
            entry = self._callback_tokens.pop(data, None)
            current_gen = self.generation

        if not entry or entry.get("generation") != current_gen:
            try:
                if cb_id:
                    self.client.answer_callback_query(cb_id, "Stale or invalid callback")
                self.client.send_message(chat_id, "Rejected: stale, expired, or superseded callback.")
            except Exception as exc:
                self.log(f"Failed to answer stale callback: {exc}")
            return

        kind = entry.get("kind")
        if kind == "runtime":
            ok, reason = telegram_runtime.submit_decision(
                entry["run_id"],
                entry["request_id"],
                entry["choice"],
                entry["nonce"],
                current_gen,
                checkout=self.project,
                host_run=self.host_run,
            )
            if cb_id:
                self.client.answer_callback_query(cb_id, f"Accepted: {entry['choice']}" if ok else f"Rejected: {reason}")
            if ok:
                self.client.send_message(chat_id, f"Decision accepted: {entry['choice']} (run {entry['run_id'][:8]}).")
            else:
                self.client.send_message(chat_id, f"Decision rejected ({reason}).")
            return

        if kind == "candidate":
            cid = entry["candidate_id"]
            nonce = entry["nonce"]
            choice = entry["choice"]
            if choice == "Apply":
                res = telegram_delegate.apply_candidate(
                    cid,
                    nonce,
                    checkout=self.project,
                    candidate_dir=self.candidate_dir,
                    state_dir=self.state_dir,
                )
            elif choice == "Reject":
                res = telegram_delegate.reject_candidate(cid, nonce, candidate_dir=self.candidate_dir)
            elif choice == "Commit":
                res = telegram_delegate.commit_candidate(
                    cid,
                    nonce,
                    checkout=self.project,
                    candidate_dir=self.candidate_dir,
                    state_dir=self.state_dir,
                )
            elif choice == "Keep uncommitted":
                res = telegram_delegate.keep_uncommitted(cid, nonce, candidate_dir=self.candidate_dir)
            else:
                res = telegram_delegate.DelegateResult(ok=False, text=f"Unsupported candidate choice: {choice}")

            if cb_id:
                self.client.answer_callback_query(cb_id, choice if res.ok else "Rejected")
            rm = None
            if res.ok and res.choices:
                rm = self._inline_keyboard(
                    [
                        (
                            ch,
                            {
                                "kind": "candidate",
                                "candidate_id": cid,
                                "nonce": res.nonce,
                                "choice": ch,
                                "generation": current_gen,
                            },
                        )
                        for ch in res.choices
                    ]
                )
            self._send_chunked(chat_id, res.text, reply_markup=rm)

    def _load_event_cursor(self) -> tuple[dict[str, Any] | None, list[str]]:
        if not self.cursor_path.exists() or self.cursor_path.is_symlink():
            return None, []
        try:
            data = json.loads(self.cursor_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data.get("cursor"), list(data.get("seen_ids", []))
        except (OSError, ValueError):
            pass
        return None, []

    def _save_event_cursor(self, cursor: dict[str, Any], seen_ids: list[str]) -> None:
        atomic_write_private(
            self.cursor_path,
            json.dumps({"cursor": cursor, "seen_ids": seen_ids[-500:]}, indent=2) + "\n",
            mode=0o600,
        )

    @staticmethod
    def _format_runtime_event(ev: dict[str, Any]) -> str:
        etype = ev.get("event_type", "UNKNOWN")
        pace = ev.get("pace", "")
        item = ev.get("item") or ""
        branch = ev.get("branch") or ""
        detail = ev.get("detail") or ""
        if etype == "DELIVERED_AND_VERIFIED":
            return f"DELIVERED_AND_VERIFIED: {item} ({branch}) [{pace}]"
        if etype == "BOOTSTRAP_PAUSE":
            return f"BOOTSTRAP_PAUSE: {item} [{pace}] {detail}".strip()
        if etype == "BLOCKED":
            return f"BLOCKED: {item} [{pace}] {detail}".strip()
        if etype == "DELIVERY_FAILED":
            return f"DELIVERY_FAILED: {item} [{pace}] {detail}".strip()
        if etype == "HOST_FINISHED":
            return f"HOST_FINISHED [{pace}]: {detail}".strip()
        return f"{etype}: {item} {detail}".strip()

    def tick_host_integration(self) -> None:
        """Process runtime events, pending decision requests, and eligible backlog flushes."""
        with self._tick_lock:
            with self._lock:
                if self.state != "verified" or self.paired_chat_id is None:
                    return
                chat_id = self.paired_chat_id
                gen = self.generation

            cursor, seen_ids = self._load_event_cursor()
            seen_set = set(seen_ids)
            events, new_cursor = telegram_runtime.read_events(cursor, checkout=self.project, host_run=self.host_run)
            cursor_changed = new_cursor != cursor
            for ev in events:
                eid = ev.get("event_id")
                if not eid or eid in seen_set:
                    continue
                try:
                    self.client.send_message(chat_id, self._format_runtime_event(ev))
                    seen_ids.append(eid)
                    seen_set.add(eid)
                    cursor_changed = True
                except Exception as exc:
                    self.log(f"Failed to send event {eid}: {exc}")
                    break
            if cursor_changed:
                self._save_event_cursor(new_cursor, seen_ids)

            # Surface pending decision requests for current generation
            req_dir = telegram_runtime.protocol_dir_for(self.project, self.host_run) / "requests"
            run_rec = telegram_runtime.read_run_state(self.project, self.host_run)
            if req_dir.is_dir() and run_rec and run_rec.get("state") != "finished":
                for req_file in sorted(req_dir.glob("*.json")):
                    if req_file.is_symlink():
                        continue
                    try:
                        req = json.loads(req_file.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        continue
                    rid = req.get("request_id")
                    if (
                        not rid
                        or req.get("status") != "pending"
                        or req.get("daemon_generation") != gen
                        or req.get("run_id") != run_rec.get("run_id")
                    ):
                        continue
                    with self._lock:
                        if rid in self._sent_requests:
                            continue
                        self._sent_requests.add(rid)
                    choices = list(req.get("choices") or [])
                    kb = self._inline_keyboard(
                        [
                            (
                                ch,
                                {
                                    "kind": "runtime",
                                    "run_id": req["run_id"],
                                    "request_id": rid,
                                    "nonce": req["nonce"],
                                    "choice": ch,
                                    "generation": gen,
                                },
                            )
                            for ch in choices
                        ]
                    )
                    header = f"Decision required ({req.get('kind')}) for {req.get('item') or 'run'} [{req.get('pace')}]:"
                    reason = req.get("reason") or "Choose an action:"
                    try:
                        self.client.send_message(chat_id, f"{header}\n{reason}", reply_markup=kb)
                    except Exception as exc:
                        self.log(f"Failed to send decision request {rid}: {exc}")
                        with self._lock:
                            self._sent_requests.discard(rid)

            # Poll-triggered backlog flush
            fres = telegram_queue.flush_queue_if_eligible(
                self.project,
                config_dir=self.config_dir,
                host_run=self.host_run,
                state_dir=self.state_dir,
            )
            fstatus = fres.get("status")
            if fstatus == "flushed" and fres.get("flushed", 0) > 0:
                self._last_flush_notice = None
                try:
                    self.client.send_message(
                        chat_id,
                        f"Flushed {fres['flushed']} queued idea(s) to {fres['backlog_path']}.",
                    )
                except Exception as exc:
                    self.log(f"Failed to send flush notice: {exc}")
            elif fstatus in ("dirty", "error"):
                notice = f"{fstatus}:{fres.get('reason', '')}"
                if notice != self._last_flush_notice:
                    self._last_flush_notice = notice
                    try:
                        self.client.send_message(
                            chat_id,
                            f"Queued idea(s) preserved; flush waiting ({fres.get('reason')}).",
                        )
                    except Exception as exc:
                        self.log(f"Failed to send flush wait notice: {exc}")
            elif fstatus in ("empty", "recovered"):
                self._last_flush_notice = None

    def _host_tick_loop(self) -> None:
        raw_interval = os.environ.get("SDD_TELEGRAM_POLL_INTERVAL", "0.25")
        try:
            interval = max(0.05, float(raw_interval))
        except ValueError:
            interval = 0.25
        while not self._stop_event.is_set():
            try:
                self.tick_host_integration()
            except Exception as exc:
                self.log(f"Host integration tick error: {exc}")
            self._stop_event.wait(interval)

    def _poll_loop(self) -> None:
        raw_to = os.environ.get("SDD_TELEGRAM_POLL_TIMEOUT")
        try:
            poll_timeout = max(1, int(raw_to)) if raw_to else POLL_TIMEOUT_SECONDS
        except ValueError:
            poll_timeout = POLL_TIMEOUT_SECONDS
        while not self._stop_event.is_set():
            with self._activation_cv:
                if self._otp_code is not None and time.monotonic() > self._otp_expires_at:
                    self._expire_otp_locked()
            try:
                updates = self.client.get_updates(offset=self._update_offset, timeout=poll_timeout)
                for upd in updates:
                    uid = upd.get("update_id")
                    if isinstance(uid, int) and uid >= self._update_offset:
                        self._update_offset = uid + 1
                    self._process_update(upd)
            except Exception as exc:
                if not self._stop_event.is_set():
                    self.log(f"Polling error: {exc}")
                    self._stop_event.wait(0.5)

    def _handle_ipc_client(self, conn: socket.socket) -> None:
        try:
            raw = conn.recv(65536)
            if not raw:
                return
            req = json.loads(raw.decode("utf-8"))
            op = req.get("op")
            if op == "ping":
                with self._lock:
                    resp = {
                        "ok": True,
                        "pid": self.pid,
                        "project": self.project,
                        "generation": self.generation,
                        "state": self.state,
                        "paired": self.paired_chat_id is not None,
                    }
            elif op == "begin_activation":
                resp = self._begin_activation()
            elif op == "wait_activation":
                resp = self._wait_activation(int(req.get("seq", 0)))
            elif op == "cancel_activation":
                resp = self._cancel_activation(req.get("seq"))
            elif op == "shutdown":
                self.log("Shutdown requested via IPC")
                self._stop_event.set()
                with self._activation_cv:
                    self._activation_cv.notify_all()
                resp = {"ok": True}
            else:
                resp = {"ok": False, "error": f"unknown op: {op}"}
            conn.sendall((json.dumps(resp) + "\n").encode("utf-8"))
        except Exception as exc:
            try:
                conn.sendall((json.dumps({"ok": False, "error": str(exc)}) + "\n").encode("utf-8"))
            except OSError:
                pass
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def serve(self) -> int:
        self.acquire_global_lock()
        if self.sock_path.exists():
            self.sock_path.unlink()
        srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        srv.bind(str(self.sock_path))
        os.chmod(self.sock_path, 0o600)
        srv.listen(16)
        srv.settimeout(0.25)
        self._server_sock = srv

        def _on_signal(_signum, _frame):
            self._stop_event.set()
            with self._activation_cv:
                self._activation_cv.notify_all()

        signal.signal(signal.SIGTERM, _on_signal)
        signal.signal(signal.SIGINT, _on_signal)

        self.write_state_files()
        self.log(f"Daemon started for project {self.project}")

        poller = threading.Thread(target=self._poll_loop, daemon=True)
        ticker = threading.Thread(target=self._host_tick_loop, daemon=True)
        poller.start()
        ticker.start()
        try:
            while not self._stop_event.is_set():
                try:
                    conn, _ = srv.accept()
                except socket.timeout:
                    continue
                except OSError:
                    break
                t = threading.Thread(target=self._handle_ipc_client, args=(conn,), daemon=True)
                t.start()
        finally:
            self._stop_event.set()
            with self._activation_cv:
                self._otp_code = None
                self._activation_cv.notify_all()
            poller.join(timeout=2.0)
            ticker.join(timeout=2.0)
            try:
                srv.close()
            except OSError:
                pass
            telegram_delegate.cleanup_all_candidates(self.candidate_dir)
            self.clear_state_files()
            self.log("Daemon stopped")
            if self._lock_fd is not None:
                try:
                    fcntl.flock(self._lock_fd, fcntl.LOCK_UN)
                    os.close(self._lock_fd)
                except OSError:
                    pass
        return 0


def ipc_call(sock_path: pathlib.Path, payload: dict[str, Any], timeout: float = 10.0) -> dict[str, Any]:
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect(str(sock_path))
        sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
        chunks: list[bytes] = []
        while True:
            data = sock.recv(65536)
            if not data:
                break
            chunks.append(data)
            if b"\n" in data:
                break
        return json.loads(b"".join(chunks).decode("utf-8"))
    finally:
        sock.close()


def read_verified_daemon_state(config_dir: pathlib.Path) -> dict[str, Any] | None:
    state_path = config_dir / "daemon.json"
    sock_path = config_dir / "daemon.sock"
    if not state_path.exists():
        return None
    try:
        validate_private_file(state_path)
        data = json.loads(state_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    pid = data.get("pid")
    start_tok = data.get("proc_start_token")
    if not verify_process_identity(pid, start_tok):
        return None
    if sock_path.exists():
        try:
            ping = ipc_call(sock_path, {"op": "ping"}, timeout=2.0)
            if ping.get("ok") and ping.get("pid") == pid:
                data.update(ping)
                return data
        except Exception:
            return None
    return None


def stop_existing_daemon(config_dir: pathlib.Path) -> None:
    state = read_verified_daemon_state(config_dir)
    sock_path = config_dir / "daemon.sock"
    if state is not None:
        pid = state["pid"]
        if sock_path.exists():
            try:
                ipc_call(sock_path, {"op": "shutdown"}, timeout=2.0)
            except Exception:
                pass
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline:
            if not verify_process_identity(pid, state.get("proc_start_token")):
                break
            time.sleep(0.05)
        else:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
            time.sleep(0.2)

    # Clean up stale files if no live daemon holds daemon.lock
    lock_path = config_dir / "daemon.lock"
    if lock_path.exists():
        fd = os.open(lock_path, os.O_RDWR)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
            for p in (sock_path, config_dir / "daemon.json"):
                try:
                    p.unlink()
                except OSError:
                    pass
        except OSError:
            pass
        finally:
            os.close(fd)
    else:
        for p in (sock_path, config_dir / "daemon.json"):
            try:
                p.unlink()
            except OSError:
                pass


def cmd_on(project_dir: str, config_dir: pathlib.Path) -> int:
    if not sys.stdin.isatty():
        print("Error: telegram-bot status=on must be run interactively in a host terminal.", file=sys.stderr)
        return 1

    ensure_private_dir(config_dir)
    env_path = config_dir / "telegram.env"
    env_data = load_env_file(env_path)
    token = env_data.get("TELEGRAM_BOT_TOKEN", "")
    bot_username = env_data.get("TELEGRAM_BOT_USERNAME", "")

    if not token:
        print("Telegram bot setup:")
        print("1. Open @BotFather on Telegram and run /newbot to create your bot.")
        print("2. Recommended: run /setjoingroups in @BotFather and choose Disable.")
        token = getpass.getpass("Enter BotFather token (hidden): ").strip()
        if not token:
            print("Error: empty bot token.", file=sys.stderr)
            return 1
        client = TelegramClient(token)
        me = client.get_me()
        bot_username = me.get("username", "")
        env_data["TELEGRAM_BOT_TOKEN"] = token
        env_data["TELEGRAM_BOT_USERNAME"] = bot_username
        save_env_file(env_path, env_data)
    elif not bot_username:
        client = TelegramClient(token)
        me = client.get_me()
        bot_username = me.get("username", "")
        env_data["TELEGRAM_BOT_USERNAME"] = bot_username
        save_env_file(env_path, env_data)

    checkout = canonical_checkout(project_dir)
    existing = read_verified_daemon_state(config_dir)
    if existing is not None and existing.get("project") != checkout:
        old_hash = compute_repo_hash(existing["project"])
        stop_existing_daemon(config_dir)
        old_host_state = resolve_host_run(old_hash) / "daemon-state.json"
        try:
            old_host_state.unlink()
        except OSError:
            pass
        existing = None

    sock_path = config_dir / "daemon.sock"
    if existing is None:
        script_path = os.path.realpath(__file__)
        subprocess.Popen(
            [sys.executable, script_path, "--project", checkout, "_serve"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            close_fds=True,
        )
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            if sock_path.exists():
                try:
                    ping = ipc_call(sock_path, {"op": "ping"}, timeout=1.0)
                    if ping.get("ok"):
                        break
                except Exception:
                    pass
            time.sleep(0.05)
        else:
            print("Error: daemon failed to start.", file=sys.stderr)
            return 1

    act = ipc_call(sock_path, {"op": "begin_activation"}, timeout=10.0)
    if not act.get("ok"):
        print(f"Error: failed to begin activation: {act}", file=sys.stderr)
        return 1

    otp = act["otp"]
    seq = act["seq"]
    paired = act["paired"]
    uname = act.get("bot_username") or bot_username
    if paired:
        print(f"Reactivating Telegram daemon for {checkout} (@{uname}).")
        print("A prompt has been sent to your paired private chat.")
        print(f"One-time verification code: {otp}")
    else:
        print(f"Pairing Telegram bot @{uname} for {checkout}.")
        print(f"Open a PRIVATE chat with @{uname}, press Start, and send: /start {otp}")
        print(f"One-time verification code: {otp}")
    sys.stdout.flush()

    try:
        ttl = _otp_ttl_seconds() + 10.0
        res = ipc_call(sock_path, {"op": "wait_activation", "seq": seq}, timeout=ttl)
    except KeyboardInterrupt:
        try:
            ipc_call(sock_path, {"op": "cancel_activation", "seq": seq}, timeout=2.0)
        except Exception:
            pass
        print("\nActivation interrupted; pending code invalidated.", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Error: lost connection to daemon during verification: {exc}", file=sys.stderr)
        return 1

    status = res.get("status")
    if status == "verified":
        print(f"Telegram connection verified and active for {checkout}.")
        return 0
    print(f"Telegram verification failed ({status}).", file=sys.stderr)
    return 1


def cmd_off(project_dir: str, config_dir: pathlib.Path) -> int:
    checkout = canonical_checkout(project_dir)
    repo_hash = compute_repo_hash(checkout)
    stop_existing_daemon(config_dir)
    host_state = resolve_host_run(repo_hash) / "daemon-state.json"
    try:
        host_state.unlink()
    except OSError:
        pass
    print(f"Telegram daemon stopped for {checkout}.")
    return 0


def cmd_status(project_dir: str, config_dir: pathlib.Path) -> int:
    checkout = canonical_checkout(project_dir)
    state = read_verified_daemon_state(config_dir)
    if state is None:
        print(f"Status: stopped (current checkout: {checkout})")
    else:
        print(
            f"Status: {state.get('state', 'unknown')} | "
            f"PID: {state.get('pid')} | "
            f"Project: {state.get('project')} | "
            f"Paired: {state.get('paired')}"
        )
    log_path = config_dir / "daemon.log"
    if log_path.exists():
        try:
            lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-10:]
            if lines:
                print("Recent daemon log:")
                for ln in lines:
                    print(f"  {ln}")
        except OSError:
            pass
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="SDD Lite Telegram host control daemon")
    parser.add_argument("--project", default=os.getcwd(), help="Project checkout directory")
    parser.add_argument("action", help="Action: on|off|status|status=on|status=off|status=status")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    action = args.action.strip().lower()
    if action.startswith("status="):
        action = action.split("=", 1)[1]

    guard_err = check_migration_guard(args.project)
    if guard_err:
        print(f"Error: {guard_err}", file=sys.stderr)
        return 1

    config_dir = resolve_config_dir()
    if action == "on":
        return cmd_on(args.project, config_dir)
    if action == "off":
        return cmd_off(args.project, config_dir)
    if action == "status":
        return cmd_status(args.project, config_dir)
    if action == "_serve":
        service = DaemonService(args.project, config_dir)
        return service.serve()
    print(f"Error: unsupported action '{args.action}' (expected on, off, or status).", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
