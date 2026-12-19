#!/usr/bin/env python3
"""Deterministic tests for skills/sdd-lite/scripts/telegram_status.py (S024-03)."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "skills" / "sdd-lite" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import telegram_status  # noqa: E402


def _utc(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)


class FakeCommandRunner:
    """Fake subprocess runner recording invocations and returning scripted responses."""

    def __init__(self, handlers=None):
        self.calls = []
        self.handlers = handlers or []

    def __call__(self, cmd, *, cwd=None, timeout=None):
        self.calls.append({"cmd": list(cmd), "cwd": cwd, "timeout": timeout})
        for predicate, result in self.handlers:
            if predicate(cmd):
                if isinstance(result, Exception):
                    raise result
                if callable(result):
                    return result(cmd)
                return result
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="unexpected command")


def _write_compose(project_dir: Path, name: str = "sdd-lite-autopilot", volume_name: str | None = None, image: str | None = None):
    autopilot = project_dir / ".autopilot"
    autopilot.mkdir(parents=True, exist_ok=True)
    lines = [f"name: {name}", "services:", "  agent:"]
    if image:
        lines.append(f"    image: {image}")
    else:
        lines.append("    build:")
        lines.append("      context: .")
    lines.extend([
        "    volumes:",
        "      - ..:/workspace/project",
        "      - home:/home/agent",
        "      - run:/workspace/run",
        "volumes:",
        "  home:",
        "  run:",
    ])
    if volume_name:
        lines.append(f"    name: {volume_name}")
    (autopilot / "compose.yml").write_text("\n".join(lines) + "\n", encoding="utf-8")


class TelegramStatusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project_dir = Path(self.tmp.name) / "repo"
        self.project_dir.mkdir(parents=True, exist_ok=True)
        self.host_run = Path(self.tmp.name) / "host-run"
        self.host_run.mkdir(parents=True, exist_ok=True)
        _write_compose(self.project_dir)

    def tearDown(self):
        self.tmp.cleanup()

    def test_resolve_compose_via_docker_compose_config_and_fallback(self):
        cfg_json = json.dumps({
            "name": "custom-proj",
            "services": {
                "agent": {
                    "image": "custom-agent:v1",
                    "volumes": [{"type": "volume", "source": "run", "target": "/workspace/run"}],
                }
            },
            "volumes": {"run": {"name": "custom-proj_custom-run"}},
        })
        runner = FakeCommandRunner([
            (lambda c: c[:3] == ["docker", "compose", "config"] or (len(c) >= 4 and c[1] == "compose" and "config" in c),
             subprocess.CompletedProcess(["docker"], 0, stdout=cfg_json, stderr="")),
        ])
        target = telegram_status.resolve_compose_target(self.project_dir, run_cmd=runner)
        self.assertTrue(target["available"])
        self.assertEqual(target["volume"], "custom-proj_custom-run")
        self.assertEqual(target["image"], "custom-agent:v1")

        # Fallback to compose.yml parsing when docker compose config fails
        _write_compose(self.project_dir, name="myproj", volume_name="explicit_run_vol", image="myproj-img:latest")
        fallback_runner = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="no compose")),
        ])
        target2 = telegram_status.resolve_compose_target(self.project_dir, run_cmd=fallback_runner)
        self.assertTrue(target2["available"])
        self.assertEqual(target2["volume"], "explicit_run_vol")
        self.assertEqual(target2["image"], "myproj-img:latest")

    def test_active_snapshot_quotas_host_log_and_git_commits(self):
        now = _utc("2026-12-19T17:32:00Z")
        snapshot = {
            "version": 1,
            "run_id": "run-123",
            "state": "active",
            "updated_at": "2026-12-19T17:30:00Z",
            "active_item": "024-telegram-host-control-daemon",
            "stage": "code",
            "wave": 1,
            "tasks": ["T024-01", "T024-03"],
            "cli": "claude",
            "model": "sonnet",
            "quotas": {
                "claude": {
                    "status": "ok",
                    "remaining_pct": 72.5,
                    "reserve_pct": 65,
                    "resets_at": "2026-12-19T20:00:00Z",
                    "sampled_at": "2026-12-19T17:25:00Z",
                },
                "opencode": {
                    "status": "unlimited",
                    "remaining_pct": None,
                    "reserve_pct": None,
                    "resets_at": None,
                    "sampled_at": "2026-12-19T17:20:00Z",
                },
                "codex": {
                    "status": "unknown",
                    "remaining_pct": None,
                    "reserve_pct": 85,
                    "resets_at": None,
                    "sampled_at": None,
                },
            },
        }
        helper_payload = {
            "snapshot_exists": True,
            "snapshot_raw": json.dumps(snapshot),
            "logbook_exists": True,
            "logbook_tail": ["- 17:30:00 wave 1 started"],
            "logbook_quota_lines": ["- 17:25:00 T024-01 [claude sonnet]: 45s, quota 75% -> 72.5%"],
        }
        (self.host_run / "logbook.md").write_text("- 17:29:00 HOST_START 024-telegram-host-control-daemon\n", encoding="utf-8")

        runner = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="fallback")),
            (lambda c: c[:2] == ["docker", "run"], subprocess.CompletedProcess(["docker"], 0, stdout=json.dumps(helper_payload), stderr="")),
            (lambda c: c[0] == "git", subprocess.CompletedProcess(["git"], 0, stdout="abc1234|2026-12-19T17:00:00Z|feat: initial\n", stderr="")),
        ])

        status = telegram_status.get_status(
            project_dir=self.project_dir,
            host_run_dir=self.host_run,
            run_cmd=runner,
            now_fn=lambda: now,
        )

        # Verify bounded read-only networkless docker invocation with no credential mounts
        docker_calls = [c["cmd"] for c in runner.calls if c["cmd"][:2] == ["docker", "run"]]
        self.assertEqual(len(docker_calls), 1)
        dcmd = docker_calls[0]
        self.assertIn("--rm", dcmd)
        self.assertIn("--network", dcmd)
        self.assertEqual(dcmd[dcmd.index("--network") + 1], "none")
        self.assertIn("sdd-lite-autopilot_run:/run:ro", dcmd)
        self.assertNotIn(str(self.project_dir), " ".join(dcmd))

        self.assertTrue(status["container"]["available"])
        self.assertEqual(status["snapshot"]["freshness"], "current")
        self.assertFalse(status["snapshot"]["stale"])
        self.assertEqual(status["snapshot"]["data"]["wave"], 1)
        self.assertEqual(status["snapshot"]["data"]["tasks"], ["T024-01", "T024-03"])
        self.assertEqual(status["snapshot"]["data"]["cli"], "claude")

        quotas = status["snapshot"]["data"]["quotas"]
        self.assertEqual(quotas["claude"]["freshness"], "current")
        self.assertEqual(quotas["claude"]["remaining_pct"], 72.5)
        self.assertEqual(quotas["opencode"]["freshness"], "current")
        self.assertEqual(quotas["opencode"]["status"], "unlimited")
        self.assertEqual(quotas["codex"]["freshness"], "unknown")
        self.assertTrue(quotas["codex"]["unknown"])

        self.assertTrue(status["host_logbook"]["available"])
        self.assertEqual(len(status["recent_commits"]["commits"]), 1)
        self.assertEqual(status["recent_commits"]["commits"][0]["hash"], "abc1234")

        text = telegram_status.format_status(status)
        self.assertIn("active", text)
        self.assertIn("T024-01", text)
        self.assertIn("claude", text)
        self.assertIn("72.5%", text)
        self.assertIn("abc1234", text)

    def test_staleness_boundaries_for_snapshot_and_quotas(self):
        # 181s old active snapshot -> stale; 3601s old quota -> stale; past resets_at -> stale
        now = _utc("2026-12-19T18:00:00Z")
        snapshot = {
            "version": 1,
            "run_id": "run-stale",
            "state": "active",
            "updated_at": "2026-12-19T17:56:59Z",  # 181s ago
            "active_item": "024",
            "stage": "plan",
            "wave": None,
            "tasks": [],
            "cli": "agy",
            "model": "gemini",
            "quotas": {
                "agy": {
                    "status": "ok",
                    "remaining_pct": 80.0,
                    "reserve_pct": 85,
                    "resets_at": "2026-12-19T20:00:00Z",
                    "sampled_at": "2026-12-19T16:59:59Z",  # 3601s ago
                },
                "claude": {
                    "status": "ok",
                    "remaining_pct": 90.0,
                    "reserve_pct": 65,
                    "resets_at": "2026-12-19T17:59:00Z",  # in the past
                    "sampled_at": "2026-12-19T17:50:00Z",
                },
            },
        }
        helper_payload = {
            "snapshot_exists": True,
            "snapshot_raw": json.dumps(snapshot),
            "logbook_exists": False,
            "logbook_tail": [],
            "logbook_quota_lines": [],
        }
        runner = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="fallback")),
            (lambda c: c[:2] == ["docker", "run"], subprocess.CompletedProcess(["docker"], 0, stdout=json.dumps(helper_payload), stderr="")),
            (lambda c: c[0] == "git", subprocess.CompletedProcess(["git"], 0, stdout="", stderr="")),
        ])
        status = telegram_status.get_status(
            project_dir=self.project_dir,
            host_run_dir=self.host_run,
            run_cmd=runner,
            now_fn=lambda: now,
        )
        self.assertTrue(status["snapshot"]["stale"])
        self.assertEqual(status["snapshot"]["freshness"], "stale")
        self.assertTrue(status["snapshot"]["data"]["quotas"]["agy"]["stale"])
        self.assertEqual(status["snapshot"]["data"]["quotas"]["agy"]["freshness"], "stale")
        self.assertTrue(status["snapshot"]["data"]["quotas"]["claude"]["stale"])
        self.assertEqual(status["snapshot"]["data"]["quotas"]["claude"]["freshness"], "stale")

        text = telegram_status.format_status(status)
        self.assertIn("stale", text.lower())

        # Idle snapshot >180s old is NOT stale
        snapshot["state"] = "idle"
        helper_payload["snapshot_raw"] = json.dumps(snapshot)
        runner2 = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="fallback")),
            (lambda c: c[:2] == ["docker", "run"], subprocess.CompletedProcess(["docker"], 0, stdout=json.dumps(helper_payload), stderr="")),
            (lambda c: c[0] == "git", subprocess.CompletedProcess(["git"], 0, stdout="", stderr="")),
        ])
        idle_status = telegram_status.get_status(
            project_dir=self.project_dir,
            host_run_dir=self.host_run,
            run_cmd=runner2,
            now_fn=lambda: now,
        )
        self.assertFalse(idle_status["snapshot"]["stale"])
        self.assertEqual(idle_status["snapshot"]["freshness"], "idle")

    def test_helper_timeout_and_missing_volume_report_unavailable(self):
        # Timeout
        runner_timeout = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="fallback")),
            (lambda c: c[:2] == ["docker", "run"], subprocess.TimeoutExpired(cmd=["docker", "run"], timeout=10)),
            (lambda c: c[0] == "git", subprocess.CompletedProcess(["git"], 1, stdout="", stderr="not a git repo")),
        ])
        status = telegram_status.get_status(
            project_dir=self.project_dir,
            host_run_dir=self.host_run,
            run_cmd=runner_timeout,
            timeout=10,
            now_fn=lambda: _utc("2026-12-19T18:00:00Z"),
        )
        self.assertFalse(status["container"]["available"])
        self.assertEqual(status["container"]["status"], "unavailable")
        self.assertIn("timed out", status["container"]["error"].lower())
        self.assertEqual(status["snapshot"]["freshness"], "unavailable")
        self.assertIn("unavailable", telegram_status.format_status(status).lower())

        # Missing volume
        runner_missing = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="fallback")),
            (lambda c: c[:2] == ["docker", "run"], subprocess.CompletedProcess(["docker"], 125, stdout="", stderr="Error: No such volume: sdd-lite-autopilot_run")),
            (lambda c: c[0] == "git", subprocess.CompletedProcess(["git"], 0, stdout="", stderr="")),
        ])
        status2 = telegram_status.get_status(
            project_dir=self.project_dir,
            host_run_dir=self.host_run,
            run_cmd=runner_missing,
            now_fn=lambda: _utc("2026-12-19T18:00:00Z"),
        )
        self.assertFalse(status2["container"]["available"])
        self.assertEqual(status2["container"]["status"], "unavailable")
        self.assertIn("No such volume", status2["container"]["error"])

    def test_partial_snapshot_and_quota_beyond_recent_log_lines(self):
        # Partial snapshot (missing quotas, updated_at, tasks) + logbook with >50 lines where quota is at top
        partial_snapshot = {
            "version": 1,
            "state": "active",
            "active_item": "024-telegram-host-control-daemon",
        }
        old_quota_line = "- 12:00:00 T024-01 [claude sonnet]: 30s, quota 88% -> 84%"
        filler_lines = [f"- 12:01:{i:02d} step {i} running" for i in range(55)]
        all_lines = [old_quota_line] + filler_lines

        # Test the container-side parser helper logic directly on logbook text
        parsed_log = telegram_status.parse_logbook_lines(all_lines, tail_count=10)
        self.assertEqual(len(parsed_log["recent_lines"]), 10)
        self.assertEqual(len(parsed_log["quota_observations"]), 1)
        self.assertEqual(parsed_log["quota_observations"][0]["cli"], "claude")
        self.assertEqual(parsed_log["quota_observations"][0]["remaining_pct"], 84.0)
        self.assertEqual(parsed_log["quota_observations"][0]["time"], "12:00:00")

        helper_payload = {
            "snapshot_exists": True,
            "snapshot_raw": json.dumps(partial_snapshot),
            "logbook_exists": True,
            "logbook_tail": parsed_log["recent_lines"],
            "logbook_quota_lines": [old_quota_line],
        }
        runner = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="fallback")),
            (lambda c: c[:2] == ["docker", "run"], subprocess.CompletedProcess(["docker"], 0, stdout=json.dumps(helper_payload), stderr="")),
            (lambda c: c[0] == "git", subprocess.CompletedProcess(["git"], 0, stdout="", stderr="")),
        ])
        status = telegram_status.get_status(
            project_dir=self.project_dir,
            host_run_dir=self.host_run,
            run_cmd=runner,
            now_fn=lambda: _utc("2026-12-19T18:00:00Z"),
        )
        self.assertTrue(status["snapshot"]["partial"])
        self.assertTrue(status["snapshot"]["stale"])
        self.assertEqual(status["snapshot"]["freshness"], "unknown")
        self.assertEqual(len(status["container_logbook"]["quota_observations"]), 1)
        self.assertEqual(status["container_logbook"]["quota_observations"][0]["remaining_pct"], 84.0)

    def test_real_repo_compose_and_corrupt_or_missing_snapshot(self):
        # Actual repo .autopilot/compose.yml resolves sdd-lite-autopilot_run without docker compose binary
        fallback_runner = FakeCommandRunner([
            (lambda c: "compose" in c, FileNotFoundError("docker not installed")),
        ])
        real_target = telegram_status.resolve_compose_target(ROOT, run_cmd=fallback_runner)
        self.assertTrue(real_target["available"])
        self.assertEqual(real_target["volume"], "sdd-lite-autopilot_run")
        self.assertEqual(real_target["image"], "sdd-lite-autopilot-agent")

        # Corrupt snapshot JSON -> unavailable, but container logbook still readable
        helper_corrupt = {
            "snapshot_exists": True,
            "snapshot_raw": "{not-json",
            "logbook_exists": True,
            "logbook_tail": ["- 10:00:00 started"],
            "logbook_quota_lines": ["- 09:50:00 T024-01 [codex gpt]: 10s, quota 90% -> 89%"],
        }
        runner = FakeCommandRunner([
            (lambda c: "compose" in c, subprocess.CompletedProcess(["docker"], 1, stdout="", stderr="fallback")),
            (lambda c: c[:2] == ["docker", "run"], subprocess.CompletedProcess(["docker"], 0, stdout=json.dumps(helper_corrupt), stderr="")),
            (lambda c: c[0] == "git", subprocess.CompletedProcess(["git"], 0, stdout="", stderr="")),
        ])
        status = telegram_status.get_status(
            project_dir=self.project_dir,
            host_run_dir=self.host_run,
            run_cmd=runner,
            now_fn=lambda: _utc("2026-12-19T18:00:00Z"),
        )
        self.assertFalse(status["snapshot"]["available"])
        self.assertEqual(status["snapshot"]["freshness"], "unavailable")
        self.assertIn("invalid snapshot JSON", status["snapshot"]["error"])
        self.assertTrue(status["container_logbook"]["available"])
        self.assertEqual(status["container_logbook"]["quota_observations"][0]["cli"], "codex")


if __name__ == "__main__":
    unittest.main()
