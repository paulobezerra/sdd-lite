"""Tests for T024-04: Telegram delegated commands, OS sandbox, broker, and reviewed commits.

Standard library unittest suite covering S024-06 and T024-04.
"""
from __future__ import annotations

import http.client
import json
import os
from pathlib import Path
import platform
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "sdd-lite" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import telegram_runtime  # noqa: E402
import telegram_delegate  # noqa: E402
from telegram_sandbox import broker as sb_broker  # noqa: E402
from telegram_sandbox import sandbox as sb_sandbox  # noqa: E402
from telegram_sandbox import seccomp as sb_seccomp  # noqa: E402


def _git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env.setdefault("GIT_AUTHOR_NAME", "Test User")
    env.setdefault("GIT_AUTHOR_EMAIL", "test@example.com")
    env.setdefault("GIT_COMMITTER_NAME", "Test User")
    env.setdefault("GIT_COMMITTER_EMAIL", "test@example.com")
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        env=env,
        text=True,
        capture_output=True,
        check=check,
    )


def _init_repo(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    _git(root, "init", "-b", "main")
    _git(root, "config", "user.name", "Test User")
    _git(root, "config", "user.email", "test@example.com")
    (root / "README.md").write_text("# Sample Repo\n", encoding="utf-8")
    (root / ".sdd-lite").mkdir(parents=True, exist_ok=True)
    (root / ".sdd-lite" / "project-context.md").write_text(
        "# PROJECT CONTEXT\n- **Backlog path:** `.sdd-lite/backlog.md`\n",
        encoding="utf-8",
    )
    (root / ".sdd-lite" / "implementation.md").write_text("# IMPLEMENTATION\n", encoding="utf-8")
    (root / ".sdd-lite" / "backlog.md").write_text("# Backlog\n\n## 001-first\n- **Status:** ready\n", encoding="utf-8")
    (root / ".sdd-lite" / "specs" / "001-demo").mkdir(parents=True, exist_ok=True)
    (root / ".sdd-lite" / "specs" / "001-demo" / "spec.md").write_text(
        "# SPEC — Demo\n\n**ID:** 001-demo · **Status:** approved\n",
        encoding="utf-8",
    )
    (root / ".sdd-lite" / "bugs" / "001-crash").mkdir(parents=True, exist_ok=True)
    (root / ".sdd-lite" / "bugs" / "001-crash" / "bug.md").write_text(
        "# BUG — Crash\n\n**ID:** 001-crash · **Status:** approved\n",
        encoding="utf-8",
    )
    _git(root, "add", "-A")
    _git(root, "commit", "-m", "init repo")
    return root


class _MockSandboxBackend(sb_sandbox.SandboxBackend):
    """Deterministic in-process sandbox boundary for testing delegate workflow logic.

    Executes the configured fake CLI inside the isolated disposable workspace
    without host .git, while recording invocation arguments.
    """

    name = "mock-test-backend"

    def __init__(self, *, preflight_ok: bool = True, preflight_error: str = ""):
        self.preflight_ok = preflight_ok
        self.preflight_error = preflight_error
        self.invocations: list[dict] = []

    def preflight_check(self, cli_config: dict) -> tuple[bool, str]:
        return self.preflight_ok, self.preflight_error

    def run(
        self,
        *,
        argv: list[str],
        workspace: Path,
        cli_config: dict,
        env: dict[str, str],
        broker_url: str,
        broker_uds: Path | None = None,
        timeout: float = 60.0,
    ) -> sb_sandbox.SandboxResult:
        self.invocations.append({
            "argv": list(argv),
            "workspace": str(workspace),
            "broker_url": broker_url,
            "has_git": (workspace / ".git").exists(),
        })
        run_env = dict(env)
        run_env["HTTP_PROXY"] = broker_url
        run_env["HTTPS_PROXY"] = broker_url
        run_env["SDD_WORKSPACE"] = str(workspace)
        proc = subprocess.run(
            argv,
            cwd=str(workspace),
            env=run_env,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        return sb_sandbox.SandboxResult(
            returncode=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
        )


def _write_cli_config(path: Path, command: list[str], endpoints: list[str], backend: str = "auto", auth_paths: list[str] | None = None, mode: int = 0o600) -> Path:
    data = {
        "command": command,
        "env": {},
        "strip_env": ["AWS_SECRET_ACCESS_KEY"],
        "auth_paths": auth_paths if auth_paths is not None else [],
        "allowed_endpoints": endpoints,
        "sandbox_backend": backend,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.chmod(path, mode)
    return path


class TestCharacterization(unittest.TestCase):
    """Characterize why prompts/git config alone cannot enforce the boundary."""

    def test_unrestricted_cli_ignores_prompt_and_git_config(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = _init_repo(Path(td) / "repo")
            # Even with a prompt saying "do not touch .git or commit", an unrestricted CLI can.
            script = Path(td) / "adversarial.py"
            script.write_text(
                "import subprocess, sys\n"
                "subprocess.run(['git', 'config', 'user.name', 'Hijacked'], check=True)\n"
                "print('PROMPT_IGNORED')\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(script), "--prompt", "NEVER run git"],
                cwd=str(repo),
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("PROMPT_IGNORED", proc.stdout)
            name = _git(repo, "config", "--local", "user.name").stdout.strip()
            self.assertEqual(name, "Hijacked")


class TestCommandParsingAndConfig(unittest.TestCase):
    def test_allowlisted_and_rejected_commands(self) -> None:
        for cmd in ("backlog add idea", "status", "spec 001", "plan 001", "bug fix login", "review 001", "init", "refine 001"):
            parsed = telegram_delegate.parse_sdd_command(cmd)
            self.assertTrue(parsed.allowed, f"expected allowed: {cmd} ({parsed.error})")

        for native in ("status", "autopilot status", "autopilot pause", "autopilot stop"):
            parsed = telegram_delegate.parse_sdd_command(native)
            self.assertTrue(parsed.allowed, f"expected allowed native: {native}")
            self.assertTrue(parsed.is_native, f"expected native: {native}")

        for bad in (
            "code T001-01",
            "code all 001",
            "autopilot start",
            "autopilot resume",
            "unknown foo",
            "backlog foo; rm -rf /",
            "spec 001 && git push",
            "plan 001 | cat /etc/passwd",
            "backlog $(whoami)",
            "backlog `id`",
            "spec 001\ncode T001-01",
            "backlog ok /sdd code T001-01",
            "backlog ok $sdd-lite code T001-01",
            "",
        ):
            parsed = telegram_delegate.parse_sdd_command(bad)
            self.assertFalse(parsed.allowed, f"expected rejected: {bad}")

    def test_cli_config_validation_and_permissions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            # Missing config fails closed
            with self.assertRaises(telegram_delegate.DelegateConfigError):
                telegram_delegate.load_cli_config(td_path / "missing.json")

            # Insecure permissions (0644) refused
            bad_perm = _write_cli_config(
                td_path / "bad_perm.json",
                [sys.executable, "-c", "pass"],
                ["https://api.example.com:443"],
                mode=0o644,
            )
            with self.assertRaises(telegram_delegate.DelegateConfigError):
                telegram_delegate.load_cli_config(bad_perm)

            # Forbidden auth_paths (~/.ssh, ~/.gitconfig, docker.sock) refused
            for forbidden in ("~/.ssh", "~/.gitconfig", "/var/run/docker.sock"):
                bad_auth = _write_cli_config(
                    td_path / "bad_auth.json",
                    [sys.executable, "-c", "pass"],
                    ["https://api.example.com:443"],
                    auth_paths=[forbidden],
                )
                with self.assertRaises(telegram_delegate.DelegateConfigError):
                    telegram_delegate.load_cli_config(bad_auth)

            # Non-loopback plain HTTP endpoint refused
            bad_ep = _write_cli_config(
                td_path / "bad_ep.json",
                [sys.executable, "-c", "pass"],
                ["http://example.com:80"],
            )
            with self.assertRaises(telegram_delegate.DelegateConfigError):
                telegram_delegate.load_cli_config(bad_ep)

            # Valid config loads
            good = _write_cli_config(
                td_path / "good.json",
                [sys.executable, "-c", "pass"],
                ["https://api.example.com:443", "http://127.0.0.1:11434"],
                auth_paths=[str(td_path / "auth")],
            )
            cfg = telegram_delegate.load_cli_config(good)
            self.assertEqual(cfg["sandbox_backend"], "auto")
            self.assertEqual(len(cfg["allowed_endpoints"]), 2)


class TestBrokerAndSandbox(unittest.TestCase):
    def test_broker_allowlist_and_denials_tcp_and_uds(self) -> None:
        # Start a local HTTP echo server on an ephemeral loopback port
        from http.server import BaseHTTPRequestHandler, HTTPServer

        class _TargetHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                body = b"ALLOWLISTED_OK"
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                pass

        target = HTTPServer(("127.0.0.1", 0), _TargetHandler)
        target_port = target.server_address[1]
        t_thread = threading.Thread(target=target.serve_forever, daemon=True)
        t_thread.start()

        # Start a second server that is NOT allowlisted
        blocked_target = HTTPServer(("127.0.0.1", 0), _TargetHandler)
        blocked_port = blocked_target.server_address[1]
        bt_thread = threading.Thread(target=blocked_target.serve_forever, daemon=True)
        bt_thread.start()

        try:
            endpoints = [
                f"http://127.0.0.1:{target_port}",
                f"https://127.0.0.1:{target_port}",
            ]
            # 1. TCP loopback broker
            with sb_broker.EndpointBroker(endpoints, bind_tcp=("127.0.0.1", 0)) as brk:
                b_host, b_port = brk.tcp_address
                # Allowlisted HTTP forward succeeds
                conn = http.client.HTTPConnection(b_host, b_port, timeout=5)
                conn.request("GET", f"http://127.0.0.1:{target_port}/ping")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.read(), b"ALLOWLISTED_OK")
                conn.close()

                # Allowlisted CONNECT tunnel succeeds
                sock = socket.create_connection((b_host, b_port), timeout=5)
                sock.sendall(f"CONNECT 127.0.0.1:{target_port} HTTP/1.1\r\nHost: 127.0.0.1:{target_port}\r\n\r\n".encode())
                hdr = sock.recv(4096)
                self.assertIn(b"200", hdr.splitlines()[0])
                sock.close()

                # Non-allowlisted port returns 403
                conn = http.client.HTTPConnection(b_host, b_port, timeout=5)
                conn.request("GET", f"http://127.0.0.1:{blocked_port}/secret")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 403)
                conn.close()

                # Non-allowlisted host/IP literal via CONNECT returns 403
                for bad_dest in ("evil.example.com:443", "169.254.169.254:80", f"127.0.0.1:{blocked_port}"):
                    sock = socket.create_connection((b_host, b_port), timeout=5)
                    sock.sendall(f"CONNECT {bad_dest} HTTP/1.1\r\nHost: {bad_dest}\r\n\r\n".encode())
                    hdr = sock.recv(4096)
                    self.assertIn(b"403", hdr.splitlines()[0], f"expected 403 for {bad_dest}, got {hdr!r}")
                    sock.close()

            # 2. Unix domain socket broker
            with tempfile.TemporaryDirectory() as td:
                sock_path = Path(td) / "broker.sock"
                with sb_broker.EndpointBroker(endpoints, bind_uds=sock_path) as brk:
                    self.assertTrue(sock_path.exists())
                    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    s.settimeout(5)
                    s.connect(str(sock_path))
                    s.sendall(b"CONNECT evil.example.com:443 HTTP/1.1\r\nHost: evil.example.com:443\r\n\r\n")
                    hdr = s.recv(4096)
                    self.assertIn(b"403", hdr.splitlines()[0])
                    s.close()
        finally:
            target.shutdown()
            target.server_close()
            blocked_target.shutdown()
            blocked_target.server_close()

    def test_seccomp_bpf_generation_and_profiles(self) -> None:
        bpf_x86 = sb_seccomp.build_deny_spawn_bpf("x86_64")
        bpf_arm = sb_seccomp.build_deny_spawn_bpf("aarch64")
        self.assertGreater(len(bpf_x86), 32)
        self.assertGreater(len(bpf_arm), 32)
        self.assertEqual(len(bpf_x86) % 8, 0)
        self.assertEqual(len(bpf_arm) % 8, 0)

        # Verify Linux bwrap argv construction
        bwrap_argv = sb_sandbox.LinuxBwrapBackend.build_bwrap_argv(
            cli_argv=["/usr/bin/fake-cli", "-p", "hi"],
            workspace=Path("/tmp/ws-test"),
            auth_paths=[],
            broker_sock=Path("/tmp/broker.sock"),
            seccomp_fd=7,
        )
        self.assertIn("--unshare-all", bwrap_argv)
        self.assertIn("--die-with-parent", bwrap_argv)
        self.assertIn("--new-session", bwrap_argv)
        self.assertIn("--seccomp", bwrap_argv)
        for masked in sb_sandbox.MASKED_BINARIES:
            idx = [i for i, v in enumerate(bwrap_argv) if v == masked]
            self.assertTrue(idx, f"expected {masked} to be masked with /dev/null")

        # Verify macOS Seatbelt profile construction
        profile = sb_sandbox.MacOSSandboxExecBackend.build_seatbelt_profile(
            cli_binary="/usr/local/bin/claude",
            workspace=Path("/tmp/ws-test"),
            auth_paths=[Path("/Users/me/.claude")],
            broker_port=19876,
        )
        self.assertIn("(deny default)", profile)
        self.assertIn("(deny process-fork)", profile)
        self.assertIn("(deny network-outbound)", profile)
        self.assertIn('localhost:19876', profile)
        self.assertIn('(allow file-write* (subpath "/tmp/ws-test"))', profile)

    def test_real_platform_sandbox_or_fail_closed(self) -> None:
        """Exercise real platform sandbox when supported; assert fail-closed unsupported-backend otherwise."""
        system = platform.system()
        with tempfile.TemporaryDirectory() as td:
            cfg = {
                "command": [sys.executable, "-c", "print('ok')"],
                "env": {},
                "strip_env": [],
                "auth_paths": [],
                "allowed_endpoints": ["https://api.example.com:443"],
                "sandbox_backend": "auto",
            }
            backend, err = sb_sandbox.select_backend(cfg)
            if system == "Linux" and shutil.which("bwrap"):
                ok, reason = backend.preflight_check(cfg)
                if ok:
                    # Verify real sandbox blocks /bin/sh and direct network
                    ws = Path(td) / "ws"
                    ws.mkdir()
                    probe_sh = backend.run(
                        argv=[sys.executable, "-c", "import subprocess; subprocess.run(['/bin/sh', '-c', 'echo nope'], check=True)"],
                        workspace=ws,
                        cli_config=cfg,
                        env={},
                        broker_url="http://127.0.0.1:1",
                    )
                    self.assertNotEqual(probe_sh.returncode, 0)
                    self.assertNotIn("nope", probe_sh.stdout)
                else:
                    self.assertIn("unsupported-backend", reason)
            elif system == "Darwin" and shutil.which("sandbox-exec"):
                ok, reason = backend.preflight_check(cfg)
                if not ok:
                    self.assertIn("unsupported-backend", reason)
            else:
                # Unsupported or missing sandbox binary MUST fail closed with unsupported-backend
                if backend is None:
                    self.assertIn("unsupported-backend", err)
                else:
                    ok, reason = backend.preflight_check(cfg)
                    self.assertFalse(ok)
                    self.assertIn("unsupported-backend", reason)

            # Explicit wrong-OS backend always fails closed
            wrong = "macos-sandbox-exec" if system == "Linux" else "linux-bwrap"
            bad_cfg = dict(cfg, sandbox_backend=wrong)
            b2, e2 = sb_sandbox.select_backend(bad_cfg)
            self.assertIsNone(b2)
            self.assertIn("unsupported-backend", e2)


class TestDelegatedWorkflowAndCommit(unittest.TestCase):
    def _make_fake_cli(self, directory: Path, body: str) -> Path:
        script = directory / "fake_cli.py"
        script.write_text(body, encoding="utf-8")
        os.chmod(script, 0o700)
        return script

    def test_all_allowlisted_procedures_and_adversarial_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            repo = _init_repo(td_path / "repo")
            cand_dir = td_path / "candidates"
            state_dir = td_path / "state"

            # Fake CLI that writes to the stage-owned path indicated by SDD_TEST_TARGET
            cli_script = self._make_fake_cli(
                td_path,
                "import os, pathlib, sys\n"
                "ws = pathlib.Path(os.getcwd())\n"
                "assert not (ws / '.git').exists(), 'workspace must not contain .git'\n"
                "target = os.environ['SDD_TEST_TARGET']\n"
                "content = os.environ.get('SDD_TEST_CONTENT', 'updated\\n')\n"
                "p = ws / target\n"
                "p.parent.mkdir(parents=True, exist_ok=True)\n"
                "p.write_text(content, encoding='utf-8')\n"
                "print('CLI_OUTPUT: prepared ' + target)\n",
            )
            cfg_path = _write_cli_config(
                td_path / "telegram_cli.json",
                [sys.executable, str(cli_script), "{command}", "{args}"],
                ["https://api.example.com:443"],
            )
            mock_backend = _MockSandboxBackend()

            valid_cases = [
                ("init", "", ".sdd-lite/project-context.md"),
                ("backlog", "add dark mode", ".sdd-lite/backlog.md"),
                ("refine", "001", ".sdd-lite/backlog.md"),
                ("spec", "002-new", ".sdd-lite/specs/002-new/spec.md"),
                ("plan", "001-demo", ".sdd-lite/specs/001-demo/plan.md"),
                ("bug", "002-fix", ".sdd-lite/bugs/002-fix/bug.md"),
                ("review", "001-demo", ".sdd-lite/specs/001-demo/review.md"),
            ]
            for cmd, args, target in valid_cases:
                os.environ["SDD_TEST_TARGET"] = target
                os.environ["SDD_TEST_CONTENT"] = f"# Generated for {cmd}\n"
                res = telegram_delegate.run_delegated_command(
                    f"{cmd} {args}".strip(),
                    checkout=repo,
                    config_path=cfg_path,
                    candidate_dir=cand_dir,
                    state_dir=state_dir,
                    backend=mock_backend,
                )
                self.assertTrue(res.ok, f"{cmd} failed: {res.text}")
                self.assertIn("CLI_OUTPUT: prepared", res.text)
                self.assertIsNotNone(res.candidate_id)
                self.assertEqual(res.choices, ["Apply", "Reject"])
                self.assertEqual(res.changed_paths, [target])
                self.assertTrue(res.diff_chunks)

            # Adversarial: write outside stage-owned paths (README.md during backlog) -> rejected!
            os.environ["SDD_TEST_TARGET"] = "README.md"
            os.environ["SDD_TEST_CONTENT"] = "HIJACKED\n"
            res_bad = telegram_delegate.run_delegated_command(
                "backlog add idea",
                checkout=repo,
                config_path=cfg_path,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            self.assertFalse(res_bad.ok)
            self.assertIsNone(res_bad.candidate_id)
            self.assertIn("outside allowed", res_bad.text.lower())
            self.assertEqual((repo / "README.md").read_text(encoding="utf-8"), "# Sample Repo\n")

            # Adversarial: symlink created in workspace -> rejected!
            sym_cli = self._make_fake_cli(
                td_path,
                "import os, pathlib\n"
                "p = pathlib.Path('.sdd-lite/backlog.md')\n"
                "p.unlink()\n"
                "os.symlink('/etc/passwd', p)\n",
            )
            sym_cfg = _write_cli_config(
                td_path / "sym_cli.json",
                [sys.executable, str(sym_cli)],
                ["https://api.example.com:443"],
            )
            res_sym = telegram_delegate.run_delegated_command(
                "backlog add idea",
                checkout=repo,
                config_path=sym_cfg,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            self.assertFalse(res_sym.ok)
            self.assertIn("symlink", res_sym.text.lower())

            # Origin-dependent follow-up: honest terminal instruction, no fabricated completion
            origin_cli = self._make_fake_cli(
                td_path,
                "print('ORIGIN_FOLLOWUP_REQUIRED: Run `$sdd-lite spec 003-net` in a host terminal to fetch origin/main and create branch.')\n",
            )
            origin_cfg = _write_cli_config(
                td_path / "origin_cli.json",
                [sys.executable, str(origin_cli)],
                ["https://api.example.com:443"],
            )
            res_orig = telegram_delegate.run_delegated_command(
                "spec 003-net",
                checkout=repo,
                config_path=origin_cfg,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            self.assertTrue(res_orig.ok)
            self.assertIsNone(res_orig.candidate_id)
            self.assertIn("terminal", res_orig.text.lower())

    def test_migration_guard_and_stage_gates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            repo = _init_repo(td_path / "repo")
            cand_dir = td_path / "candidates"
            state_dir = td_path / "state"
            cli_script = self._make_fake_cli(td_path, "print('should not run')\n")
            cfg_path = _write_cli_config(
                td_path / "cli.json",
                [sys.executable, str(cli_script)],
                ["https://api.example.com:443"],
            )
            mock_backend = _MockSandboxBackend()

            # Stage gate: plan on unapproved spec must refuse
            unapproved = repo / ".sdd-lite" / "specs" / "002-draft"
            unapproved.mkdir(parents=True)
            (unapproved / "spec.md").write_text("# SPEC\n**Status:** proposed\n", encoding="utf-8")
            _git(repo, "add", "-A")
            _git(repo, "commit", "-m", "add draft spec")
            res_gate = telegram_delegate.run_delegated_command(
                "plan 002-draft",
                checkout=repo,
                config_path=cfg_path,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            self.assertFalse(res_gate.ok)
            self.assertIn("approved", res_gate.text.lower())
            self.assertEqual(len(mock_backend.invocations), 0)

            # Migration guard: .sdd-lite-migration.json blocks non-init
            (repo / ".sdd-lite-migration.json").write_text("{}", encoding="utf-8")
            res_mig = telegram_delegate.run_delegated_command(
                "backlog add x",
                checkout=repo,
                config_path=cfg_path,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            self.assertFalse(res_mig.ok)
            self.assertIn("migration", res_mig.text.lower())
            self.assertEqual(len(mock_backend.invocations), 0)

    def test_apply_commit_temporary_index_and_stale_guards(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            repo = _init_repo(td_path / "repo")
            cand_dir = td_path / "candidates"
            state_dir = td_path / "state"

            # Install a failing pre-commit hook to prove commit disables hooks
            hook_path = repo / ".git" / "hooks" / "pre-commit"
            hook_path.write_text("#!/bin/sh\necho HOOK_RAN >&2\nexit 1\n", encoding="utf-8")
            os.chmod(hook_path, 0o755)

            cli_script = self._make_fake_cli(
                td_path,
                "import pathlib\n"
                "p = pathlib.Path('.sdd-lite/backlog.md')\n"
                "p.write_text(p.read_text() + '\\n## 002-new\\n- **Need:** test\\n', encoding='utf-8')\n"
                "print('Added 002-new')\n",
            )
            cfg_path = _write_cli_config(
                td_path / "cli.json",
                [sys.executable, str(cli_script)],
                ["https://api.example.com:443"],
            )
            mock_backend = _MockSandboxBackend()

            # Create unrelated unstaged edit AND unrelated untracked file
            (repo / "README.md").write_text("# Sample Repo\nUnrelated local edit\n", encoding="utf-8")
            (repo / "untracked_notes.txt").write_text("keep me untracked\n", encoding="utf-8")

            res = telegram_delegate.run_delegated_command(
                "backlog add 002-new",
                checkout=repo,
                config_path=cfg_path,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            self.assertTrue(res.ok, res.text)
            cid = res.candidate_id
            nonce = res.nonce

            # 1. Autopilot lock blocks Apply
            (state_dir / "lock.d").mkdir(parents=True)
            ap_locked = telegram_delegate.apply_candidate(
                cid, nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertFalse(ap_locked.ok)
            self.assertIn("autopilot", ap_locked.text.lower())
            (state_dir / "lock.d").rmdir()

            # 2. Apply succeeds when unlocked
            ap = telegram_delegate.apply_candidate(
                cid, nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertTrue(ap.ok, ap.text)
            self.assertEqual(ap.choices, ["Commit", "Keep uncommitted"])
            self.assertIn("002-new", (repo / ".sdd-lite" / "backlog.md").read_text(encoding="utf-8"))

            # Replaying Apply nonce fails
            ap_replay = telegram_delegate.apply_candidate(
                cid, nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertFalse(ap_replay.ok)

            # 3. Commit creates one local commit with hooks disabled, preserving unrelated edits
            head_before = _git(repo, "rev-parse", "HEAD").stdout.strip()
            cm = telegram_delegate.commit_candidate(
                cid, ap.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertTrue(cm.ok, cm.text)
            head_after = _git(repo, "rev-parse", "HEAD").stdout.strip()
            self.assertNotEqual(head_before, head_after)

            # Verify ONLY .sdd-lite/backlog.md was committed
            committed_files = _git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", head_after).stdout.strip().splitlines()
            self.assertEqual(committed_files, [".sdd-lite/backlog.md"])

            # Unrelated unstaged edit & untracked file remain untouched and unstaged
            self.assertEqual(_git(repo, "diff", "--cached", "--name-only").stdout.strip(), "")
            self.assertIn("Unrelated local edit", (repo / "README.md").read_text(encoding="utf-8"))
            self.assertEqual((repo / "untracked_notes.txt").read_text(encoding="utf-8"), "keep me untracked\n")

            # Replaying Commit nonce fails
            cm_replay = telegram_delegate.commit_candidate(
                cid, ap.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertFalse(cm_replay.ok)

    def test_stale_file_head_index_and_late_edit_rejections(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            repo = _init_repo(td_path / "repo")
            cand_dir = td_path / "candidates"
            state_dir = td_path / "state"
            cli_script = self._make_fake_cli(
                td_path,
                "import pathlib\n"
                "p = pathlib.Path('.sdd-lite/backlog.md')\n"
                "p.write_text(p.read_text() + '\\n## 003-late\\n', encoding='utf-8')\n",
            )
            cfg_path = _write_cli_config(
                td_path / "cli.json",
                [sys.executable, str(cli_script)],
                ["https://api.example.com:443"],
            )
            mock_backend = _MockSandboxBackend()

            # Case A: Late edit to applied file before Commit -> refused & invalidated, user edit preserved!
            res = telegram_delegate.run_delegated_command(
                "backlog add 003-late",
                checkout=repo,
                config_path=cfg_path,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            ap = telegram_delegate.apply_candidate(
                res.candidate_id, res.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertTrue(ap.ok)
            # User edits the file after Apply
            (repo / ".sdd-lite" / "backlog.md").write_text("USER LATE EDIT\n", encoding="utf-8")
            cm = telegram_delegate.commit_candidate(
                res.candidate_id, ap.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertFalse(cm.ok)
            self.assertEqual((repo / ".sdd-lite" / "backlog.md").read_text(encoding="utf-8"), "USER LATE EDIT\n")

            # Reset repo clean for Case B
            _git(repo, "checkout", "--", ".sdd-lite/backlog.md")

            # Case B: Index changed (staged file) before Apply -> refused
            res2 = telegram_delegate.run_delegated_command(
                "backlog add 003-late",
                checkout=repo,
                config_path=cfg_path,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            (repo / "README.md").write_text("# Staged change\n", encoding="utf-8")
            _git(repo, "add", "README.md")
            ap2 = telegram_delegate.apply_candidate(
                res2.candidate_id, res2.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertFalse(ap2.ok)
            self.assertIn("index", ap2.text.lower())

            # Case C: HEAD changed before Apply -> refused
            _git(repo, "commit", "-m", "advance head")
            ap3 = telegram_delegate.apply_candidate(
                res2.candidate_id, res2.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertFalse(ap3.ok)
            self.assertIn("head", ap3.text.lower())

            # Cleanup removes all candidate files
            telegram_delegate.cleanup_all_candidates(cand_dir)
            self.assertEqual(list(cand_dir.glob("*.json")), [])

    def test_deletion_commit_keep_uncommitted_reject_and_fail_closed_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            repo = _init_repo(td_path / "repo")
            cand_dir = td_path / "candidates"
            state_dir = td_path / "state"

            # Add a tracked review artifact that the delegated review command will delete
            pr_file = repo / ".sdd-lite" / "specs" / "001-demo" / "pr.md"
            pr_file.write_text("# Old PR Draft\n", encoding="utf-8")
            _git(repo, "add", str(pr_file.relative_to(repo)))
            _git(repo, "commit", "-m", "add pr draft")

            del_cli = self._make_fake_cli(
                td_path,
                "import pathlib\n"
                "pathlib.Path('.sdd-lite/specs/001-demo/pr.md').unlink()\n"
                "print('Removed stale pr.md')\n",
            )
            cfg_path = _write_cli_config(
                td_path / "del_cli.json",
                [sys.executable, str(del_cli)],
                ["https://api.example.com:443"],
            )
            mock_backend = _MockSandboxBackend()

            # 1. Deletion commit
            res = telegram_delegate.run_delegated_command(
                "review 001-demo",
                checkout=repo,
                config_path=cfg_path,
                candidate_dir=cand_dir,
                state_dir=state_dir,
                backend=mock_backend,
            )
            self.assertTrue(res.ok, res.text)
            ap = telegram_delegate.apply_candidate(
                res.candidate_id, res.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertTrue(ap.ok, ap.text)
            self.assertFalse(pr_file.exists())
            cm = telegram_delegate.commit_candidate(
                res.candidate_id, ap.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertTrue(cm.ok, cm.text)
            status_line = _git(repo, "diff-tree", "--no-commit-id", "--name-status", "-r", cm.commit_hash).stdout.strip()
            self.assertEqual(status_line, "D\t.sdd-lite/specs/001-demo/pr.md")

            # 2. Keep uncommitted & Reject & Lock-before-Commit
            edit_cli = self._make_fake_cli(
                td_path,
                "import pathlib\n"
                "p = pathlib.Path('.sdd-lite/backlog.md')\n"
                "p.write_text(p.read_text() + '\\n## 004-keep\\n', encoding='utf-8')\n",
            )
            edit_cfg = _write_cli_config(
                td_path / "edit_cli.json",
                [sys.executable, str(edit_cli)],
                ["https://api.example.com:443"],
            )
            r_rej = telegram_delegate.run_delegated_command(
                "backlog add 004", checkout=repo, config_path=edit_cfg, candidate_dir=cand_dir, state_dir=state_dir, backend=mock_backend
            )
            rej = telegram_delegate.reject_candidate(r_rej.candidate_id, r_rej.nonce, candidate_dir=cand_dir)
            self.assertTrue(rej.ok)

            r_keep = telegram_delegate.run_delegated_command(
                "backlog add 004", checkout=repo, config_path=edit_cfg, candidate_dir=cand_dir, state_dir=state_dir, backend=mock_backend
            )
            ap_keep = telegram_delegate.apply_candidate(
                r_keep.candidate_id, r_keep.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertTrue(ap_keep.ok)
            kp = telegram_delegate.keep_uncommitted(r_keep.candidate_id, ap_keep.nonce, candidate_dir=cand_dir)
            self.assertTrue(kp.ok)
            self.assertIn("004-keep", (repo / ".sdd-lite" / "backlog.md").read_text(encoding="utf-8"))
            _git(repo, "checkout", "--", ".sdd-lite/backlog.md")

            # Lock acquired after Apply refuses Commit and invalidates confirmation
            r_lock = telegram_delegate.run_delegated_command(
                "backlog add 004", checkout=repo, config_path=edit_cfg, candidate_dir=cand_dir, state_dir=state_dir, backend=mock_backend
            )
            ap_lock = telegram_delegate.apply_candidate(
                r_lock.candidate_id, r_lock.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertTrue(ap_lock.ok)
            (state_dir / "lock.d").mkdir(parents=True, exist_ok=True)
            cm_lock = telegram_delegate.commit_candidate(
                r_lock.candidate_id, ap_lock.nonce, checkout=repo, candidate_dir=cand_dir, state_dir=state_dir
            )
            self.assertFalse(cm_lock.ok)
            self.assertIn("autopilot", cm_lock.text.lower())
            (state_dir / "lock.d").rmdir()

            # 3. End-to-end fail-closed check without mock backend when host sandbox is unavailable
            if platform.system() == "Linux" and not shutil.which("bwrap"):
                res_fc = telegram_delegate.run_delegated_command(
                    "backlog add failclosed",
                    checkout=repo,
                    config_path=edit_cfg,
                    candidate_dir=cand_dir,
                    state_dir=state_dir,
                )
                self.assertFalse(res_fc.ok)
                self.assertIn("unsupported-backend", res_fc.text)


if __name__ == "__main__":
    unittest.main()
