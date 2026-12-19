#!/usr/bin/env python3
"""Tests for S024-01 / S024-02 Telegram daemon activation, pairing, and lifecycle."""

import hashlib
import http.server
import json
import os
import pathlib
import pty
import queue
import re
import shutil
import socketserver
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest


ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "skills" / "sdd-lite" / "scripts"
DAEMON_SCRIPT = SCRIPTS_DIR / "telegram_daemon.py"


class FakeTelegramState:
    """In-memory fake Telegram Bot API state."""

    def __init__(self, bot_username: str = "sdd_test_bot") -> None:
        self.bot_username = bot_username
        self.valid_token = "123456:TEST_TOKEN_SECRET"
        self.updates: queue.Queue[dict] = queue.Queue()
        self.sent_messages: list[dict] = []
        self.answered_callbacks: list[dict] = []
        self.get_me_calls = 0
        self.get_updates_calls = 0
        self._lock = threading.Lock()
        self._next_update_id = 100

    def push_message(
        self,
        *,
        chat_id: int,
        text: str,
        chat_type: str = "private",
        from_id: int | None = None,
    ) -> int:
        with self._lock:
            uid = self._next_update_id
            self._next_update_id += 1
        self.updates.put(
            {
                "update_id": uid,
                "message": {
                    "message_id": uid,
                    "from": {"id": from_id if from_id is not None else chat_id, "is_bot": False},
                    "chat": {"id": chat_id, "type": chat_type},
                    "text": text,
                },
            }
        )
        return uid

    def push_callback(
        self,
        *,
        chat_id: int,
        data: str,
        chat_type: str = "private",
        callback_id: str = "cb-1",
    ) -> int:
        with self._lock:
            uid = self._next_update_id
            self._next_update_id += 1
        self.updates.put(
            {
                "update_id": uid,
                "callback_query": {
                    "id": callback_id,
                    "from": {"id": chat_id, "is_bot": False},
                    "message": {"message_id": uid, "chat": {"id": chat_id, "type": chat_type}},
                    "data": data,
                },
            }
        )
        return uid


class FakeTelegramServer:
    """Local HTTP server emulating Telegram Bot API endpoints."""

    def __init__(self, state: FakeTelegramState) -> None:
        self.state = state
        self.httpd = None
        self.thread = None
        self.base_url = ""

    def __enter__(self) -> "FakeTelegramServer":
        state = self.state

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format, *args):  # noqa: A002
                pass

            def do_POST(self):  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8") or "{}")
                self._handle(payload)

            def do_GET(self):  # noqa: N802
                self._handle({})

            def _send_json(self, code: int, body: dict) -> None:
                data = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def _handle(self, payload: dict) -> None:
                path = self.path.split("?", 1)[0]
                m = re.match(r"^/bot([^/]+)/([^/]+)$", path)
                if not m:
                    self._send_json(404, {"ok": False, "description": "not found"})
                    return
                token, method = m.group(1), m.group(2)
                if token != state.valid_token:
                    self._send_json(401, {"ok": False, "description": "Unauthorized"})
                    return
                if method == "getMe":
                    state.get_me_calls += 1
                    self._send_json(
                        200,
                        {"ok": True, "result": {"id": 999, "is_bot": True, "username": state.bot_username}},
                    )
                    return
                if method == "getUpdates":
                    state.get_updates_calls += 1
                    offset = int(payload.get("offset", 0))
                    items = []
                    # Non-blocking drain; wait briefly if empty so poller stays responsive
                    try:
                        first = state.updates.get(timeout=0.05)
                        if first["update_id"] >= offset:
                            items.append(first)
                        while not state.updates.empty():
                            nxt = state.updates.get_nowait()
                            if nxt["update_id"] >= offset:
                                items.append(nxt)
                    except queue.Empty:
                        pass
                    self._send_json(200, {"ok": True, "result": items})
                    return
                if method == "sendMessage":
                    with state._lock:
                        state.sent_messages.append(payload)
                    self._send_json(200, {"ok": True, "result": {"message_id": 1}})
                    return
                if method == "answerCallbackQuery":
                    with state._lock:
                        state.answered_callbacks.append(payload)
                    self._send_json(200, {"ok": True, "result": True})
                    return
                self._send_json(404, {"ok": False, "description": f"unknown method {method}"})

        class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True

        self.httpd = ReusableTCPServer(("127.0.0.1", 0), Handler)
        port = self.httpd.server_address[1]
        self.base_url = f"http://127.0.0.1:{port}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()


def repo_hash_for(path: pathlib.Path) -> str:
    canonical = os.path.realpath(str(path))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]


def run_pty(
    args: list[str],
    env: dict[str, str],
    cwd: pathlib.Path,
    on_output=None,
    timeout: float = 15.0,
) -> tuple[int, str]:
    """Run a command attached to a real PTY so getpass/isatty work like a host terminal."""
    import termios
    import fcntl

    master_fd, slave_fd = pty.openpty()

    def _setup_ctty() -> None:
        os.setsid()
        fcntl.ioctl(slave_fd, termios.TIOCSCTTY, 0)

    proc = subprocess.Popen(
        args,
        stdin=slave_fd,
        stdout=slave_fd,
        stderr=slave_fd,
        cwd=str(cwd),
        env=env,
        preexec_fn=_setup_ctty,
        close_fds=True,
    )
    os.close(slave_fd)
    chunks: list[str] = []
    handled: set[str] = set()
    deadline = time.monotonic() + timeout
    try:
        while True:
            if time.monotonic() > deadline:
                proc.kill()
                raise TimeoutError(f"PTY command timed out: {args}\nOutput:\n{''.join(chunks)}")
            import select

            rlist, _, _ = select.select([master_fd], [], [], 0.05)
            if rlist:
                try:
                    data = os.read(master_fd, 4096)
                except OSError:
                    data = b""
                if data:
                    text = data.decode("utf-8", errors="replace")
                    chunks.append(text)
                    if on_output is not None:
                        on_output("".join(chunks), master_fd, proc, handled)
            if proc.poll() is not None:
                # Drain any remaining bytes
                while True:
                    rlist, _, _ = select.select([master_fd], [], [], 0.02)
                    if not rlist:
                        break
                    try:
                        data = os.read(master_fd, 4096)
                    except OSError:
                        break
                    if not data:
                        break
                    chunks.append(data.decode("utf-8", errors="replace"))
                break
        return proc.returncode, "".join(chunks)
    finally:
        try:
            os.close(master_fd)
        except OSError:
            pass


class TestTelegramActivation(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="sdd-tg-test-"))
        self.config_dir = self.tmp / "config"
        self.config_dir.mkdir(mode=0o700)
        self.project_a = self.tmp / "project-a"
        self.project_a.mkdir()
        self.project_b = self.tmp / "project-b"
        self.project_b.mkdir()
        self.tg_state = FakeTelegramState()
        self.server = FakeTelegramServer(self.tg_state)
        self.server.__enter__()

    def tearDown(self) -> None:
        # Ensure any daemon started in config_dir is stopped cleanly
        if DAEMON_SCRIPT.exists():
            subprocess.run(
                [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "off"],
                env=self._env(),
                capture_output=True,
                text=True,
                timeout=5,
            )
        self.server.__exit__(None, None, None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _env(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        env = os.environ.copy()
        env.pop("SDD_SKILL", None)
        env["SDD_TELEGRAM_CONFIG_DIR"] = str(self.config_dir)
        env["SDD_TELEGRAM_API_BASE"] = self.server.base_url
        env["TMPDIR"] = str(self.tmp / "tmp")
        (self.tmp / "tmp").mkdir(exist_ok=True)
        if extra:
            env.update(extra)
        return env

    def _wait_for(self, predicate, timeout: float = 5.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.05)
        self.fail("Timed out waiting for condition")

    def test_01_script_exists_and_migration_guard_blocks_before_side_effects(self) -> None:
        self.assertTrue(DAEMON_SCRIPT.exists(), f"Missing {DAEMON_SCRIPT}")

        # Case 1: .sdd-lite-migration.json present
        mig_proj = self.tmp / "mig-proj"
        mig_proj.mkdir()
        (mig_proj / ".sdd-lite-migration.json").write_text("{}", encoding="utf-8")
        res = subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(mig_proj), "status"],
            env=self._env(),
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("init", (res.stdout + res.stderr).lower())
        self.assertFalse((self.config_dir / "daemon.json").exists())

        # Case 2: .specs only (broken symlink also caught)
        legacy_proj = self.tmp / "legacy-proj"
        legacy_proj.mkdir()
        os.symlink("nonexistent", legacy_proj / ".specs")
        res = subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(legacy_proj), "status"],
            env=self._env(),
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("init", (res.stdout + res.stderr).lower())

        # Case 3: both .specs and .sdd-lite without marker
        both_proj = self.tmp / "both-proj"
        both_proj.mkdir()
        (both_proj / ".specs").mkdir()
        (both_proj / ".sdd-lite").mkdir()
        res = subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(both_proj), "status"],
            env=self._env(),
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("collision", (res.stdout + res.stderr).lower())

    def test_02_on_requires_interactive_tty_and_rejects_bad_env_permissions(self) -> None:
        # Non-TTY invocation of `on` must fail
        res = subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env(),
            input="",
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("terminal", (res.stdout + res.stderr).lower())

        # Insecure telegram.env permissions (0644) must be refused
        env_file = self.config_dir / "telegram.env"
        env_file.write_text(f"TELEGRAM_BOT_TOKEN={self.tg_state.valid_token}\n", encoding="utf-8")
        os.chmod(env_file, 0o644)
        rc, out = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env(),
            cwd=self.project_a,
        )
        self.assertNotEqual(rc, 0)
        self.assertIn("600", out)

    def test_03_first_pairing_filters_groups_foreign_and_confirms_both_channels(self) -> None:
        captured_otp = {}

        def on_output(full_out: str, master_fd: int, _proc, handled: set[str]) -> None:
            if "token" in full_out.lower() and "sent_token" not in handled:
                handled.add("sent_token")
                os.write(master_fd, (self.tg_state.valid_token + "\n").encode("utf-8"))
            m = re.search(r"code:\s*(\d{6})", full_out)
            if m and "sent_otp" not in handled:
                handled.add("sent_otp")
                otp = m.group(1)
                captured_otp["otp"] = otp
                # 1. Group chat attempt (must be ignored)
                self.tg_state.push_message(chat_id=-1001, text=f"/start {otp}", chat_type="group")
                # 2. Group callback attempt (must be ignored)
                self.tg_state.push_callback(chat_id=-1001, data="cmd:status", chat_type="group")
                # 3. Private /start without code -> replies asking for code, does not pair
                self.tg_state.push_message(chat_id=4242, text="/start", chat_type="private")
                # 4. Wrong OTP from another private chat -> does not pair
                self.tg_state.push_message(chat_id=9999, text="/start 000000", chat_type="private")
                # 5. Correct OTP from owner private chat
                self.tg_state.push_message(chat_id=4242, text=otp, chat_type="private")

        rc, out = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env(),
            cwd=self.project_a,
            on_output=on_output,
        )
        self.assertEqual(rc, 0, f"Expected 0 exit, got {rc}:\n{out}")
        self.assertIn("sdd_test_bot", out)
        self.assertIn("verified", out.lower())
        self.assertNotIn(self.tg_state.valid_token, out)

        # Verify telegram.env permissions and contents
        env_file = self.config_dir / "telegram.env"
        self.assertTrue(env_file.exists())
        self.assertEqual(stat.S_IMODE(env_file.stat().st_mode), 0o600)
        env_text = env_file.read_text(encoding="utf-8")
        self.assertIn("TELEGRAM_CHAT_ID=4242", env_text)

        # Verify group/foreign chats received nothing and owner received prompt + summary
        sent_chat_ids = {m["chat_id"] for m in self.tg_state.sent_messages}
        self.assertNotIn(-1001, sent_chat_ids)
        self.assertIn(4242, sent_chat_ids)

        # Verify token and OTP never appear in daemon.log
        log_text = (self.config_dir / "daemon.log").read_text(encoding="utf-8")
        self.assertNotIn(self.tg_state.valid_token, log_text)
        self.assertNotIn(captured_otp["otp"], log_text)

        # Verify foreign private chat is silently ignored after pairing
        before_count = len(self.tg_state.sent_messages)
        self.tg_state.push_message(chat_id=9999, text="/help", chat_type="private")
        time.sleep(0.25)
        self.assertEqual(len(self.tg_state.sent_messages), before_count)

    def test_04_paired_reactivation_uses_single_poller_fresh_otp_and_locks_during_wait(self) -> None:
        # Pre-seed paired telegram.env
        env_file = self.config_dir / "telegram.env"
        env_file.write_text(
            f"TELEGRAM_BOT_TOKEN={self.tg_state.valid_token}\n"
            "TELEGRAM_BOT_USERNAME=sdd_test_bot\n"
            "TELEGRAM_CHAT_ID=4242\n",
            encoding="utf-8",
        )
        os.chmod(env_file, 0o600)

        # First activation
        def activate_once(full_out: str, master_fd: int, _proc, handled: set[str]) -> None:
            m = re.search(r"code:\s*(\d{6})", full_out)
            if m and "otp" not in handled:
                handled.add("otp")
                self.tg_state.push_message(chat_id=4242, text=m.group(1), chat_type="private")

        rc1, out1 = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env(),
            cwd=self.project_a,
            on_output=activate_once,
        )
        self.assertEqual(rc1, 0, out1)
        daemon_info_1 = json.loads((self.config_dir / "daemon.json").read_text(encoding="utf-8"))
        pid1 = daemon_info_1["pid"]
        gen1 = daemon_info_1["generation"]

        # Host run directory must advertise available=True
        host_run_a = self.tmp / "tmp" / f"sdd-lite-host-{repo_hash_for(self.project_a)}"
        host_state = json.loads((host_run_a / "daemon-state.json").read_text(encoding="utf-8"))
        self.assertTrue(host_state["available"])
        self.assertEqual(host_state["state"], "verified")

        # Reactivate same project: must keep same PID (single poller), lock during wait, and send prompt to paired chat
        prev_msg_count = len(self.tg_state.sent_messages)
        saw_locked_during_wait = {}

        def reactivate(full_out: str, master_fd: int, _proc, handled: set[str]) -> None:
            m = re.search(r"code:\s*(\d{6})", full_out)
            if m and "otp" not in handled:
                handled.add("otp")
                # While waiting for OTP, daemon must advertise locked/unavailable
                cur_host_state = json.loads((host_run_a / "daemon-state.json").read_text(encoding="utf-8"))
                saw_locked_during_wait["available"] = cur_host_state["available"]
                saw_locked_during_wait["state"] = cur_host_state["state"]
                self.tg_state.push_message(chat_id=4242, text=m.group(1), chat_type="private")

        rc2, out2 = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env(),
            cwd=self.project_a,
            on_output=reactivate,
        )
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(saw_locked_during_wait.get("available"), False)
        self.assertEqual(saw_locked_during_wait.get("state"), "locked")

        daemon_info_2 = json.loads((self.config_dir / "daemon.json").read_text(encoding="utf-8"))
        self.assertEqual(daemon_info_2["pid"], pid1, "Reactivation must reuse the single poller")
        self.assertNotEqual(daemon_info_2["generation"], gen1)
        self.assertGreater(len(self.tg_state.sent_messages), prev_msg_count)

    def test_05_otp_attempts_exhausted_and_expiry_fail_cleanly(self) -> None:
        env_file = self.config_dir / "telegram.env"
        env_file.write_text(
            f"TELEGRAM_BOT_TOKEN={self.tg_state.valid_token}\n"
            "TELEGRAM_BOT_USERNAME=sdd_test_bot\n"
            "TELEGRAM_CHAT_ID=4242\n",
            encoding="utf-8",
        )
        os.chmod(env_file, 0o600)

        # 3 wrong attempts -> fail
        def send_wrong_three(full_out: str, master_fd: int, _proc, handled: set[str]) -> None:
            m = re.search(r"code:\s*(\d{6})", full_out)
            if m and "wrong" not in handled:
                handled.add("wrong")
                otp = m.group(1)
                wrong = "000000" if otp != "000000" else "111111"
                for _ in range(3):
                    self.tg_state.push_message(chat_id=4242, text=wrong, chat_type="private")

        rc, out = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env(),
            cwd=self.project_a,
            on_output=send_wrong_three,
        )
        self.assertNotEqual(rc, 0)
        self.assertIn("attempt", out.lower())

        # Stop daemon so the next `on` starts a fresh daemon with short OTP TTL
        subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "off"],
            env=self._env(),
            capture_output=True,
            text=True,
            check=True,
        )

        # Short TTL expiry -> fail
        rc_exp, out_exp = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env({"SDD_TELEGRAM_OTP_TTL": "0.2"}),
            cwd=self.project_a,
            timeout=5.0,
        )
        self.assertNotEqual(rc_exp, 0)
        self.assertIn("expir", out_exp.lower())

    def test_06_project_switch_off_status_and_untrusted_pid(self) -> None:
        env_file = self.config_dir / "telegram.env"
        env_file.write_text(
            f"TELEGRAM_BOT_TOKEN={self.tg_state.valid_token}\n"
            "TELEGRAM_BOT_USERNAME=sdd_test_bot\n"
            "TELEGRAM_CHAT_ID=4242\n",
            encoding="utf-8",
        )
        os.chmod(env_file, 0o600)

        def activate(full_out: str, master_fd: int, _proc, handled: set[str]) -> None:
            m = re.search(r"code:\s*(\d{6})", full_out)
            if m and "otp" not in handled:
                handled.add("otp")
                self.tg_state.push_message(chat_id=4242, text=m.group(1), chat_type="private")

        rc_a, _ = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "on"],
            env=self._env(),
            cwd=self.project_a,
            on_output=activate,
        )
        self.assertEqual(rc_a, 0)
        pid_a = json.loads((self.config_dir / "daemon.json").read_text(encoding="utf-8"))["pid"]

        # Switch to project B: stops old daemon, starts new one for project B
        rc_b, _ = run_pty(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_b), "on"],
            env=self._env(),
            cwd=self.project_b,
            on_output=activate,
        )
        self.assertEqual(rc_b, 0)
        info_b = json.loads((self.config_dir / "daemon.json").read_text(encoding="utf-8"))
        self.assertEqual(info_b["project"], os.path.realpath(str(self.project_b)))
        self.assertNotEqual(info_b["pid"], pid_a)

        host_run_a = self.tmp / "tmp" / f"sdd-lite-host-{repo_hash_for(self.project_a)}"
        self.assertFalse((host_run_a / "daemon-state.json").exists())

        # status reports PID, project, state, and sanitized logs
        st_res = subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_b), "status"],
            env=self._env(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(st_res.returncode, 0)
        self.assertIn("verified", st_res.stdout.lower())
        self.assertIn(str(info_b["pid"]), st_res.stdout)
        self.assertIn(os.path.realpath(str(self.project_b)), st_res.stdout)
        self.assertNotIn(self.tg_state.valid_token, st_res.stdout)

        # off is idempotent
        off1 = subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_b), "off"],
            env=self._env(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(off1.returncode, 0)
        off2 = subprocess.run(
            [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_b), "off"],
            env=self._env(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(off2.returncode, 0)

        # Untrusted PID (e.g., sleep process) in daemon.json must NOT be treated as live daemon
        sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(5)"])
        try:
            (self.config_dir / "daemon.json").write_text(
                json.dumps({"pid": sleeper.pid, "project": os.path.realpath(str(self.project_a)), "state": "verified"}),
                encoding="utf-8",
            )
            st_fake = subprocess.run(
                [sys.executable, str(DAEMON_SCRIPT), "--project", str(self.project_a), "status"],
                env=self._env(),
                capture_output=True,
                text=True,
            )
            self.assertEqual(st_fake.returncode, 0)
            self.assertIn("stopped", st_fake.stdout.lower())
        finally:
            sleeper.terminate()
            sleeper.wait(timeout=2)

    def test_07_authenticated_router_interface(self) -> None:
        sys.path.insert(0, str(SCRIPTS_DIR))
        try:
            import telegram_daemon  # noqa: PLC0415
        finally:
            sys.path.pop(0)

        router = telegram_daemon.AuthenticatedRouter()
        calls = []
        router.register_command("ping", lambda ctx: calls.append(("cmd", ctx["chat_id"], ctx["args"])))
        router.register_callback("act:", lambda ctx: calls.append(("cb", ctx["chat_id"], ctx["data"])))

        # Unverified / locked state rejects dispatch
        self.assertFalse(
            router.dispatch_message(
                {"chat": {"id": 4242, "type": "private"}, "text": "/ping hi"},
                paired_chat_id=4242,
                state="locked",
            )
        )
        # Foreign / group chat rejects dispatch
        self.assertFalse(
            router.dispatch_message(
                {"chat": {"id": 9999, "type": "private"}, "text": "/ping hi"},
                paired_chat_id=4242,
                state="verified",
            )
        )
        self.assertFalse(
            router.dispatch_callback(
                {"id": "1", "message": {"chat": {"id": -100, "type": "group"}}, "data": "act:1"},
                paired_chat_id=4242,
                state="verified",
            )
        )
        self.assertEqual(calls, [])

        # Authenticated private chat when verified succeeds
        self.assertTrue(
            router.dispatch_message(
                {"chat": {"id": 4242, "type": "private"}, "text": "/ping hi"},
                paired_chat_id=4242,
                state="verified",
            )
        )
        self.assertTrue(
            router.dispatch_callback(
                {"id": "2", "message": {"chat": {"id": 4242, "type": "private"}}, "data": "act:go"},
                paired_chat_id=4242,
                state="verified",
            )
        )
        self.assertEqual(calls, [("cmd", 4242, "hi"), ("cb", 4242, "act:go")])

    def test_08_quality_gate_check_py(self) -> None:
        res = subprocess.run(
            [sys.executable, str(ROOT / ".autopilot" / "check.py")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
