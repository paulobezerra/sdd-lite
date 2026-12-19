#!/usr/bin/env python3
"""End-to-end integration tests for T024-05 (daemon + runtime + status + delegate + queue)."""
from __future__ import annotations

import http.server
import json
import os
from pathlib import Path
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
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "sdd-lite" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import telegram_daemon as td  # noqa: E402
import telegram_delegate as tdel  # noqa: E402
import telegram_queue as tq  # noqa: E402
import telegram_runtime as rt  # noqa: E402
from telegram_sandbox.sandbox import SandboxBackend, SandboxResult  # noqa: E402


def _git(cwd: Path, *args: str) -> str:
    res = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True)
    return res.stdout.strip()


class FakeTelegramState:
    def __init__(self, bot_username: str = "sdd_int_bot") -> None:
        self.bot_username = bot_username
        self.valid_token = "999999:INT_TOKEN"
        self.updates: queue.Queue[dict] = queue.Queue()
        self.sent_messages: list[dict] = []
        self.answered_callbacks: list[dict] = []
        self._lock = threading.Lock()
        self._next_uid = 1

    def push_message(self, chat_id: int, text: str, chat_type: str = "private") -> int:
        with self._lock:
            uid = self._next_uid
            self._next_uid += 1
        self.updates.put(
            {
                "update_id": uid,
                "message": {
                    "message_id": uid,
                    "from": {"id": chat_id, "is_bot": False},
                    "chat": {"id": chat_id, "type": chat_type},
                    "text": text,
                },
            }
        )
        return uid

    def push_callback(self, chat_id: int, data: str, callback_id: str | None = None) -> int:
        with self._lock:
            uid = self._next_uid
            self._next_uid += 1
        self.updates.put(
            {
                "update_id": uid,
                "callback_query": {
                    "id": callback_id or f"cb-{uid}",
                    "from": {"id": chat_id, "is_bot": False},
                    "message": {"message_id": uid, "chat": {"id": chat_id, "type": "private"}},
                    "data": data,
                },
            }
        )
        return uid


class FakeTelegramServer:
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
                path = self.path.split("?", 1)[0]
                m = re.match(r"^/bot([^/]+)/([^/]+)$", path)
                if not m or m.group(1) != state.valid_token:
                    self._send(401, {"ok": False, "description": "Unauthorized"})
                    return
                method = m.group(2)
                if method == "getMe":
                    self._send(200, {"ok": True, "result": {"id": 999, "is_bot": True, "username": state.bot_username}})
                elif method == "getUpdates":
                    offset = int(payload.get("offset", 0))
                    timeout = min(float(payload.get("timeout", 1)), 0.15)
                    items = []
                    try:
                        first = state.updates.get(timeout=timeout)
                        if first["update_id"] >= offset:
                            items.append(first)
                        while not state.updates.empty():
                            nxt = state.updates.get_nowait()
                            if nxt["update_id"] >= offset:
                                items.append(nxt)
                    except queue.Empty:
                        pass
                    self._send(200, {"ok": True, "result": items})
                elif method == "sendMessage":
                    with state._lock:
                        state.sent_messages.append(payload)
                    self._send(200, {"ok": True, "result": {"message_id": len(state.sent_messages)}})
                elif method == "answerCallbackQuery":
                    with state._lock:
                        state.answered_callbacks.append(payload)
                    self._send(200, {"ok": True, "result": True})
                else:
                    self._send(404, {"ok": False, "description": "unknown"})

            def _send(self, code: int, body: dict) -> None:
                data = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        class ThreadedTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True

        self.httpd = ThreadedTCPServer(("127.0.0.1", 0), Handler)
        port = self.httpd.server_address[1]
        self.base_url = f"http://127.0.0.1:{port}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *args) -> None:
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()


class _FakeSuccessBackend(SandboxBackend):
    name = "fake-sandbox"

    def preflight_check(self, cli_config: dict) -> tuple[bool, str | None]:
        return True, None

    def run(self, *, argv, workspace, cli_config, env, broker_url, broker_uds, timeout):
        spec_dir = workspace / ".sdd-lite" / "specs" / "001-demo"
        spec_dir.mkdir(parents=True, exist_ok=True)
        (spec_dir / "spec.md").write_text("# SPEC — Demo\n**Status:** proposed\n", encoding="utf-8")
        return SandboxResult(returncode=0, stdout="Drafted 001-demo spec.", stderr="")


class TelegramIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.origin = self.root / "origin.git"
        self.config_dir = self.root / "config"
        self.host_run = self.root / "host_run"
        self.scripts = self.root / "scripts"
        shutil.copytree(SCRIPTS_DIR, self.scripts)

        subprocess.run(["git", "init", "--bare", str(self.origin)], check=True, capture_output=True)
        self.repo.mkdir()
        _git(self.repo, "init", "-b", "main")
        _git(self.repo, "config", "user.name", "Test")
        _git(self.repo, "config", "user.email", "test@example.com")
        _git(self.repo, "remote", "add", "origin", str(self.origin))

        (self.repo / ".sdd-lite").mkdir()
        (self.repo / ".sdd-lite" / "project-context.md").write_text(
            "# PROJECT CONTEXT\n- **Project backlog:** enabled\n- **Backlog path:** `.sdd-lite/backlog.md`\n",
            encoding="utf-8",
        )
        (self.repo / ".sdd-lite" / "backlog.md").write_text(
            "# BACKLOG\n\n## Items\n\n### 001-initial · `ready`\n\n- **Need:** Initial.\n- **Open:** None.\n",
            encoding="utf-8",
        )
        (self.repo / ".autopilot").mkdir()
        (self.repo / ".autopilot" / "delivery.sh").write_text(
            'DELIVERY_PACE="end-of-run"\nINTEGRATION_BRANCH="main"\ndeliver_run() { return 0; }\nverify_run() { return 0; }\n',
            encoding="utf-8",
        )
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-m", "init")
        _git(self.repo, "push", "-u", "origin", "main")
        self.state_dir = Path(f"/tmp/sdd-lite-checkout-{rt.checkout_hash(self.repo)}")
        shutil.rmtree(self.state_dir, ignore_errors=True)

        self.config_dir.mkdir(mode=0o700)
        env_file = self.config_dir / "telegram.env"
        env_file.write_text(
            "TELEGRAM_BOT_TOKEN=999999:INT_TOKEN\nTELEGRAM_BOT_USERNAME=sdd_int_bot\nTELEGRAM_CHAT_ID=4242\n",
            encoding="utf-8",
        )
        os.chmod(env_file, 0o600)

        self.tg_state = FakeTelegramState()
        self.tg_server = FakeTelegramServer(self.tg_state)
        self.tg_server.__enter__()

        self._old_env = os.environ.copy()
        os.environ["SDD_TELEGRAM_API_BASE"] = self.tg_server.base_url
        os.environ["SDD_TELEGRAM_CONFIG_DIR"] = str(self.config_dir)
        os.environ["SDD_HOST_RUN"] = str(self.host_run)
        os.environ["SDD_STATE_DIR"] = str(self.state_dir)
        os.environ["SDD_TELEGRAM_POLL_INTERVAL"] = "0.05"
        os.environ["SDD_TELEGRAM_POLL_TIMEOUT"] = "1"
        os.environ["SDD_TELEGRAM_OTP_TTL"] = "10"

    def tearDown(self) -> None:
        os.environ.clear()
        os.environ.update(self._old_env)
        self.tg_server.__exit__(None, None, None)
        shutil.rmtree(self.state_dir, ignore_errors=True)
        self.tmp.cleanup()

    def _wait_for_msg(self, substr: str, timeout: float = 5.0) -> dict:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self.tg_state._lock:
                for msg in self.tg_state.sent_messages:
                    if substr in msg.get("text", ""):
                        return msg
            time.sleep(0.05)
        with self.tg_state._lock:
            seen = [m.get("text", "") for m in self.tg_state.sent_messages]
        self.fail(f"Timed out waiting for message containing {substr!r}; got: {seen}")

    def _start_verified_daemon(self) -> subprocess.Popen:
        proc = subprocess.Popen(
            [sys.executable, str(self.scripts / "telegram_daemon.py"), "--project", str(self.repo), "_serve"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        sock = self.config_dir / "daemon.sock"
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            if sock.exists():
                try:
                    if td.ipc_call(sock, {"op": "ping"}, timeout=1.0).get("ok"):
                        break
                except Exception:
                    pass
            time.sleep(0.05)
        act = td.ipc_call(sock, {"op": "begin_activation"}, timeout=5.0)
        self.assertTrue(act["ok"])
        self.tg_state.push_message(4242, act["otp"])
        res = td.ipc_call(sock, {"op": "wait_activation", "seq": act["seq"]}, timeout=5.0)
        self.assertEqual(res.get("status"), "verified")
        self._wait_for_msg("Verified and bound to project")
        return proc

    def _stop_daemon(self, proc: subprocess.Popen) -> None:
        sock = self.config_dir / "daemon.sock"
        if sock.exists():
            try:
                td.ipc_call(sock, {"op": "shutdown"}, timeout=2.0)
            except Exception:
                pass
        try:
            proc.wait(timeout=4.0)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=2.0)

    def _write_fake_deliver(self, fail_once: list[str] | None = None) -> Path:
        state_file = self.root / "deliver_state.json"
        state_file.write_text(
            json.dumps({"privately_ready": [], "delivered": [], "fail_once": fail_once or [], "invoked": []}),
            encoding="utf-8",
        )
        fake = self.scripts / "deliver.py"
        fake.write_text(
            f"""#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path
BASE = "main"
STATE = Path({str(state_file)!r})
def load(): return json.loads(STATE.read_text())
def save(d): STATE.write_text(json.dumps(d))
if __name__ == "__main__":
    args = sys.argv[1:]
    cmd = args[0] if args else ""
    if cmd in ("--draft-park", "--draft-restore", "--bridge-config", "--bootstrap-import", "--record-host-proof", "--finalize-host-draft"):
        sys.exit(0)
    if cmd == "--projection-data":
        print(json.dumps([dict(item="001-a", pr="pr", review="review")])); sys.exit(0)
    if cmd == "--delivery-summary":
        print("summary"); sys.exit(0)
    if cmd == "--ready-info":
        item = args[1].partition(":")[0]
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        print(f"spec/{{item}} {{sha}}"); sys.exit(0)
    if cmd == "--is-delivered":
        item = args[1].partition(":")[0]
        sys.exit(0 if item in load()["delivered"] else 1)
    if cmd == "--is-privately-ready":
        item = args[1].partition(":")[0]
        sys.exit(0 if item in load()["privately_ready"] else 1)
    if cmd == "--delivered-list":
        d = load()
        for it in args[1:]:
            it = it.partition(":")[0]
            if it in d["privately_ready"]:
                print(f"{{it}} main")
        sys.exit(0)
    if cmd == "--mark-delivered":
        item = args[1].partition(":")[0]
        d = load()
        if item not in d["delivered"]: d["delivered"].append(item)
        save(d); sys.exit(0)
    if cmd == "--mark-batch-delivered":
        d = load()
        for it in args[1:]:
            it = it.partition(":")[0]
            if it not in d["delivered"]: d["delivered"].append(it)
        save(d); sys.exit(0)
    if "--check" in args:
        sys.exit(0)
    if "--host-batch" in args or "--defer-integrate" in args:
        item = [a for a in args if not a.startswith("--")][0].partition(":")[0]
        d = load()
        d["invoked"].append(item)
        if item in d["fail_once"]:
            d["fail_once"].remove(item)
            save(d); sys.exit(1)
        if "--host-batch" in args and item not in d["privately_ready"]:
            d["privately_ready"].append(item)
        save(d); sys.exit(0)
    sys.exit(0)
""",
            encoding="utf-8",
        )
        return state_file

    def test_end_to_end_batch_events_retry_replay_and_restart_dedup(self) -> None:
        state_file = self._write_fake_deliver(fail_once=["001-a"])
        proc = self._start_verified_daemon()
        try:
            env = os.environ.copy()
            env["SDD_DELIVER_CMD"] = f"python3 {self.scripts / 'deliver.py'}"
            runner_res: list[subprocess.CompletedProcess] = []

            def run_host():
                runner_res.append(
                    subprocess.run(
                        ["sh", str(self.scripts / "host-deliver.sh"), "001-a"],
                        cwd=self.repo,
                        env=env,
                        capture_output=True,
                        text=True,
                    )
                )

            t = threading.Thread(target=run_host)
            t.start()

            # Wait for BLOCKED event and decision inline keyboard
            try:
                self._wait_for_msg("BLOCKED: 001-a [end-of-run]")
            except AssertionError as exc:
                if runner_res:
                    raise AssertionError(f"{exc}\nrunner rc={runner_res[0].returncode}\nstdout={runner_res[0].stdout}\nstderr={runner_res[0].stderr}") from exc
                raise
            req_msg = self._wait_for_msg("Decision required (blocked_item) for 001-a")
            buttons = req_msg["reply_markup"]["inline_keyboard"][0]
            retomar_cb = next(b["callback_data"] for b in buttons if b["text"] == "Retomar")

            # Click Retomar, then replay the exact same callback_data -> second must be rejected
            self.tg_state.push_callback(4242, retomar_cb, callback_id="cb-retry")
            self._wait_for_msg("Decision accepted: Retomar")
            self.tg_state.push_callback(4242, retomar_cb, callback_id="cb-replay")
            self._wait_for_msg("Rejected: stale, expired, or superseded callback.")

            # Batch completes and delivers
            try:
                self._wait_for_msg("DELIVERED_AND_VERIFIED: 001-a")
            except AssertionError as exc:
                t.join(timeout=2.0)
                if runner_res:
                    raise AssertionError(f"{exc}\nrunner rc={runner_res[0].returncode}\nstdout={runner_res[0].stdout}\nstderr={runner_res[0].stderr}") from exc
                raise
            self._wait_for_msg("HOST_FINISHED [end-of-run]")
            t.join(timeout=10.0)
            self.assertEqual(runner_res[0].returncode, 0, runner_res[0].stderr)
            self.assertEqual(json.loads(state_file.read_text())["delivered"], ["001-a"])
        finally:
            self._stop_daemon(proc)

        # Restart daemon -> must NOT replay already-delivered events
        with self.tg_state._lock:
            self.tg_state.sent_messages.clear()
        proc2 = self._start_verified_daemon()
        try:
            time.sleep(0.25)
            with self.tg_state._lock:
                texts = [m["text"] for m in self.tg_state.sent_messages]
            self.assertFalse(any("HOST_FINISHED" in tx for tx in texts), texts)
            self.assertFalse(any("DELIVERED_AND_VERIFIED" in tx for tx in texts), texts)
        finally:
            self._stop_daemon(proc2)

    def test_status_and_idle_controls_and_excluded_commands(self) -> None:
        proc = self._start_verified_daemon()
        try:
            self.tg_state.push_message(4242, "/status")
            self._wait_for_msg("Status checked:")

            self.tg_state.push_message(4242, "/sdd autopilot status")
            self._wait_for_msg("Autopilot status: idle")

            self.tg_state.push_message(4242, "/sdd autopilot pause")
            self._wait_for_msg("No active Autopilot run; `pause` not queued.")

            self.tg_state.push_message(4242, "/sdd code T001-01")
            self._wait_for_msg("Rejected: `code` is excluded from Telegram control.")
        finally:
            self._stop_daemon(proc)

    def test_backlog_queue_dirty_retry_and_automatic_poll_flush(self) -> None:
        proc = self._start_verified_daemon()
        try:
            # Reject empty idea
            self.tg_state.push_message(4242, "/backlog   ")
            self._wait_for_msg("Usage: /backlog <idea>")

            # Make worktree dirty so idea stays queued
            dirty_file = self.repo / "untracked.txt"
            dirty_file.write_text("wip\n", encoding="utf-8")

            self.tg_state.push_message(4242, "/backlog Add dark mode toggle")
            self._wait_for_msg("Worktree has uncommitted changes; will flush automatically when clean.")
            self.assertEqual(len(tq.list_queued_ideas(self.repo, config_dir=self.config_dir)), 1)

            # Clean worktree -> daemon polling tick flushes automatically without new Telegram message!
            dirty_file.unlink()
            self._wait_for_msg("Flushed 1 queued idea(s) to .sdd-lite/backlog.md.")
            self.assertEqual(tq.list_queued_ideas(self.repo, config_dir=self.config_dir), [])
            backlog_text = (self.repo / ".sdd-lite" / "backlog.md").read_text(encoding="utf-8")
            self.assertIn("### 002-add-dark-mode-toggle · `pending`", backlog_text)
            self.assertIn("<!-- sdd-queue-id:", backlog_text)
        finally:
            self._stop_daemon(proc)

    def test_crash_recovery_and_concurrent_arrival_preserve_no_duplicates(self) -> None:
        r1 = tq.enqueue_idea(self.repo, "First crash-safe idea", config_dir=self.config_dir)
        self.assertTrue(r1["ok"])
        concurrent_id = []

        def simulate_crash_and_concurrent_arrival():
            r2 = tq.enqueue_idea(self.repo, "Concurrent second idea", config_dir=self.config_dir)
            concurrent_id.append(r2["id"])
            raise RuntimeError("simulated crash after backlog write")

        with self.assertRaises(RuntimeError):
            tq.flush_queue_if_eligible(
                self.repo,
                config_dir=self.config_dir,
                host_run=self.host_run,
                state_dir=self.state_dir,
                on_after_backlog_write=simulate_crash_and_concurrent_arrival,
            )

        # Even if worktree is now dirty (from the crashed backlog write!), recovery must recognize r1 in backlog
        # and remove ONLY r1 from queue without duplicating it, while keeping r2 queued.
        rec = tq.flush_queue_if_eligible(
            self.repo,
            config_dir=self.config_dir,
            host_run=self.host_run,
            state_dir=self.state_dir,
        )
        self.assertEqual(rec["status"], "dirty")
        self.assertEqual(rec["recovered"], 1)
        remaining = tq.list_queued_ideas(self.repo, config_dir=self.config_dir)
        self.assertEqual([it["id"] for it in remaining], concurrent_id)

        backlog_text = (self.repo / ".sdd-lite" / "backlog.md").read_text(encoding="utf-8")
        self.assertEqual(backlog_text.count(r1["id"]), 1)

    def test_runner_safe_point_flush_pauses_cleanly_on_dirty_backlog(self) -> None:
        self._write_fake_deliver()
        proc = self._start_verified_daemon()
        try:
            # Enqueue an idea while simulating a between-item safe point hook in host-deliver.sh
            hook_script = self.root / "hook.py"
            hook_script.write_text(
                f"""import sys
sys.path.insert(0, {str(self.scripts)!r})
import telegram_queue as tq
tq.enqueue_idea({str(self.repo)!r}, "Safe point idea", config_dir={str(self.config_dir)!r})
tq.flush_queue_if_eligible({str(self.repo)!r}, config_dir={str(self.config_dir)!r}, host_run={str(self.host_run)!r}, state_dir={str(self.state_dir)!r})
""",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env["SDD_DELIVER_CMD"] = f"python3 {self.scripts / 'deliver.py'}"
            env["SDD_HOST_SAFE_POINT_HOOK"] = f"python3 {hook_script}"

            runner_res: list[subprocess.CompletedProcess] = []

            def run_host():
                runner_res.append(
                    subprocess.run(
                        ["sh", str(self.scripts / "host-deliver.sh"), "001-a"],
                        cwd=self.repo,
                        env=env,
                        capture_output=True,
                        text=True,
                    )
                )

            t = threading.Thread(target=run_host)
            t.start()

            req_msg = self._wait_for_msg("uncommitted backlog flush in .sdd-lite/backlog.md must be committed or stashed before continuing")
            buttons = req_msg["reply_markup"]["inline_keyboard"][0]
            stop_cb = next(b["callback_data"] for b in buttons if b["text"] == "Parar execução")
            self.tg_state.push_callback(4242, stop_cb, callback_id="cb-stop-dirty")

            t.join(timeout=10.0)
            self.assertNotEqual(runner_res[0].returncode, 0)
            # Backlog edit must be preserved, not overwritten or staged
            status_out = _git(self.repo, "status", "--porcelain", "--", ".sdd-lite/backlog.md")
            self.assertIn(".sdd-lite/backlog.md", status_out)
            self.assertIn("Safe point idea", (self.repo / ".sdd-lite" / "backlog.md").read_text(encoding="utf-8"))
        finally:
            self._stop_daemon(proc)

    def test_delegated_sdd_apply_and_commit_via_telegram_callbacks(self) -> None:
        cli_cfg = self.config_dir / "telegram_cli.json"
        cli_cfg.write_text(
            json.dumps(
                {
                    "command": ["fake-cli", "{command}", "{args}"],
                    "auth_paths": [],
                    "allowed_endpoints": ["https://api.example.com:443"],
                    "sandbox_backend": "auto",
                }
            ),
            encoding="utf-8",
        )
        os.chmod(cli_cfg, 0o600)

        service = td.DaemonService(str(self.repo), self.config_dir)
        service.paired_chat_id = 4242
        service.state = "verified"
        service.write_state_files()

        with mock.patch.object(tdel, "select_backend", return_value=(_FakeSuccessBackend(), None)):
            service._process_update(
                {
                    "update_id": 1,
                    "message": {
                        "message_id": 1,
                        "chat": {"id": 4242, "type": "private"},
                        "text": "/sdd spec 001-demo",
                    },
                }
            )
            apply_msg = self._wait_for_msg("Candidate ")
            apply_cb = next(
                b["callback_data"]
                for b in apply_msg["reply_markup"]["inline_keyboard"][0]
                if b["text"] == "Apply"
            )
            service._process_update(
                {
                    "update_id": 2,
                    "callback_query": {
                        "id": "cb-apply",
                        "message": {"message_id": 2, "chat": {"id": 4242, "type": "private"}},
                        "data": apply_cb,
                    },
                }
            )
            commit_msg = self._wait_for_msg("Applied reviewed changes (uncommitted)")
            commit_cb = next(
                b["callback_data"]
                for b in commit_msg["reply_markup"]["inline_keyboard"][0]
                if b["text"] == "Commit"
            )
            service._process_update(
                {
                    "update_id": 3,
                    "callback_query": {
                        "id": "cb-commit",
                        "message": {"message_id": 3, "chat": {"id": 4242, "type": "private"}},
                        "data": commit_cb,
                    },
                }
            )
            self._wait_for_msg("Committed reviewed changes locally as")
            self.assertTrue((self.repo / ".sdd-lite" / "specs" / "001-demo" / "spec.md").is_file())


if __name__ == "__main__":
    unittest.main()
