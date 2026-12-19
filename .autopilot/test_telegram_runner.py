"""Deterministic tests for T024-02: telegram_runtime, deliver.py snapshot/guards, and host-deliver.sh paces."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "sdd-lite" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import telegram_runtime as rt  # noqa: E402


def _git(cwd: Path, *args: str) -> str:
    res = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True)
    return res.stdout.strip()


class TelegramRuntimeUnitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.checkout = self.root / "repo"
        self.checkout.mkdir()
        self.host_run = self.root / "host_run"
        self.state_dir = self.root / "state"

    def tearDown(self):
        self.tmp.cleanup()

    def test_daemon_verification_and_events_partial_rotation(self):
        verified, gen = rt.is_daemon_verified(self.checkout, self.host_run)
        self.assertFalse(verified)
        self.assertIsNone(gen)

        rt.publish_daemon_state(
            self.checkout, self.host_run, pid=os.getpid(), generation="gen-1", verified=True, state="verified"
        )
        verified, gen = rt.is_daemon_verified(self.checkout, self.host_run)
        self.assertTrue(verified)
        self.assertEqual(gen, "gen-1")

        # Locked daemon is unavailable
        rt.publish_daemon_state(
            self.checkout, self.host_run, pid=os.getpid(), generation="gen-1", verified=False, state="locked"
        )
        verified, _ = rt.is_daemon_verified(self.checkout, self.host_run)
        self.assertFalse(verified)

        # Event log partial line + rotation
        pdir = rt.protocol_dir_for(self.checkout, self.host_run)
        pdir.mkdir(parents=True, exist_ok=True)
        ev_file = pdir / "events.jsonl"
        eid1 = rt.emit_event("run1", "BLOCKED", "per-feature", item="001-a", checkout=self.checkout, host_run=self.host_run)
        # Append partial line without newline
        with ev_file.open("ab") as f:
            f.write(b'{"version":1,"event_id":"partial"')
        events, cursor = rt.read_events(None, checkout=self.checkout, host_run=self.host_run)
        self.assertEqual([e["event_id"] for e in events], [eid1])

        # Complete the line
        with ev_file.open("ab") as f:
            f.write(b',"run_id":"run1","event_type":"HOST_FINISHED"}\n')
        events2, cursor2 = rt.read_events(cursor, checkout=self.checkout, host_run=self.host_run)
        self.assertEqual([e["event_id"] for e in events2], ["partial"])

        # Rotation (replace file -> new inode)
        ev_file.unlink()
        eid2 = rt.emit_event("run2", "HOST_FINISHED", "end-of-run", checkout=self.checkout, host_run=self.host_run)
        events3, _ = rt.read_events(cursor2, checkout=self.checkout, host_run=self.host_run)
        self.assertEqual([e["event_id"] for e in events3], [eid2])

    def test_decisions_replay_stale_and_controls(self):
        rt.publish_daemon_state(
            self.checkout, self.host_run, pid=os.getpid(), generation="gen-a", verified=True, state="verified"
        )
        rt.run_start("run-1", "per-feature", self.checkout, self.host_run, self.state_dir)

        # Idle control rejected on finished run
        ok, _ = rt.set_control("wrong-run", "pause", "gen-a", "n1", checkout=self.checkout, host_run=self.host_run)
        self.assertFalse(ok)

        # Wait for decision in background thread
        results = []

        def waiter():
            results.append(
                rt.wait_for_decision(
                    "run-1",
                    "blocked_item",
                    "per-feature",
                    ["Retomar", "Pular item", "Parar execução"],
                    item="001-a",
                    checkout=self.checkout,
                    host_run=self.host_run,
                    poll_interval=0.05,
                    timeout=5.0,
                )
            )

        t = threading.Thread(target=waiter)
        t.start()
        pdir = rt.protocol_dir_for(self.checkout, self.host_run)
        req = None
        for _ in range(50):
            reqs = list((pdir / "requests").glob("*.json"))
            if reqs:
                req = json.loads(reqs[0].read_text())
                break
            time.sleep(0.05)
        self.assertIsNotNone(req)

        # Wrong generation rejected
        ok, reason = rt.submit_decision(
            "run-1", req["request_id"], "Retomar", req["nonce"], "gen-wrong", checkout=self.checkout, host_run=self.host_run
        )
        self.assertFalse(ok)

        # Valid decision accepted
        ok, _ = rt.submit_decision(
            "run-1", req["request_id"], "Retomar", req["nonce"], "gen-a", checkout=self.checkout, host_run=self.host_run
        )
        self.assertTrue(ok)
        t.join(timeout=5.0)
        self.assertEqual(results, ["Retomar"])

        # Replay rejected
        ok, _ = rt.submit_decision(
            "run-1", req["request_id"], "Retomar", req["nonce"], "gen-a", checkout=self.checkout, host_run=self.host_run
        )
        self.assertFalse(ok)

        # Controls: pause cleared when daemon unavailable, stop preserved
        ok, _ = rt.set_control("run-1", "pause", "gen-a", "n-pause", checkout=self.checkout, host_run=self.host_run)
        self.assertTrue(ok)
        ok, _ = rt.set_control("run-1", "stop", "gen-a", "n-stop", checkout=self.checkout, host_run=self.host_run)
        self.assertTrue(ok)
        rt.publish_daemon_state(
            self.checkout, self.host_run, pid=os.getpid(), generation="gen-a", verified=False, state="locked"
        )
        ctrls = rt.check_controls("run-1", checkout=self.checkout, host_run=self.host_run)
        self.assertFalse(ctrls["pause"])
        self.assertTrue(ctrls["stop"])

        # Handoff lock and Autopilot lock.d check
        self.assertFalse(rt.is_autopilot_locked(self.checkout, self.state_dir))
        (self.state_dir / "lock.d").mkdir(parents=True)
        self.assertTrue(rt.is_autopilot_locked(self.checkout, self.state_dir))
        with rt.handoff_lock(self.checkout, self.state_dir):
            pass


class HostRunnerIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / "proj"
        self.repo.mkdir()
        self.origin = self.root / "origin.git"
        subprocess.run(["git", "init", "--bare", "-b", "main", str(self.origin)], check=True, capture_output=True)
        subprocess.run(["git", "init", "-b", "main", str(self.repo)], check=True, capture_output=True)
        _git(self.repo, "config", "user.name", "Test")
        _git(self.repo, "config", "user.email", "test@example.invalid")
        _git(self.repo, "remote", "add", "origin", str(self.origin))
        (self.repo / ".sdd-lite").mkdir()
        (self.repo / ".sdd-lite" / "project-context.md").write_text(
            "# Context\n- **Project backlog:** enabled\n- **Backlog path:** `.sdd-lite/backlog.md`\n",
            encoding="utf-8",
        )
        (self.repo / ".sdd-lite" / "backlog.md").write_text("# Backlog\n", encoding="utf-8")
        (self.repo / ".autopilot").mkdir()

        # Copy host-deliver.sh and telegram_runtime.py into a local scripts dir with fake deliver.py
        self.scripts = self.root / "scripts"
        self.scripts.mkdir()
        shutil.copy2(SCRIPTS_DIR / "host-deliver.sh", self.scripts / "host-deliver.sh")
        shutil.copy2(SCRIPTS_DIR / "telegram_runtime.py", self.scripts / "telegram_runtime.py")
        (self.scripts / "host-deliver.sh").chmod(0o755)
        self.fake_state = self.root / "fake_deliver_state.json"
        self.fake_state.write_text(json.dumps({"delivered": [], "privately_ready": [], "fail_once": [], "always_fail": []}))
        (self.scripts / "deliver.py").write_text(self._fake_deliver_source(), encoding="utf-8")

        self.host_run = self.root / "host_run"
        self.state_dir = self.root / "state_dir"
        self.host_run.mkdir()
        self.state_dir.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def _fake_deliver_source(self) -> str:
        return f'''import json, pathlib, sys
BASE = "main"
STATE = pathlib.Path({str(self.fake_state)!r})
def load(): return json.loads(STATE.read_text())
def save(d): STATE.write_text(json.dumps(d))
if __name__ == "__main__":
    args = sys.argv[1:]
    if not args: sys.exit(0)
    cmd = args[0]
    if cmd in ("--draft-park", "--draft-restore", "--bridge-config", "--bootstrap-import"):
        sys.exit(0)
    if cmd == "--projection-data":
        import json as _j
        print(_j.dumps([dict(item="001-a", pr="pr", review="review")])); sys.exit(0)
    if cmd == "--delivery-summary":
        print("summary"); sys.exit(0)
    if cmd == "--record-host-proof":
        sys.exit(0)
    if cmd == "--finalize-host-draft":
        d = load(); d["finalized"] = d.get("finalized", 0) + 1; save(d); sys.exit(0)
    if cmd == "--is-delivered":
        item = args[1].partition(":")[0]
        sys.exit(0 if item in load()["delivered"] else 1)
    if cmd == "--is-privately-ready":
        item = args[1].partition(":")[0]
        sys.exit(0 if item in load()["privately_ready"] else 1)
    if cmd == "--ready-info":
        item = args[1].partition(":")[0]
        import subprocess
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        print(f"spec/{{item}} {{sha}}"); sys.exit(0)
    if cmd == "--mark-delivered":
        item = args[1].partition(":")[0]
        d = load()
        if item not in d["delivered"]: d["delivered"].append(item)
        save(d); sys.exit(0)
    if cmd == "--delivered-list":
        d = load()
        for it in args[1:]:
            it = it.partition(":")[0]
            if it in d["privately_ready"]:
                print(f"{{it}} main")
        sys.exit(0)
    if cmd == "--mark-batch-delivered":
        d = load()
        for it in args[1:]:
            it = it.partition(":")[0]
            if it not in d["delivered"]: d["delivered"].append(it)
        save(d); sys.exit(0)
    if "--check" in args:
        sys.exit(0)
    if "--defer-integrate" in args or "--host-batch" in args:
        item = [a for a in args if not a.startswith("--")][0].partition(":")[0]
        d = load()
        d.setdefault("invoked", []).append(item)
        if item in d.get("fail_once", []):
            d["fail_once"].remove(item)
            save(d); sys.exit(1)
        if item in d.get("always_fail", []):
            save(d); sys.exit(1)
        if "--host-batch" in args and item not in d["privately_ready"]:
            d["privately_ready"].append(item)
        save(d); sys.exit(0)
    sys.exit(0)
'''

    def _write_delivery_sh(self, pace: str, fail_deliver_run: bool = False):
        if pace == "per-feature":
            body = (
                'DELIVERY_PACE="per-feature"\n'
                'INTEGRATION_BRANCH="main"\n'
                'deliver_item() { return 0; }\n'
                'verify_item() { return 0; }\n'
            )
        else:
            dr = "return 1" if fail_deliver_run else "return 0"
            body = (
                'DELIVERY_PACE="end-of-run"\n'
                'INTEGRATION_BRANCH="main"\n'
                f'deliver_run() {{ {dr}; }}\n'
                'verify_run() { return 0; }\n'
            )
        (self.repo / ".autopilot" / "delivery.sh").write_text(body, encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-m", "init")
        _git(self.repo, "push", "-u", "origin", "main")

    def _env(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        env = os.environ.copy()
        env["SDD_DELIVER_CMD"] = f"python3 {self.scripts / 'deliver.py'}"
        env["SDD_HOST_RUN"] = str(self.host_run)
        env["SDD_STATE_DIR"] = str(self.state_dir)
        env["SDD_TELEGRAM_POLL_INTERVAL"] = "0.05"
        if extra:
            env.update(extra)
        return env

    def _run_host(self, items: list[str], extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["sh", str(self.scripts / "host-deliver.sh"), *items],
            cwd=self.repo,
            env=self._env(extra_env),
            capture_output=True,
            text=True,
        )

    def _answer_requests_thread(self, answers: list[str], stop_flag: threading.Event):
        pdir = rt.protocol_dir_for(self.repo, self.host_run)
        idx = 0
        seen = set()
        while not stop_flag.is_set() and idx < len(answers):
            req_dir = pdir / "requests"
            if req_dir.is_dir():
                for f in sorted(req_dir.glob("*.json")):
                    if f.name in seen:
                        continue
                    try:
                        req = json.loads(f.read_text())
                    except (OSError, ValueError):
                        continue
                    seen.add(f.name)
                    rt.submit_decision(
                        req["run_id"],
                        req["request_id"],
                        answers[idx],
                        req["nonce"],
                        req["daemon_generation"],
                        checkout=self.repo,
                        host_run=self.host_run,
                    )
                    idx += 1
                    break
            time.sleep(0.05)

    def test_per_feature_daemon_off_preserves_behavior(self):
        self._write_delivery_sh("per-feature")
        self.fake_state.write_text(json.dumps({"delivered": [], "privately_ready": [], "fail_once": [], "always_fail": ["001-a"]}))
        res = self._run_host(["001-a", "002-b:001-a", "003-c"])
        self.assertEqual(res.returncode, 1)
        state = json.loads(self.fake_state.read_text())
        self.assertEqual(state["delivered"], ["003-c"])

    def test_per_feature_retry_skip_and_dependency(self):
        self._write_delivery_sh("per-feature")
        rt.publish_daemon_state(self.repo, self.host_run, pid=os.getpid(), generation="g1", verified=True, state="verified")
        self.fake_state.write_text(json.dumps({
            "delivered": [], "privately_ready": [], "fail_once": ["001-a"], "always_fail": ["002-b"]
        }))
        stop_ev = threading.Event()
        t = threading.Thread(target=self._answer_requests_thread, args=(["Retomar", "Pular item"], stop_ev))
        t.start()
        try:
            res = self._run_host(["001-a", "002-b", "003-dep:002-b", "004-indep"])
        finally:
            stop_ev.set()
            t.join(timeout=5.0)
        self.assertEqual(res.returncode, 1)
        state = json.loads(self.fake_state.read_text())
        self.assertEqual(state["delivered"], ["001-a", "004-indep"])
        events, _ = rt.read_events(None, checkout=self.repo, host_run=self.host_run)
        types = [e["event_type"] for e in events]
        self.assertIn("BLOCKED", types)
        self.assertIn("DELIVERED_AND_VERIFIED", types)
        self.assertEqual(types[-1], "HOST_FINISHED")

    def test_end_of_run_batch_loop_stop_and_success(self):
        self._write_delivery_sh("end-of-run")
        rt.publish_daemon_state(self.repo, self.host_run, pid=os.getpid(), generation="g2", verified=True, state="verified")
        # 1) Stop early on blocked item skips deliver_run / finalization
        self.fake_state.write_text(json.dumps({
            "delivered": [], "privately_ready": [], "fail_once": [], "always_fail": ["002-b"]
        }))
        stop_ev = threading.Event()
        t = threading.Thread(target=self._answer_requests_thread, args=(["Parar execução"], stop_ev))
        t.start()
        try:
            res = self._run_host(["001-a", "002-b", "003-c"])
        finally:
            stop_ev.set()
            t.join(timeout=5.0)
        self.assertEqual(res.returncode, 1)
        state = json.loads(self.fake_state.read_text())
        self.assertEqual(state["delivered"], [])
        self.assertEqual(state.get("finalized", 0), 0)

        # 2) Retrying blocked item succeeds and emits DELIVERED_AND_VERIFIED after batch delivery
        self.fake_state.write_text(json.dumps({
            "delivered": [], "privately_ready": [], "fail_once": ["002-b"], "always_fail": []
        }))
        stop_ev2 = threading.Event()
        t2 = threading.Thread(target=self._answer_requests_thread, args=(["Retomar"], stop_ev2))
        t2.start()
        try:
            res2 = self._run_host(["001-a", "002-b"])
        finally:
            stop_ev2.set()
            t2.join(timeout=5.0)
        self.assertEqual(res2.returncode, 0, res2.stderr + res2.stdout)
        state2 = json.loads(self.fake_state.read_text())
        self.assertEqual(state2["delivered"], ["001-a", "002-b"])
        self.assertEqual(state2.get("finalized"), 1)

    def test_dirty_backlog_safe_point_pauses_without_overwriting(self):
        self._write_delivery_sh("per-feature")
        rt.publish_daemon_state(self.repo, self.host_run, pid=os.getpid(), generation="g3", verified=True, state="verified")
        hook = f"printf '\\n## 099-idea\\n' >> {self.repo / '.sdd-lite' / 'backlog.md'}"
        stop_ev = threading.Event()
        t = threading.Thread(target=self._answer_requests_thread, args=(["Parar execução"], stop_ev))
        t.start()
        try:
            res = self._run_host(["001-a"], extra_env={"SDD_HOST_SAFE_POINT_HOOK": hook})
        finally:
            stop_ev.set()
            t.join(timeout=5.0)
        self.assertEqual(res.returncode, 1)
        self.assertIn("uncommitted backlog flush in .sdd-lite/backlog.md must be committed or stashed before continuing", res.stdout)
        self.assertIn("## 099-idea", (self.repo / ".sdd-lite" / "backlog.md").read_text())
        state = json.loads(self.fake_state.read_text())
        self.assertEqual(state.get("invoked", []), [])


class DeliverSnapshotAndGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-b", "main", str(self.repo)], check=True, capture_output=True)
        _git(self.repo, "config", "user.name", "Test")
        _git(self.repo, "config", "user.email", "test@example.invalid")
        (self.repo / ".sdd-lite").mkdir()
        (self.repo / ".sdd-lite" / "project-context.md").write_text(
            "# Context\n- **Project backlog:** enabled\n- **Backlog path:** `.sdd-lite/backlog.md`\n",
            encoding="utf-8",
        )
        (self.repo / ".sdd-lite" / "backlog.md").write_text("# Backlog\n", encoding="utf-8")
        (self.repo / ".autopilot").mkdir()
        shutil.copy2(REPO_ROOT / ".autopilot" / "autopilot.json", self.repo / ".autopilot" / "autopilot.json")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-m", "init")
        self.sdd_run = self.root / "sdd_run"
        self.sdd_run.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_snapshot_schema_and_dirty_backlog_guard(self):
        # Test --is-privately-ready and snapshot writer + guard via python subprocess in self.repo
        script = f"""
import json, pathlib, sys
sys.path.insert(0, {str(SCRIPTS_DIR)!r})
import deliver, routing
deliver.write_status_snapshot(state="active", active_item="001-x", stage="code", wave=1, tasks=["T001-01"], cli="opencode", model="ollama/ornith-1.5:9b")
snap = json.loads((pathlib.Path({str(self.sdd_run)!r}) / "status-snapshot.json").read_text())
assert snap["version"] == 1
assert snap["state"] == "active"
assert snap["updated_at"].endswith("Z")
assert snap["active_item"] == "001-x"
assert snap["stage"] == "code"
assert snap["wave"] == 1
assert snap["tasks"] == ["T001-01"]
assert snap["cli"] == "opencode"
assert snap["model"] == "ollama/ornith-1.5:9b"
assert isinstance(snap["quotas"], dict)

deliver.write_status_snapshot(state="idle", active_item=None, stage=None, wave=None, tasks=[], cli=None, model=None)
snap2 = json.loads((pathlib.Path({str(self.sdd_run)!r}) / "status-snapshot.json").read_text())
assert snap2["state"] == "idle"
assert snap2["tasks"] == []

# Dirty backlog guard raises Stop (never StopIteration)
(pathlib.Path(".sdd-lite/backlog.md")).write_text("# Backlog\\n## 099-x\\n")
try:
    deliver.guard_dirty_backlog()
    raise AssertionError("expected Stop")
except deliver.Stop as exc:
    assert "uncommitted backlog flush" in str(exc)
"""
        env = os.environ.copy()
        env["SDD_RUN"] = str(self.sdd_run)
        res = subprocess.run([sys.executable, "-c", script], cwd=self.repo, env=env, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

        res_ready = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "deliver.py"), "--is-privately-ready", "001-x"],
            cwd=self.repo,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(res_ready.returncode, 1)


if __name__ == "__main__":
    unittest.main()
