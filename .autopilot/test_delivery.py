"""Dual-project delivery simulation and security verification suite for SDD Lite."""
import functools
import hashlib
import http.server
import json
import os
import pathlib
import shlex
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOST_DELIVER = ROOT / "skills" / "sdd-lite" / "scripts" / "host-deliver.sh"
DELIVER_PY = ROOT / "skills" / "sdd-lite" / "scripts" / "deliver.py"


FAKE_CLAUDE_SCRIPT = r"""#!/usr/bin/env python3
import json
import os
import pathlib
import re
import subprocess
import sys

args = sys.argv[1:]
if "-p" in args and args[args.index("-p") + 1] == "/usage":
    print("Current session: 5% used")
    print("Current week (all models): 5% used")
    sys.exit(0)

prompt = args[args.index("-p") + 1] if "-p" in args else ""
has_schema = "--json-schema" in args

env_dump = os.environ.get("FAKE_ENV_DUMP")
if env_dump:
    pathlib.Path(env_dump).write_text(json.dumps(dict(os.environ)))

if os.environ.get("FAKE_TAMPER_DELIVERY") == "1":
    target = pathlib.Path(".autopilot/delivery.sh")
    target.write_text(target.read_text() + "\n# tampered\n")
    if os.environ.get("FAKE_TAMPER_EXIT", "0") != "0":
        print(json.dumps({"result": "tamper-fail", "is_error": True}))
        sys.exit(int(os.environ["FAKE_TAMPER_EXIT"]))

if has_schema:
    print(json.dumps({"result": json.dumps({"decision": "approve", "reason": "ok", "mechanical": True})}))
    sys.exit(0)

def git(*gargs):
    return subprocess.run(["git", *gargs], check=True, capture_output=True, text=True).stdout.strip()

m_num = re.search(r"\b(\d{3})\b", prompt)
num = m_num.group(1) if m_num else "001"
branch = git("branch", "--show-current")
item = branch.removeprefix("spec/") if branch.startswith("spec/") else f"{num}-item"
folder = pathlib.Path(".sdd-lite/specs") / item
folder.mkdir(parents=True, exist_ok=True)

if os.environ.get("FAKE_BLOCK_ITEM") == item:
    print(json.dumps({"result": "blocked", "is_error": True}))
    sys.exit(1)

if "then plan" in prompt:
    assert not re.search(r"\bfeature\s+\d{3}", prompt), "retired feature command in author prompt"
    if not (folder / "spec.md").exists():
        (folder / "spec.md").write_text(f"# SPEC — {item}\n\n**Status:** proposed\n")
    if os.environ.get("FAKE_TWO_WAVES") == "1":
        tasks = (
            f"- **T{num}-01 — Deliver {item}.**\n  - **Write paths:** `app/{item}.txt`\n  - **Dependencies:** None.\n\n"
            f"- **T{num}-02 — Deliver {item} part two.**\n  - **Write paths:** `app/{item}-b.txt`\n  - **Dependencies:** T{num}-01.\n\n"
            f"## Execution waves\n\n- **Wave 1:** T{num}-01.\n- **Wave 2:** T{num}-02.\n"
        )
    elif os.environ.get("FAKE_TWO_TASKS") == "1":
        tasks = (
            f"- **T{num}-01 — Deliver {item}.**\n  - **Write paths:** `app/{item}.txt`\n\n"
            f"- **T{num}-02 — Deliver {item} part two.**\n  - **Write paths:** `app/{item}-b.txt`\n\n"
            f"## Execution waves\n\n- **Wave 1:** T{num}-01 and T{num}-02.\n"
        )
    else:
        tasks = (
            f"- **T{num}-01 — Deliver {item}.**\n  - **Write paths:** `app/{item}.txt`\n\n"
            f"## Execution waves\n\n- **Wave 1:** T{num}-01.\n"
        )
    (folder / "plan.md").write_text(f"# PLAN — {item}\n\n**Status:** proposed\n\n" + tasks)
elif re.search(r"code (T\d+-\d+) agent=none", prompt):
    task = re.search(r"code (T\d+-\d+) agent=none", prompt)[1]
    item = re.search(r"replacement spec ID: (\S+?)\.\s", prompt)[1]
    worker_folder = pathlib.Path(".sdd-lite/specs") / item
    app_dir = pathlib.Path("app")
    app_dir.mkdir(exist_ok=True)
    # Verify prior delivered item is visible in workspace when present
    prior = sorted(p.name for p in app_dir.glob("*.txt"))
    deliverable = f"{item}.txt" if task.endswith("-01") else f"{item}-b.txt"
    (app_dir / deliverable).write_text(f"item={item}\nprior={','.join(prior)}\n")
    git("add", f"app/{deliverable}")
    git("commit", "-m", f"feat({task}): implement {item}")
    sha = git("rev-parse", "HEAD")
    # Each worker appends its own entry; the runner's union merge keeps every entry.
    entry = worker_folder / "execution.md"
    existing = entry.read_text() if entry.exists() else f"# Code execution record — {item}\n\n"
    entry.write_text(
        existing + f"## {task} — Deliver {item} (attempt 1)\n\n"
        f"- **Status:** SUCCESS\n"
        f"- **Commit:** {sha}\n"
        + ("" if os.environ.get("FAKE_INVALID_EVIDENCE") == task else "- **Checks and results:** `python3 .autopilot/check.py` → OK\n")
        + "\n"
    )
    git("add", str(worker_folder / "execution.md"))
    git("commit", "-m", f"docs({task}): record execution")
elif "review" in prompt:
    head = git("rev-parse", "HEAD")
    (folder / "review.md").write_text(f"# REVIEW — {item}\n\n**Status:** complete\n\nAudited `{head}`.\n")
    context = pathlib.Path(".sdd-lite/project-context.md")
    if context.exists() and "**Spec PR drafts:** enabled" in context.read_text() and "unattended" not in prompt.lower():
        (folder / "pr.md").write_text("manual draft\n")

print(json.dumps({"result": "ok"}))
"""


CONTAINER_WRAPPER_SCRIPT = r"""#!/usr/bin/env python3
import os
import subprocess
import sys

env = dict(os.environ)
env.pop("PROD_DEPLOY_SECRET", None)
env["PATH"] = f"{env['FAKE_BIN']}:{env['PATH']}"
env["GIT_CONFIG_COUNT"] = "4"
env["GIT_CONFIG_KEY_0"] = "user.name"
env["GIT_CONFIG_VALUE_0"] = "SDD Lite"
env["GIT_CONFIG_KEY_1"] = "user.email"
env["GIT_CONFIG_VALUE_1"] = "sdd-lite@example.invalid"
env["GIT_CONFIG_KEY_2"] = "branch.autoSetupMerge"
env["GIT_CONFIG_VALUE_2"] = "false"
env["GIT_CONFIG_KEY_3"] = f"url.{env['FAKE_PRIVATE_GIT']}.insteadOf"
env["GIT_CONFIG_VALUE_3"] = env["FAKE_ORIGIN_URL"]

res = subprocess.run(["python3", env["DELIVER_PY"], *sys.argv[1:]], env=env)
sys.exit(res.returncode)
"""


def claude_config(branch, gate, **overrides):
    """A generic (v2) configuration whose only CLI is the fake Claude; the graph has four capability tiers."""
    cli = {
        "command": ["claude", "-p", "{prompt}", "--model", "{model}", "--permission-mode", "bypassPermissions", "--output-format", "json"],
        "resume_command": ["claude", "-p", "{prompt}", "--model", "{model}", "--resume", "{session}", "--permission-mode", "bypassPermissions", "--output-format", "json"],
        "schema_args": ["--json-schema", "{schema_json}"],
        "skill_prefix": "/sdd-lite",
        "output_parser": {"type": "json_path", "reply": "result", "session_id": "session_id", "event_type": None, "event_detail": None},
        "quota": {"command": ["claude", "-p", "/usage"], "regex": r"^Current (?:session|week \(all models\)): (?P<used>\d+)% used", "reserve": 10, "timeout_seconds": 30},
    }
    nodes = [
        {"id": "claude-cheap", "cli": "claude", "model": "claude-cheap", "capability": 2, "cost": 0},
        {"id": "claude-medium", "cli": "claude", "model": "claude-medium", "capability": 3, "cost": 1},
        {"id": "claude-strong", "cli": "claude", "model": "claude-strong", "capability": 3, "cost": 2},
        {"id": "claude-top", "cli": "claude", "model": "claude-top", "capability": 4, "cost": 3},
    ]
    config = {
        "integration_branch": branch,
        "gate": gate,
        "stage_defaults": {"spec": 3, "plan": 3, "review": 3, "approver": 4, "code": 2, "retry": 3},
        "scoring_weights": {"quota_weight": 1.0, "cost_weight": 1.0, "overprovision_weight": 0.5},
        "clis": {"claude": cli},
        "nodes": nodes,
        "edges": {node["id"]: [] for node in nodes},
    }
    config.update(overrides)
    return config


def setup_project(tmp: pathlib.Path, delivery_sh: str, extra_env=None):
    origin = tmp / "origin.git"
    repo = tmp / "repo"
    run = tmp / "run"
    host_run = tmp / "host_run"
    fake_bin = tmp / "fake_bin"
    wrapper = tmp / "container_deliver.py"

    subprocess.run(["git", "init", "--bare", "-b", "main", str(origin)], check=True, capture_output=True)
    subprocess.run(["git", "clone", "-q", str(origin), str(repo)], check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "owner@example.com"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Owner"], cwd=repo, check=True)

    (repo / ".autopilot").mkdir()
    (repo / ".autopilot" / "autopilot.json").write_text(json.dumps(claude_config("main", "true")))
    (repo / ".autopilot" / "delivery.sh").write_text(delivery_sh)
    (repo / "README.md").write_text("project\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-m", "chore: setup"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "push", "-q", "-u", "origin", "main"], cwd=repo, check=True, capture_output=True)

    fake_bin.mkdir()
    fake_claude = fake_bin / "claude"
    fake_claude.write_text(FAKE_CLAUDE_SCRIPT)
    fake_claude.chmod(0o755)

    wrapper.write_text(CONTAINER_WRAPPER_SCRIPT)
    wrapper.chmod(0o755)

    env = {
        **os.environ,
        "SDD_RUN": str(run),
        "SDD_HOST_RUN": str(host_run),
        "SDD_DELIVER_CMD": f"python3 {wrapper}",
        "FAKE_BIN": str(fake_bin),
        "FAKE_PRIVATE_GIT": str(run / "private.git"),
        "FAKE_ORIGIN_URL": str(origin),
        "DELIVER_PY": str(DELIVER_PY),
    }
    if extra_env:
        env.update(extra_env)
    return origin, repo, run, host_run, env


class MappedReplacementTests(unittest.TestCase):
    def test_registered_seed_is_adopted_with_new_approval(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            origin, repo, run, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
            (repo / ".sdd-lite").mkdir()
            (repo / ".sdd-lite/project-context.md").write_text("# migrated context\n")
            git(repo, "add", ".sdd-lite/project-context.md")
            git(repo, "commit", "-qm", "migrated context")
            git(repo, "switch", "-q", "-c", "feature/001-old")
            old = repo / ".specs/features/001-old/feature.md"
            old.parent.mkdir(parents=True)
            old.write_text("# legacy\n")
            git(repo, "add", str(old.relative_to(repo)))
            git(repo, "commit", "-qm", "old")
            git(repo, "switch", "-q", "main")
            git(repo, "switch", "-q", "-c", "spec/003-new")
            spec = repo / ".sdd-lite/specs/003-new/spec.md"
            spec.parent.mkdir(parents=True)
            spec.write_text("# new\n\n**Status:** proposed\n\n**Original backlog ID:** 001-old\n")
            git(repo, "add", str(spec.relative_to(repo)))
            git(repo, "commit", "-qm", "seed")
            seed = git(repo, "rev-parse", "HEAD")
            git(repo, "switch", "-q", "main")
            context = repo / ".sdd-lite/project-context.md"
            context.parent.mkdir(parents=True, exist_ok=True)
            context.write_text("## Legacy replacement mappings\n\n| Original backlog ID | Replacement spec ID | Seed commit | Readiness |\n|---|---|---|---|\n" + f"| 001-old | 003-new | {seed} | pending |\n")
            git(repo, "add", str(context.relative_to(repo)))
            git(repo, "commit", "-qm", "register pending")
            pending = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-old"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(pending.returncode, 0, pending.stdout + pending.stderr)
            context.write_text(context.read_text().replace("| pending |", "| ready |"))
            git(repo, "add", str(context.relative_to(repo)))
            git(repo, "commit", "-qm", "register ready")
            git(repo, "push", "-q", str(origin), "main")
            run.mkdir(exist_ok=True)
            (run / "001.approval").write_text(seed)
            git(repo, "switch", "-q", "spec/003-new")
            (repo / "extra.txt").write_text("changed seed\n")
            git(repo, "add", "extra.txt")
            git(repo, "commit", "-qm", "change seed")
            git(repo, "switch", "-q", "main")
            rejected = subprocess.run(["sh", str(HOST_DELIVER), "001-old"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(rejected.returncode, 0, rejected.stdout + rejected.stderr)
            self.assertIn("head differs", rejected.stdout + rejected.stderr)
            self.assertFalse((run / "v2-001-old--003-new.owner").exists())
            git(repo, "update-ref", "refs/heads/spec/003-new", seed)
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-old"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((run / "v2-001-old--003-new.approval").exists())
            self.assertNotEqual((run / "v2-001-old--003-new.approval").read_text(), seed)
            self.assertTrue((run / "v2-001-old--003-new.delivered").exists())
            retry = subprocess.run(["sh", str(HOST_DELIVER), "001-old"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(retry.returncode, 0, retry.stdout + retry.stderr)
            self.assertIn("already delivered", retry.stdout)

    def test_mapped_per_item_records_original_only_after_verification(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            events = tmp / "hooks.log"
            delivery = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  test "$1" = 001-old && test "$2" = spec/003-new || return 1
  test -f .specs/features/001-old/pr.md || return 1
  git show "$3:.sdd-lite/specs/003-new/review.md" | cmp - .specs/features/001-old/review.md || return 1
  grep -F "$3" "$SDD_LITE_DELIVERY_SUMMARY" >/dev/null || return 1
  test "$(stat -c %a "$SDD_LITE_DELIVERY_SUMMARY")" = 400 || return 1
  printf '%s' "$SDD_LITE_DELIVERY_SUMMARY" > "{tmp}/per-item-summary-path"
  git checkout -q main
  git merge -q --no-ff "$2" -m "deliver original"
  git push -q origin main
  printf 'deliver:%s:%s\n' "$1" "$2" >> "{events}"
}}
verify_item() {{
  test "$1" = 001-old && test "$2" = spec/003-new || return 1
  test "$SDD_LITE_DELIVERY_SUMMARY" = "$(cat "{tmp}/per-item-summary-path")" || return 1
  test ! -e "{tmp}/run/v2-001-old--003-new.delivered" || return 1
  git merge-base --is-ancestor "$3" main || return 1
  printf 'verify:%s:%s\n' "$1" "$2" >> "{events}"
}}
"""
            origin, repo, run, _, env = setup_project(tmp, delivery)
            (repo / ".sdd-lite").mkdir()
            (repo / ".sdd-lite/project-context.md").write_text("# migrated context\n")
            git(repo, "add", ".sdd-lite/project-context.md")
            git(repo, "commit", "-qm", "migrated context")
            git(repo, "switch", "-q", "-c", "feature/001-old")
            legacy = repo / ".specs/features/001-old/feature.md"
            legacy.parent.mkdir(parents=True)
            legacy.write_text("# legacy\n")
            git(repo, "add", str(legacy.relative_to(repo)))
            git(repo, "commit", "-qm", "legacy")
            git(repo, "switch", "-q", "main")
            git(repo, "switch", "-q", "-c", "spec/003-new")
            spec = repo / ".sdd-lite/specs/003-new/spec.md"
            spec.parent.mkdir(parents=True)
            spec.write_text("# new\n\n**Status:** proposed\n\n**Original backlog ID:** 001-old\n")
            git(repo, "add", str(spec.relative_to(repo)))
            git(repo, "commit", "-qm", "seed")
            seed = git(repo, "rev-parse", "HEAD")
            git(repo, "switch", "-q", "main")
            context = repo / ".sdd-lite/project-context.md"
            context.write_text("## Legacy replacement mappings\n\n| Original backlog ID | Replacement spec ID | Seed commit | Readiness |\n|---|---|---|---|\n" + f"| 001-old | 003-new | {seed} | ready |\n")
            git(repo, "add", str(context.relative_to(repo)))
            git(repo, "commit", "-qm", "register")
            git(repo, "push", "-q", str(origin), "main")
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-old"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(events.read_text().splitlines(), ["deliver:001-old:spec/003-new", "verify:001-old:spec/003-new"])
            self.assertTrue((run / "v2-001-old--003-new.delivered").exists())
            self.assertFalse((run / "001.delivered").exists())
            self.assertIn("DELIVERED_AND_VERIFIED 001-old (spec/003-new)", result.stdout)
            self.assertFalse(pathlib.Path((tmp / "per-item-summary-path").read_text()).exists())

    def test_failed_batch_hook_does_not_mark_host_delivery(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            delivery = f'DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() {{ printf "%s" "$SDD_LITE_DELIVERY_SUMMARY" > "{tmp}/failed-summary-path"; return 1; }}\n'
            _, repo, run, _, env = setup_project(tmp, delivery)
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-a", "002-b:001-a"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((run / "001.private-ready").exists())
            self.assertTrue((run / "002.private-ready").exists())
            self.assertFalse((run / "001.delivered").exists())
            self.assertFalse((run / "002.delivered").exists())
            self.assertFalse(pathlib.Path((tmp / "failed-summary-path").read_text()).exists())

    def test_verified_integrated_legacy_completion_is_not_restarted(self):
        with tempfile.TemporaryDirectory() as td:
            origin, repo, run, _, env = setup_project(pathlib.Path(td), "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
            git(repo, "switch", "-q", "-c", "feature/001-old")
            folder = repo / ".specs/features/001-old"
            folder.mkdir(parents=True)
            (folder / "feature.md").write_text("# old\n")
            (folder / "review.md").write_text("# review\n\n**Status:** complete\n")
            git(repo, "add", ".specs")
            git(repo, "commit", "-qm", "reviewed legacy work")
            git(repo, "switch", "-q", "main")
            git(repo, "merge", "-q", "--no-ff", "feature/001-old", "-m", "integrate legacy")
            migrated = repo / ".sdd-lite/specs"
            migrated.mkdir(parents=True)
            (repo / ".specs/features/001-old").rename(migrated / "001-old")
            (repo / ".specs/features").rmdir()
            (repo / ".specs").rmdir()
            git(repo, "add", "-A")
            git(repo, "commit", "-qm", "migrate")
            git(repo, "push", "-q", str(origin), "main")
            run.mkdir()
            (run / "001.delivered").write_text(git(repo, "rev-parse", "HEAD"))
            result = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-old"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unregistered_retained_legacy_branch_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            _, repo, _, _, env = setup_project(pathlib.Path(td), "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
            git(repo, "switch", "-q", "-c", "feature/001-old")
            legacy = repo / ".specs/features/001-old/feature.md"
            legacy.parent.mkdir(parents=True)
            legacy.write_text("# old feature\n\n**Status:** approved\n")
            git(repo, "add", str(legacy.relative_to(repo)))
            git(repo, "commit", "-qm", "legacy intake")
            git(repo, "switch", "-q", "main")
            blocked = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-old"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
            clean = subprocess.run(["sh", str(HOST_DELIVER), "--check", "002-new"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)


class UnattendedReviewTests(unittest.TestCase):
    def test_review_policy_and_committed_summary(self):
        with tempfile.TemporaryDirectory() as td:
            _, repo, _, _, env = setup_project(pathlib.Path(td), "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
            (repo / ".sdd-lite").mkdir()
            (repo / ".sdd-lite/project-context.md").write_text("**Spec PR drafts:** enabled\n")
            git(repo, "add", ".sdd-lite/project-context.md")
            git(repo, "commit", "-qm", "enable manual drafts")
            git(repo, "push", "-q", "origin", "main")
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-summary"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            folder = ".sdd-lite/specs/001-summary"
            self.assertIn("**Status:** complete", git(repo, "show", f"spec/001-summary:{folder}/review.md"))
            self.assertNotEqual(subprocess.run(["git", "cat-file", "-e", f"spec/001-summary:{folder}/pr.md"], cwd=repo, capture_output=True).returncode, 0)


class HostBranchAgreementTests(unittest.TestCase):
    def test_mismatch_stops_before_preflight_or_container(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            hook_spy, git_spy, container_spy = tmp / "hook", tmp / "fetch", tmp / "container"
            delivery = f"""
DELIVERY_PACE=end-of-run
INTEGRATION_BRANCH=other
check_delivery() {{ touch "{hook_spy}"; }}
deliver_run() {{ touch "{hook_spy}"; }}
"""
            _, repo, _, _, env = setup_project(tmp, delivery)
            spy_bin = tmp / "spy-bin"
            spy_bin.mkdir()
            real_git = shutil.which("git")
            (spy_bin / "git").write_text(f'#!/bin/sh\nif [ "$1" = fetch ]; then touch "{git_spy}"; fi\nexec "{real_git}" "$@"\n')
            (spy_bin / "git").chmod(0o755)
            container = tmp / "container-spy.sh"
            container.write_text(f'#!/bin/sh\ntouch "{container_spy}"\nexit 0\n')
            container.chmod(0o755)
            env.update({"PATH": f"{spy_bin}:{env['PATH']}", "SDD_DELIVER_CMD": str(container)})
            rejected = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(rejected.returncode, 0, rejected.stdout + rejected.stderr)
            self.assertIn("integration branch", (rejected.stdout + rejected.stderr).lower())
            self.assertFalse(hook_spy.exists())
            self.assertFalse(git_spy.exists())
            self.assertFalse(container_spy.exists())
            hook_file = repo / ".autopilot/delivery.sh"
            hook_file.write_text(hook_file.read_text().replace("INTEGRATION_BRANCH=other", "INTEGRATION_BRANCH=main"))
            matched = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(matched.returncode, 0, matched.stdout + matched.stderr)
            self.assertTrue(hook_spy.exists())
            self.assertTrue(git_spy.exists())
            self.assertTrue(container_spy.exists())
            for spy in (hook_spy, git_spy, container_spy):
                spy.unlink()
            hook_file.write_text(hook_file.read_text().replace("INTEGRATION_BRANCH=main", "INTEGRATION_BRANCH=bad..name"))
            config_path = repo / ".autopilot/autopilot.json"
            config = json.loads(config_path.read_text())
            config["integration_branch"] = "bad..name"
            config_path.write_text(json.dumps(config))
            invalid = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn("integration branch", (invalid.stdout + invalid.stderr).lower())
            self.assertFalse(any(spy.exists() for spy in (hook_spy, git_spy, container_spy)))


class LocalReleaseDraftTests(unittest.TestCase):
    def test_first_success_creates_untracked_draft_and_handles_failures(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            origin, repo, run, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
            env["PATH"] = f"{env['FAKE_BIN']}:{env['PATH']}"
            # Configure origin -> private.git for direct local deliver.py run
            private = run / "private.git"
            run.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(private)], check=True)
            subprocess.run(["git", "remote", "set-url", "origin", str(private)], cwd=repo, check=True)
            subprocess.run(["git", "push", "-q", "-u", "origin", "main"], cwd=repo, check=True)
            public_before = subprocess.run(["git", "--git-dir", str(origin), "rev-parse", "refs/heads/main"], check=True, capture_output=True, text=True).stdout.strip()

            # Failed item creates no draft
            fail_env = {**env, "FAKE_BLOCK_ITEM": "001-first"}
            failed = subprocess.run(["python3", str(DELIVER_PY), "001-first"], cwd=repo, env=fail_env, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            draft = repo / ".sdd-lite/specs/release-main/pr.md"
            self.assertFalse(draft.exists())

            # First successful direct local run creates untracked draft without touching public integration
            ok = subprocess.run(["python3", str(DELIVER_PY), "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertTrue(draft.exists())
            content = draft.read_text()
            self.assertIn("001-first", content)
            self.assertIn("spec/001-first", content)
            self.assertIn("direct local delivery", content)
            status_out = subprocess.run(["git", "status", "--porcelain", "--", str(draft)], cwd=repo, check=True, capture_output=True, text=True).stdout
            self.assertTrue(status_out.startswith("?? "), status_out)
            public_after = subprocess.run(["git", "--git-dir", str(origin), "rev-parse", "refs/heads/main"], check=True, capture_output=True, text=True).stdout.strip()
            self.assertEqual(public_before, public_after)

            # Existing destination is refused without overwriting
            draft.write_text("existing-draft\n")
            collision = subprocess.run(["python3", str(DELIVER_PY), "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(collision.returncode, 0)
            self.assertEqual(draft.read_text(), "existing-draft\n")

            # Missing delivery evidence refuses without creating draft
            draft.unlink()
            check_missing = subprocess.run(
                ["python3", "-c", f"import importlib.util, sys; sys.path.insert(0, '{DELIVER_PY.parent}'); spec=importlib.util.spec_from_file_location('d', '{DELIVER_PY}'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); m.finalize_local_draft(['001-missing'])"],
                cwd=repo, env=env, capture_output=True, text=True,
            )
            self.assertNotEqual(check_missing.returncode, 0)
            self.assertFalse(draft.exists())

            # Host flags (--host-batch / --defer-integrate) never finalize a local draft
            host_call = subprocess.run(["python3", str(DELIVER_PY), "--host-batch", "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(host_call.returncode, 0, host_call.stdout + host_call.stderr)
            self.assertFalse(draft.exists())

    def test_owned_draft_park_restore_replace_and_conflicts(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            origin, repo, run, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
            env["PATH"] = f"{env['FAKE_BIN']}:{env['PATH']}"
            private = run / "private.git"
            run.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(private)], check=True)
            subprocess.run(["git", "remote", "set-url", "origin", str(private)], cwd=repo, check=True)
            subprocess.run(["git", "push", "-q", "-u", "origin", "main"], cwd=repo, check=True)

            # 1. Create owned draft on first local run
            ok1 = subprocess.run(["python3", str(DELIVER_PY), "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(ok1.returncode, 0, ok1.stdout + ok1.stderr)
            draft = repo / ".sdd-lite/specs/release-main/pr.md"
            first_bytes = draft.read_bytes()

            # 2. Standalone --check parks and restores untouched owned draft
            chk = subprocess.run(["python3", str(DELIVER_PY), "--check", "001-first", "002-second"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
            self.assertTrue(draft.exists())
            self.assertEqual(draft.read_bytes(), first_bytes)

            # 3. Failed second run restores the parked owned draft
            fail_env = {**env, "FAKE_BLOCK_ITEM": "002-second"}
            fail2 = subprocess.run(["python3", str(DELIVER_PY), "001-first", "002-second"], cwd=repo, env=fail_env, capture_output=True, text=True)
            self.assertNotEqual(fail2.returncode, 0)
            self.assertTrue(draft.exists())
            self.assertEqual(draft.read_bytes(), first_bytes)

            # 4. Mode switch: host-deliver.sh --check parks and restores the owned draft
            subprocess.run(["git", "remote", "set-url", "origin", str(origin)], cwd=repo, check=True)
            host_chk = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(host_chk.returncode, 0, host_chk.stdout + host_chk.stderr)
            self.assertTrue(draft.exists())
            self.assertEqual(draft.read_bytes(), first_bytes)

            # 5. Subsequent successful local run replaces untouched owned draft
            subprocess.run(["git", "remote", "set-url", "origin", str(private)], cwd=repo, check=True)
            ok2 = subprocess.run(["python3", str(DELIVER_PY), "001-first", "002-second"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(ok2.returncode, 0, ok2.stdout + ok2.stderr)
            self.assertTrue(draft.exists())
            second_bytes = draft.read_bytes()
            self.assertNotEqual(first_bytes, second_bytes)
            self.assertIn("002-second", second_bytes.decode("utf-8"))

            # 6. Interruption reconciliation: pending_sha256 matches dest -> still recognized and replaced
            git_dir = pathlib.Path(subprocess.run(["git", "rev-parse", "--git-path", "sdd-lite-release-draft/release-main"], cwd=repo, check=True, capture_output=True, text=True).stdout.strip())
            if not git_dir.is_absolute():
                git_dir = repo / git_dir
            receipt_file = git_dir / "receipt.json"
            receipt = json.loads(receipt_file.read_text())
            receipt["pending_sha256"] = receipt["sha256"]
            receipt["sha256"] = "0" * 64
            receipt_file.write_text(json.dumps(receipt))
            chk_reconcile = subprocess.run(["python3", str(DELIVER_PY), "--check", "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(chk_reconcile.returncode, 0, chk_reconcile.stdout + chk_reconcile.stderr)
            self.assertEqual(draft.read_bytes(), second_bytes)

            # 7. Edited draft is preserved and blocks dirty-tree check
            draft.write_text("user edited draft\n")
            edited = subprocess.run(["python3", str(DELIVER_PY), "--check", "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(edited.returncode, 0)
            self.assertEqual(draft.read_text(), "user edited draft\n")

            # 8. Tracked draft is preserved and blocks finalization
            subprocess.run(["git", "switch", "-q", "main"], cwd=repo, check=True)
            subprocess.run(["git", "merge", "-q", "--ff-only", "origin/main"], cwd=repo, check=True)
            subprocess.run(["git", "add", str(draft)], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "docs: track draft"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "push", "-q", "origin", "main"], cwd=repo, check=True)
            tracked = subprocess.run(["python3", str(DELIVER_PY), "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(tracked.returncode, 0)
            self.assertEqual(draft.read_text(), "user edited draft\n")


class ResumedDraftTests(unittest.TestCase):
    def test_resumed_draft_with_available_and_unavailable_proof(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            calls_log = tmp / "calls.log"
            delivery_sh = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  printf 'deliver:%s\\n' "$1" >> "{calls_log}"
}}
verify_item() {{
  printf 'verify:%s\\n' "$1" >> "{calls_log}"
}}
"""
            _, repo, _, _, env = setup_project(tmp, delivery_sh)
            # 1. Deliver 001-first
            r1 = subprocess.run(["sh", str(HOST_DELIVER), "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            draft = repo / ".sdd-lite/specs/release-main/pr.md"
            self.assertTrue(draft.exists())

            # 2. Resume with different explicit request (001-first 002-second) -> includes each once
            r2 = subprocess.run(["sh", str(HOST_DELIVER), "001-first", "002-second:001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            content2 = draft.read_text()
            self.assertEqual(content2.count("### 001-first"), 1)
            self.assertEqual(content2.count("### 002-second"), 1)
            self.assertEqual(calls_log.read_text().splitlines(), ["deliver:001-first", "verify:001-first", "deliver:002-second", "verify:002-second"])

            # 3. Explicit request for 002-second alone -> replaces draft with only 002-second
            r3 = subprocess.run(["sh", str(HOST_DELIVER), "002-second"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(r3.returncode, 0, r3.stdout + r3.stderr)
            content3 = draft.read_text()
            self.assertNotIn("### 001-first", content3)
            self.assertEqual(content3.count("### 002-second"), 1)

            # 4. Unavailable proof for 001-first -> suppresses draft without repeating hook or changing delivery marker
            git_dir = pathlib.Path(git(repo, "rev-parse", "--git-path", "sdd-lite-release-draft/release-main"))
            if not git_dir.is_absolute():
                git_dir = repo / git_dir
            (git_dir / "items" / "001-first.json").unlink()
            calls_before = calls_log.read_text()
            r4 = subprocess.run(["sh", str(HOST_DELIVER), "001-first", "002-second"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(r4.returncode, 0, r4.stdout + r4.stderr)
            self.assertIn("DRAFT_NOT_FINALIZED", r4.stdout + r4.stderr)
            self.assertEqual(calls_log.read_text(), calls_before)
            # Parked draft for 002-second was restored (not replaced)
            self.assertTrue(draft.exists())
            self.assertNotIn("### 001-first", draft.read_text())

    def test_end_of_run_resume_replaces_stale_draft(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            delivery_pr = """
DELIVERY_PACE=end-of-run
INTEGRATION_BRANCH=main
deliver_run() { :; }
"""
            _, repo, _, _, env = setup_project(tmp, delivery_pr)
            draft = repo / ".sdd-lite/specs/release-main/pr.md"
            r1 = subprocess.run(["sh", str(HOST_DELIVER), "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertTrue(draft.exists())

            # Resumed run with a different explicit request must replace the stale draft, not keep it
            r2 = subprocess.run(["sh", str(HOST_DELIVER), "002-second"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertNotIn("DRAFT_NOT_FINALIZED", r2.stdout + r2.stderr)
            content = draft.read_text()
            self.assertNotIn("### 001-first", content)
            self.assertEqual(content.count("### 002-second"), 1)


class HostEndOfRunDraftTests(unittest.TestCase):
    def test_full_batch_legacy_pr_partial_retry_and_failures(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            # 1. Partial batch then retry -> only full completion creates draft; legacy PR keeps origin/main untouched
            seen_pr = tmp / "seen_pr.txt"
            delivery_pr = f"""
DELIVERY_PACE=end-of-run
INTEGRATION_BRANCH=main
deliver_run() {{
  for item in $1; do
    test -f ".specs/features/$item/pr.md" || return 1
    test -f ".specs/features/$item/review.md" || return 1
    cat ".specs/features/$item/pr.md" >> "{seen_pr}"
  done
}}
"""
            origin, repo, _, _, env = setup_project(tmp / "b1", delivery_pr)
            public_before = git(repo, "rev-parse", "origin/main")
            partial_env = {**env, "FAKE_BLOCK_ITEM": "002-second"}
            partial = subprocess.run(["sh", str(HOST_DELIVER), "001-first", "002-second:001-first"], cwd=repo, env=partial_env, capture_output=True, text=True)
            self.assertNotEqual(partial.returncode, 0)
            draft = repo / ".sdd-lite/specs/release-main/pr.md"
            self.assertFalse(draft.exists())

            # Retry completes 002-second and finalizes consolidated draft with both items
            resumed = subprocess.run(["sh", str(HOST_DELIVER), "001-first", "002-second:001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(resumed.returncode, 0, resumed.stdout + resumed.stderr)
            self.assertTrue(draft.exists())
            content = draft.read_text()
            self.assertIn("001-first", content)
            self.assertIn("002-second", content)
            self.assertIn("deliver_run", content)
            self.assertIn("no separate verifier configured", content)
            self.assertEqual(git(repo, "rev-parse", "origin/main"), public_before)

            # 2. verify_run failure suppresses finalization
            delivery_vfail = """
DELIVERY_PACE=end-of-run
INTEGRATION_BRANCH=main
deliver_run() { :; }
verify_run() { return 1; }
"""
            _, repo2, _, _, env2 = setup_project(tmp / "b2", delivery_vfail)
            vfail = subprocess.run(["sh", str(HOST_DELIVER), "001-only"], cwd=repo2, env=env2, capture_output=True, text=True)
            self.assertNotEqual(vfail.returncode, 0)
            self.assertFalse((repo2 / ".sdd-lite/specs/release-main/pr.md").exists())


class HostPerItemDraftTests(unittest.TestCase):
    def test_exit_only_and_verifier_bound_sha_and_failures(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            # 1. Exit-only verifier + advancement of origin/main between verify_item and fetch_origin
            # Must NOT claim the later SHA as verified integration SHA.
            delivery_exit_only = """
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {
  git checkout -q main
  git merge -q --no-ff "$2" -m "merge $1"
  git push -q origin main
}
verify_item() {
  # Advance origin/main from another clone after verify_item succeeds (exit-only)
  true
}
"""
            origin, repo, _, _, env = setup_project(tmp / "c1", delivery_exit_only)
            # Advance origin/main inside verify_item by cloning to a side repo
            side = tmp / "side"
            subprocess.run(["git", "clone", "-q", str(origin), str(side)], check=True)
            subprocess.run(["git", "config", "user.email", "side@example.com"], cwd=side, check=True)
            subprocess.run(["git", "config", "user.name", "Side"], cwd=side, check=True)
            (side / "side.txt").write_text("unrelated\n")
            subprocess.run(["git", "add", "side.txt"], cwd=side, check=True)
            subprocess.run(["git", "commit", "-qm", "side advance"], cwd=side, check=True)
            subprocess.run(["git", "push", "-q", "origin", "main"], cwd=side, check=True)
            side_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=side, check=True, capture_output=True, text=True).stdout.strip()

            res = subprocess.run(["sh", str(HOST_DELIVER), "001-alpha"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            draft = repo / ".sdd-lite/specs/release-main/pr.md"
            self.assertTrue(draft.exists())
            content = draft.read_text()
            self.assertIn("deliver_item", content)
            self.assertIn("verify_item", content)
            self.assertNotIn(side_sha, content)
            self.assertNotIn("verified `refs/", content)

            # 2. Verifier-bound ref + SHA (squash/unchanged integration)
            delivery_bound = """
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {
  # Squash onto origin/main without changing branch ref or leave unchanged
  :
}
verify_item() {
  sha=$(git rev-parse HEAD)
  printf '{"ref":"refs/heads/main","sha":"%s","item":"%s","branch":"%s","head":"%s"}' "$sha" "$1" "$2" "$3" > "$SDD_LITE_VERIFIED_EVIDENCE"
}
"""
            _, repo2, _, _, env2 = setup_project(tmp / "c2", delivery_bound)
            res2 = subprocess.run(["sh", str(HOST_DELIVER), "001-beta"], cwd=repo2, env=env2, capture_output=True, text=True)
            self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
            draft2 = repo2 / ".sdd-lite/specs/release-main/pr.md"
            self.assertTrue(draft2.exists())
            self.assertIn("verified `refs/heads/main`", draft2.read_text())

            # 3. Failed verify_item suppresses finalization
            delivery_fail = """
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() { :; }
verify_item() { return 1; }
"""
            _, repo3, _, _, env3 = setup_project(tmp / "c3", delivery_fail)
            res3 = subprocess.run(["sh", str(HOST_DELIVER), "001-gamma"], cwd=repo3, env=env3, capture_output=True, text=True)
            self.assertNotEqual(res3.returncode, 0)
            self.assertFalse((repo3 / ".sdd-lite/specs/release-main/pr.md").exists())


class ReleaseNameTests(unittest.TestCase):
    def test_branch_validation_normalization_and_length(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            (repo / ".autopilot").mkdir()
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(claude_config("main", "true")))
            script = r"""
import importlib.util, sys
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('runner', sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
assert m.release_slug('release/v2.0') == 'release-v2.0'
assert m.release_slug('Topic/HELLO_world') == 'release-topic-hello_world'
assert len(m.release_slug('a' * 92)) == 100
for value in ('', 'bad..name', '-bad', '@{-1}', 'release/é', 'a' * 93):
    try:
        m.release_slug(value)
    except m.Stop:
        pass
    else:
        raise AssertionError('accepted invalid branch or slug: ' + repr(value))
"""
            result = subprocess.run(["python3", "-c", script, str(DELIVER_PY)], cwd=repo, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(claude_config("bad..name", "true")))
            run = repo / "run"
            invalid = subprocess.run(["python3", str(DELIVER_PY), "--check", "001-test"], cwd=repo, env={**os.environ, "SDD_RUN": str(run)}, capture_output=True, text=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn("valid Git branch", invalid.stderr)
            self.assertFalse(run.exists())


class LegacyProjectionTests(unittest.TestCase):
    def test_concurrent_contender_and_stale_lock_recovery(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            ready = tmp / "hook-ready"
            delivery = f"""
DELIVERY_PACE=end-of-run
INTEGRATION_BRANCH=main
deliver_run() {{
  test -f .specs/features/001-test/pr.md || return 1
  touch "{ready}"
  while :; do sleep 1; done
}}
"""
            _, repo, _, _, env = setup_project(tmp, delivery)
            proc = subprocess.Popen(["sh", str(HOST_DELIVER), "001-test"], cwd=repo, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
            try:
                deadline = time.monotonic() + 30
                while not ready.exists() and proc.poll() is None and time.monotonic() < deadline:
                    time.sleep(.1)
                self.assertTrue(ready.exists(), "delivery hook did not start")
                projected = repo / ".specs/features/001-test/review.md"
                original = projected.read_bytes()
                other = {**env, "SDD_HOST_RUN": str(tmp / "other-host-log")}
                contender = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=other, capture_output=True, text=True)
                self.assertNotEqual(contender.returncode, 0)
                self.assertIn("another host delivery run", contender.stderr)
                self.assertEqual(projected.read_bytes(), original)
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait(timeout=10)
                stale = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=other, capture_output=True, text=True)
                self.assertNotEqual(stale.returncode, 0)
                self.assertIn("stopped", stale.stderr)
                state = pathlib.Path("/tmp") / ("sdd-lite-checkout-" + hashlib.sha256(str(repo.resolve()).encode()).hexdigest()[:12])
                (state / "lock.d/owner").unlink()
                (state / "lock.d").rmdir()
                recovered = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=other, capture_output=True, text=True)
                self.assertEqual(recovered.returncode, 0, recovered.stdout + recovered.stderr)
                self.assertFalse((repo / ".specs").exists())
                self.assertFalse((state / "projections.json").exists())
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait(timeout=10)
                proc.communicate(timeout=10)

    def test_verifier_exit_cleans_owned_inputs(self):
        with tempfile.TemporaryDirectory() as td:
            _, repo, run, _, env = setup_project(pathlib.Path(td), "DELIVERY_PACE=per-feature\nINTEGRATION_BRANCH=main\ndeliver_item() { :; }\nverify_item() { test -f .specs/features/$1/review.md || return 1; exit 0; }\n")
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-test"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse((repo / ".specs").exists())
            self.assertFalse((run / "001.delivered").exists())

    def test_edited_projection_is_preserved_with_journal(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            delivery = "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { printf edited > .specs/features/001-test/pr.md; }\n"
            _, repo, _, _, env = setup_project(tmp, delivery)
            state = pathlib.Path("/tmp") / ("sdd-lite-checkout-" + hashlib.sha256(str(repo.resolve()).encode()).hexdigest()[:12])
            try:
                result = subprocess.run(["sh", str(HOST_DELIVER), "001-test"], cwd=repo, env=env, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual((repo / ".specs/features/001-test/pr.md").read_text(), "edited")
                self.assertTrue((state / "projections.json").exists())
                retry = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=env, capture_output=True, text=True)
                self.assertNotEqual(retry.returncode, 0)
                self.assertEqual((repo / ".specs/features/001-test/pr.md").read_text(), "edited")
            finally:
                shutil.rmtree(state, ignore_errors=True)

    def test_unrelated_legacy_root_is_never_removed(self):
        with tempfile.TemporaryDirectory() as td:
            _, repo, _, _, env = setup_project(pathlib.Path(td), "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
            (repo / ".sdd-lite").mkdir()
            (repo / ".specs").mkdir()
            sentinel = repo / ".specs/unrelated"
            sentinel.write_text("keep")
            result = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(sentinel.read_text(), "keep")

    def test_hook_can_read_legacy_inputs_across_guarded_helper(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            seen = tmp / "seen.txt"
            delivery = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  test -f .specs/features/$1/pr.md && test -f .specs/features/$1/review.md || return 1
  cat .specs/features/$1/pr.md .specs/features/$1/review.md > "{seen}"
  git add -A || return 1
  test -z "$(git diff --cached --name-only -- .specs)" || return 1
  if python3 "$DELIVER_PY" --check "$1" > "{tmp}/direct-guard" 2>&1; then return 1; fi
  grep -q "Layout collision" "{tmp}/direct-guard" || return 1
  run_deliver --ready-info "$1" >/dev/null || return 1
  test -f .specs/features/$1/pr.md && test -f .specs/features/$1/review.md || return 1
  git checkout -q main
  git merge -q --no-ff "$2" -m delivered
  git push -q origin main
}}
verify_item() {{ test -f .specs/features/$1/review.md; }}
"""
            _, repo, _, _, env = setup_project(tmp, delivery)
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-test"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("**Status:** complete", seen.read_text())
            self.assertFalse((repo / ".specs").exists())


class DeliverySummaryTests(unittest.TestCase):
    def test_ordered_committed_summary_is_temporary_hook_input(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            captured = tmp / "summary.md"
            path_log = tmp / "path.txt"
            delivery = f"""
DELIVERY_PACE=end-of-run
INTEGRATION_BRANCH=main
deliver_run() {{
  test "$1" = "001-first 002-second" && test "$2" = "spec/002-second" || return 1
  case "$SDD_LITE_DELIVERY_SUMMARY" in /*) ;; *) return 1 ;; esac
  test -f "$SDD_LITE_DELIVERY_SUMMARY" || return 1
  cp "$SDD_LITE_DELIVERY_SUMMARY" "{captured}"
  printf '%s' "$SDD_LITE_DELIVERY_SUMMARY" > "{path_log}"
}}
"""
            _, repo, _, _, env = setup_project(tmp, delivery)
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-first", "002-second:001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            summary = captured.read_text()
            self.assertLess(summary.index("001-first"), summary.index("002-second"))
            for item in ("001-first", "002-second"):
                head = git(repo, "rev-parse", f"spec/{item}")
                self.assertIn(head, summary)
                self.assertIn(git(repo, "show", f"{head}:.sdd-lite/specs/{item}/review.md"), summary)
            self.assertFalse(pathlib.Path(path_log.read_text()).exists())
            git(repo, "switch", "-q", "spec/001-first")
            (repo / "late-change.txt").write_text("changed after Review\n")
            git(repo, "add", "late-change.txt")
            git(repo, "commit", "-qm", "change after review")
            rejected = subprocess.run(["python3", str(tmp / "container_deliver.py"), "--delivery-summary", "001-first"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(rejected.returncode, 0, rejected.stdout + rejected.stderr)
            self.assertIn("advanced after Review", rejected.stdout + rejected.stderr)


class DeliverySimulationTests(unittest.TestCase):
    def test_per_feature_non_hosted(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            prod = tmp / "prod"
            order_log = tmp / "order.log"
            delivery_sh = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  item="$1"; branch="$2"; head="$3"
  git checkout -q main
  git merge -q --no-ff "$branch" -m "merge $item"
  git push -q origin main
  sha=$(git rev-parse HEAD)
  mkdir -p "{prod}/releases/$sha"
  cp -r app "{prod}/releases/$sha/app"
  ln -sfn "{prod}/releases/$sha" "{prod}/current"
  printf 'deliver:%s\\n' "$item" >> "{order_log}"
}}
verify_item() {{
  item="$1"
  test -f "{prod}/current/app/$item.txt"
  printf 'verify:%s\\n' "$item" >> "{order_log}"
}}
"""
            _, repo, _, _, env = setup_project(tmp, delivery_sh)
            res = subprocess.run(
                ["sh", str(HOST_DELIVER), "001-alpha", "002-beta:001-alpha"],
                cwd=repo, env=env, capture_output=True, text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(
                order_log.read_text().splitlines(),
                ["deliver:001-alpha", "verify:001-alpha", "deliver:002-beta", "verify:002-beta"],
            )
            beta_text = (prod / "current" / "app" / "002-beta.txt").read_text()
            self.assertIn("prior=001-alpha.txt", beta_text)
            self.assertEqual(
                subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=repo, capture_output=True, text=True).stdout.strip(),
                "?? .sdd-lite/specs/release-main/pr.md",
            )

    def test_failure_rollback_and_stop(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            prod = tmp / "prod"
            events_log = tmp / "events.log"
            delivery_sh = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  item="$1"; branch="$2"
  if [ -L "{prod}/current" ]; then
    readlink "{prod}/current" > "{tmp}/prev_release"
  fi
  git checkout -q main
  git merge -q --no-ff "$branch" -m "merge $item"
  git push -q origin main
  sha=$(git rev-parse HEAD)
  mkdir -p "{prod}/releases/$sha"
  cp -r app "{prod}/releases/$sha/app"
  ln -sfn "{prod}/releases/$sha" "{prod}/current"
  printf 'deliver:%s\\n' "$item" >> "{events_log}"
}}
verify_item() {{
  item="$1"
  printf 'verify:%s\\n' "$item" >> "{events_log}"
  if [ "$item" = "003-broken" ]; then
    return 1
  fi
}}
on_failure() {{
  item="$1"; stage="$3"
  printf 'rollback:%s:%s\\n' "$item" "$stage" >> "{events_log}"
  if [ -f "{tmp}/prev_release" ]; then
    ln -sfn "$(cat "{tmp}/prev_release")" "{prod}/current"
  fi
}}
"""
            _, repo, run, _, env = setup_project(tmp, delivery_sh)
            res = subprocess.run(
                ["sh", str(HOST_DELIVER), "002-beta", "003-broken", "004-after"],
                cwd=repo, env=env, capture_output=True, text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertEqual(
                events_log.read_text().splitlines(),
                ["deliver:002-beta", "verify:002-beta", "deliver:003-broken", "verify:003-broken", "rollback:003-broken:verify"],
            )
            self.assertTrue((prod / "current" / "app" / "002-beta.txt").exists())
            self.assertFalse((prod / "current" / "app" / "003-broken.txt").exists())
            self.assertFalse((run / "003.delivered").exists())
            self.assertFalse((run / "004.delivered").exists())

    def test_per_feature_http_squash(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            serve_dir = tmp / "www"
            serve_dir.mkdir()
            (serve_dir / "status.txt").write_text("boot")

            handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(serve_dir))
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                delivery_sh = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  item="$1"; branch="$2"
  git checkout -q main
  git merge -q --squash "$branch"
  git commit -qm "squash: $item"
  git push -q origin main
  cp -r app/* "{serve_dir}/"
}}
verify_item() {{
  item="$1"
  python3 -c "import urllib.request; data = urllib.request.urlopen('http://127.0.0.1:{port}/$item.txt').read().decode(); assert 'item=$item' in data"
}}
"""
                _, repo, _, _, env = setup_project(tmp, delivery_sh)
                res = subprocess.run(
                    ["sh", str(HOST_DELIVER), "001-web", "002-web:001-web"],
                    cwd=repo, env=env, capture_output=True, text=True,
                )
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                body = urllib.request.urlopen(f"http://127.0.0.1:{port}/002-web.txt").read().decode()
                self.assertIn("prior=001-web.txt", body)
            finally:
                server.shutdown()
                server.server_close()

    def test_end_of_run_batch(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            batch_log = tmp / "batch.log"
            delivery_sh = f"""
DELIVERY_PACE=end-of-run
INTEGRATION_BRANCH=main
deliver_run() {{
  printf '%s|%s\\n' "$1" "$2" >> "{batch_log}"
}}
"""
            _, repo, _, _, env = setup_project(tmp, delivery_sh, {"FAKE_BLOCK_ITEM": "001-first"})
            # Run 1: 001-first is blocked, 002-second succeeds -> partial batch still calls deliver_run, exits non-zero
            r1 = subprocess.run(
                ["sh", str(HOST_DELIVER), "001-first", "002-second"],
                cwd=repo, env=env, capture_output=True, text=True,
            )
            self.assertNotEqual(r1.returncode, 0)
            self.assertEqual(batch_log.read_text().splitlines(), ["002-second|spec/002-second"])

            # Run 2: unblock 001-first; it resumes on top of 002-second, so --delivered-list puts 001-first last
            env2 = {k: v for k, v in env.items() if k != "FAKE_BLOCK_ITEM"}
            r2 = subprocess.run(
                ["sh", str(HOST_DELIVER), "001-first", "002-second"],
                cwd=repo, env=env2, capture_output=True, text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertFalse((repo / ".specs").exists())
            self.assertTrue((repo / ".sdd-lite/specs/001-first/spec.md").exists())
            self.assertEqual(
                batch_log.read_text().splitlines(),
                ["002-second|spec/002-second", "002-second 001-first|spec/001-first"],
            )

    def test_credential_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            env_dump = tmp / "agent_env.json"
            host_seen = tmp / "host_secret.txt"
            delivery_sh = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  printf 'deliver=%s\\n' "${{PROD_DEPLOY_SECRET:-}}" >> "{host_seen}"
}}
verify_item() {{
  printf 'verify=%s\\n' "${{PROD_DEPLOY_SECRET:-}}" >> "{host_seen}"
}}
"""
            _, repo, _, _, env = setup_project(
                tmp, delivery_sh,
                {"PROD_DEPLOY_SECRET": "super-secret-prod-token", "FAKE_ENV_DUMP": str(env_dump)},
            )
            res = subprocess.run(
                ["sh", str(HOST_DELIVER), "001-sec"],
                cwd=repo, env=env, capture_output=True, text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(host_seen.read_text().splitlines(), ["deliver=super-secret-prod-token", "verify=super-secret-prod-token"])
            agent_env = json.loads(env_dump.read_text())
            self.assertNotIn("PROD_DEPLOY_SECRET", agent_env)

    def test_delivery_script_tamper_detection(self):
        for tamper_exit in ("0", "1"):
            with self.subTest(tamper_exit=tamper_exit), tempfile.TemporaryDirectory() as td:
                tmp = pathlib.Path(td)
                hook_called = tmp / "hook_called"
                delivery_sh = f"""
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() {{
  touch "{hook_called}"
}}
verify_item() {{
  touch "{hook_called}"
}}
"""
                _, repo, _, _, env = setup_project(
                    tmp, delivery_sh,
                    {"FAKE_TAMPER_DELIVERY": "1", "FAKE_TAMPER_EXIT": tamper_exit},
                )
                res = subprocess.run(
                    ["sh", str(HOST_DELIVER), "001-tamper"],
                    cwd=repo, env=env, capture_output=True, text=True,
                )
                self.assertNotEqual(res.returncode, 0)
                self.assertFalse(hook_called.exists())
                self.assertIn("changed during container execution", res.stdout + res.stderr)

    def test_check_follows_main_pushed_after_first_check(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            delivery_sh = "DELIVERY_PACE=per-feature\nINTEGRATION_BRANCH=main\n"
            _, repo, run, _, env = setup_project(tmp, delivery_sh)
            first = run_check(env, repo)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)

            (repo / "CHANGELOG.md").write_text("main advances\n")
            git(repo, "add", "CHANGELOG.md")
            git(repo, "commit", "-q", "-m", "docs: advance main")
            git(repo, "push", "-q", "origin", "main")

            second = run_check(env, repo)
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
            private_main = git(repo, "--git-dir", str(run / "private.git"), "rev-parse", "refs/heads/main")
            self.assertEqual(private_main, git(repo, "rev-parse", "main"))

    def test_check_diverged_private_delivery_keeps_private_main(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            delivery_sh = "DELIVERY_PACE=per-feature\nINTEGRATION_BRANCH=main\n"
            _, repo, run, _, env = setup_project(tmp, delivery_sh)
            private = str(run / "private.git")
            first = run_check(env, repo)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)

            # A delivery that lives only in the private origin, not in main.
            git(repo, "switch", "-q", "-c", "spec/001-a")
            (repo / "delivered.txt").write_text("delivery\n")
            git(repo, "add", "delivered.txt")
            git(repo, "commit", "-q", "-m", "feat(001-a): deliver")
            git(repo, "switch", "-q", "main")
            git(repo, "--git-dir", private, "fetch", "-q", str(repo), "spec/001-a:refs/heads/main")
            private_before = git(repo, "--git-dir", private, "rev-parse", "refs/heads/main")

            # main advances on its own and is pushed, so it no longer contains the private delivery.
            (repo / "CHANGELOG.md").write_text("main advances\n")
            git(repo, "add", "CHANGELOG.md")
            git(repo, "commit", "-q", "-m", "docs: advance main")
            git(repo, "push", "-q", "origin", "main")

            res = run_check(env, repo)
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("diverged", res.stdout + res.stderr)
            self.assertEqual(git(repo, "--git-dir", private, "rev-parse", "refs/heads/main"), private_before)


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def run_check(env, repo):
    return subprocess.run(
        [*shlex.split(env["SDD_DELIVER_CMD"]), "--check", "001-a"],
        cwd=repo, env=env, capture_output=True, text=True,
    )




class UnifiedAuthorApprovalTests(unittest.TestCase):
    def test_fake_author_writes_only_proposed_unified_artifacts(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            subprocess.run(["git", "init", "-q", "-b", "spec/001-test"], cwd=repo, check=True)
            fake = repo / "fake.py"
            fake.write_text(FAKE_CLAUDE_SCRIPT)
            result = subprocess.run(["python3", str(fake), "-p", "spec 001 then plan 001"], cwd=repo, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            folder = repo / ".sdd-lite/specs/001-test"
            for stage in ("spec", "plan"):
                self.assertIn("**Status:** proposed", (folder / f"{stage}.md").read_text())
            self.assertFalse((repo / ".specs").exists())

    def test_approval_is_independent_and_snapshot_rejects_edits(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            (repo / ".autopilot").mkdir()
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(claude_config("main", "true")))
            script = r"""
import importlib.util, pathlib, sys
from unittest.mock import patch
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('runner', __import__('sys').argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
folder = pathlib.Path('.sdd-lite/specs/001-test'); folder.mkdir(parents=True)
run = pathlib.Path('run'); run.mkdir(); m.RUN = run
seen = []
def call(label, prompt, totals, tier, schema=None, avoid=None, **kwargs):
    seen.append((label, prompt, avoid))
    if schema:
        assert avoid == {'author-model'}
        for stage in ('spec', 'plan'):
            assert '**Status:** proposed' in (folder / (stage + '.md')).read_text()
        return {'decision':'approve', 'reason':'', 'mechanical':False}, 'reviewer-model'
    for stage in ('spec', 'plan'):
        (folder / (stage + '.md')).write_text('**Status:** proposed\n')
    return None, 'author-model'
def git(*args):
    if args[:2] == ('branch', '--show-current'): return 'spec/001-test'
    if args[:2] == ('rev-parse', 'HEAD'): return 'head'
    if args[0] == 'show': return '**Status:** approved'
    return ''
with patch.object(m, 'call', call), patch.object(m, 'git', git), patch.object(m, 'commit'), patch.object(m, 'log'):
    m.plan('001-test', folder, '', {})
    assert all('**Status:** approved' in (folder / (stage + '.md')).read_text() for stage in ('spec','plan'))
    m.verify_approved_snapshot(folder, 'head')
    (folder / 'spec.md').write_text('changed')
    try: m.verify_approved_snapshot(folder, 'head')
    except m.Stop as error: assert 'snapshot changed' in str(error)
    else: raise AssertionError('changed snapshot accepted')
    assert not pathlib.Path('.specs').exists()
"""
            result = subprocess.run(["python3", "-c", script, str(DELIVER_PY)], cwd=repo, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_plan_accepts_any_unapproved_status_and_rejects_self_approval(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            (repo / ".autopilot").mkdir()
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(claude_config("main", "true")))
            script = r"""
import importlib.util, pathlib, sys
from unittest.mock import patch
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('runner', __import__('sys').argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
folder = pathlib.Path('.sdd-lite/specs/001-test'); folder.mkdir(parents=True)
run = pathlib.Path('run'); run.mkdir(); m.RUN = run
def call_open(label, prompt, totals, tier, schema=None, avoid=None, **kwargs):
    if schema:
        return {'decision': 'approve', 'reason': '', 'mechanical': False}, 'reviewer-model'
    (folder / 'spec.md').write_text('# SPEC\n\n**ID:** 001-test · **Status:** draft · **Date:** 2026-12-19\n')
    (folder / 'plan.md').write_text('# PLAN\n\n**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** open\n')
    return None, 'author-model'
def call_self_approved(label, prompt, totals, tier, schema=None, avoid=None, **kwargs):
    (folder / 'spec.md').write_text('# SPEC\n\n**Status:** proposed\n')
    (folder / 'plan.md').write_text('# PLAN\n\n**Status:** approved\n')
    return None, 'author-model'
def git(*args):
    if args[:2] == ('branch', '--show-current'): return 'spec/001-test'
    if args[:2] == ('rev-parse', 'HEAD'): return 'head'
    return ''
with patch.object(m, 'call', call_open), patch.object(m, 'git', git), patch.object(m, 'commit'), patch.object(m, 'log'):
    m.plan('001-test', folder, '', {})
    assert '**Status:** approved' in (folder / 'spec.md').read_text()
    assert '**Status:** approved' in (folder / 'plan.md').read_text()
with patch.object(m, 'call', call_self_approved), patch.object(m, 'git', git), patch.object(m, 'commit'), patch.object(m, 'log'):
    try:
        m.plan('001-test', folder, '', {})
    except m.Stop as error:
        assert 'self-approve' in str(error)
    else:
        raise AssertionError('self-approved plan was accepted')
"""
            result = subprocess.run(["python3", "-c", script, str(DELIVER_PY)], cwd=repo, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

class MigrationEntryGuardTests(unittest.TestCase):
    def test_rejected_layouts_stop_before_side_effects(self):
        for layout in ("legacy", "marker", "dual"):
            for command in ("host", "python", "is-delivered", "ready-info", "mark-delivered", "delivered-list"):
                with self.subTest(layout=layout, command=command), tempfile.TemporaryDirectory() as temp:
                    repo = pathlib.Path(temp)
                    if layout in ("legacy", "dual"):
                        (repo / ".specs").mkdir()
                    if layout == "dual":
                        (repo / ".sdd-lite").mkdir()
                    if layout == "marker":
                        (repo / ".sdd-lite-migration.json").write_text("{}")
                    (repo / ".autopilot").mkdir()
                    (repo / ".autopilot/autopilot.json").write_text("invalid config")
                    (repo / ".autopilot/delivery.sh").write_text("touch hook-ran\n")
                    bin_dir = repo / "bin"
                    bin_dir.mkdir()
                    spy = bin_dir / "git"
                    spy.write_text("#!/bin/sh\ntouch git-ran\nexit 99\n")
                    spy.chmod(0o755)
                    env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"],
                               SDD_RUN=str(repo / "run"), SDD_HOST_RUN=str(repo / "host-run"))
                    args = (["sh", str(HOST_DELIVER), "001-x"] if command == "host" else
                            ["python3", str(DELIVER_PY), *({"python": ["001-x"], "is-delivered": ["--is-delivered", "001-x"], "ready-info": ["--ready-info", "001-x"], "mark-delivered": ["--mark-delivered", "001-x", "abc"], "delivered-list": ["--delivered-list"]}[command])])
                    result = subprocess.run(args, cwd=repo, env=env, capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    message = result.stdout + result.stderr
                    self.assertIn("collision" if layout == "dual" else "init", message.lower())
                    self.assertFalse((repo / "host-run").exists())
                    self.assertFalse((repo / "run").exists())
                    self.assertFalse((repo / "git-ran").exists())
                    self.assertFalse((repo / "hook-ran").exists())

BOOTSTRAP_ITEM = "021-unify-feature-and-spec"
BOOTSTRAP_BRANCH = f"feature/{BOOTSTRAP_ITEM}"
BOOTSTRAP_HOOK = """DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=release/v2.0
deliver_item() { :; }
verify_item() { :; }
"""


def run_git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def build_v1_checkpoint(tmp: pathlib.Path, migrate_origin=True):
    """Seed the real v1 019-style release bootstrap evidence for 021: reviewed branch, integrated marker,
    host logbook lines, private history, and a committed Init migration on local and public release."""
    _, repo, run, host_run, env = setup_project(tmp, BOOTSTRAP_HOOK)
    run.mkdir(exist_ok=True)
    host_run.mkdir(exist_ok=True)
    config_path = repo / ".autopilot" / "autopilot.json"
    config = json.loads(config_path.read_text())
    config["integration_branch"] = "release/v2.0"
    config_path.write_text(json.dumps(config))
    run_git(repo, "commit", "-qam", "chore: release configuration")
    run_git(repo, "push", "-q", "origin", "main")

    feature_dir = repo / ".specs" / "features" / BOOTSTRAP_ITEM
    run_git(repo, "checkout", "-q", "-b", BOOTSTRAP_BRANCH, "main")
    feature_dir.mkdir(parents=True)
    (feature_dir / "feature.md").write_text("# FEATURE\n\n**Status:** approved\n")
    (feature_dir / "review.md").write_text("# REVIEW\n\n**Status:** complete\n")
    run_git(repo, "add", ".specs")
    run_git(repo, "commit", "-qm", "feat(T021-21): v1 feature")
    reviewed = run_git(repo, "rev-parse", "HEAD")

    run_git(repo, "checkout", "-q", "-b", "release/v2.0", "main")
    run_git(repo, "merge", "-q", "--no-ff", "-m", "merge(021): integrate", BOOTSTRAP_BRANCH)
    marked = run_git(repo, "rev-parse", "HEAD")
    if not migrate_origin:
        run_git(repo, "push", "-q", "origin", "release/v2.0")

    migrated = repo / ".sdd-lite" / "specs" / BOOTSTRAP_ITEM
    migrated.mkdir(parents=True)
    for name in ("feature.md", "review.md"):
        (migrated / name).write_bytes((feature_dir / name).read_bytes())
    (repo / ".sdd-lite" / "project-context.md").write_text("# Project context\n")
    run_git(repo, "rm", "-r", "-q", ".specs")
    run_git(repo, "add", ".sdd-lite")
    run_git(repo, "commit", "-qm", "chore(init): migrate .specs to .sdd-lite")
    if migrate_origin:
        run_git(repo, "push", "-q", "origin", "release/v2.0")

    private = run / "private.git"
    run_git(repo, "init", "-q", "--bare", "-b", "release/v2.0", str(private))
    run_git(repo, "push", "-q", str(private), "release/v2.0:refs/heads/release/v2.0")
    (run / "021.delivered").write_text(marked)
    (host_run / "logbook.md").write_text(
        f"- 10:00:00 DELIVERED_AND_VERIFIED {BOOTSTRAP_ITEM} ({BOOTSTRAP_BRANCH})\n"
        f"- 10:00:01 BOOTSTRAP_PAUSE after {BOOTSTRAP_ITEM}: Update installed /skill to release/v2.0.\n"
    )
    return {"repo": repo, "run": run, "host_run": host_run, "env": env, "marked": marked, "reviewed": reviewed, "item": BOOTSTRAP_ITEM}


class BootstrapCheckpointTests(unittest.TestCase):
    def host(self, ctx, *args):
        return subprocess.run(["sh", str(HOST_DELIVER), *args], cwd=ctx["repo"], env=ctx["env"], capture_output=True, text=True)

    def direct(self, ctx, *args):
        return subprocess.run(["python3", str(DELIVER_PY), *args], cwd=ctx["repo"], env=ctx["env"], capture_output=True, text=True)

    def test_normal_and_direct_entry_skip_021_and_select_022(self):
        with tempfile.TemporaryDirectory() as td:
            ctx = build_v1_checkpoint(pathlib.Path(td))
            imported = self.host(ctx, "--bootstrap-import")
            self.assertEqual(imported.returncode, 0, imported.stdout + imported.stderr)
            self.assertIn("imported verified v1 delivery", imported.stdout)
            record = json.loads((ctx["run"] / "021.bootstrap").read_text())
            self.assertEqual((record["marked"], record["reviewed"]), (ctx["marked"], ctx["reviewed"]))
            self.assertNotEqual(ctx["marked"], ctx["reviewed"])

            again = self.host(ctx, "--bootstrap-import")
            self.assertEqual(again.returncode, 0, again.stdout + again.stderr)

            self.assertEqual(self.direct(ctx, "--is-delivered", ctx["item"]).returncode, 0)
            self.assertNotEqual(self.direct(ctx, "--is-delivered", "022-next").returncode, 0)

            explicit = self.host(ctx, ctx["item"])
            self.assertEqual(explicit.returncode, 0, explicit.stdout + explicit.stderr)
            self.assertNotIn("was not imported", explicit.stdout + explicit.stderr)
            self.assertIn(f"{ctx['item']}: already delivered", (ctx["host_run"] / "logbook.md").read_text())

            dependent = self.host(ctx, f"022-next:{ctx['item']}")
            output = dependent.stdout + dependent.stderr
            self.assertEqual(dependent.returncode, 0, output)
            self.assertIn("022-next: start", output)
            self.assertNotIn("missing dependency", output)

            direct = self.direct(ctx, "--check", f"022-next:{ctx['item']}")
            self.assertNotIn("--bootstrap-import", direct.stdout + direct.stderr)

    def test_direct_entry_without_imported_checkpoint_stops_with_guidance(self):
        with tempfile.TemporaryDirectory() as td:
            ctx = build_v1_checkpoint(pathlib.Path(td))
            direct = self.direct(ctx, "--check", f"022-next:{ctx['item']}")
            message = direct.stdout + direct.stderr
            self.assertNotEqual(direct.returncode, 0)
            self.assertIn("--bootstrap-import", message)
            self.assertFalse((ctx["run"] / "021.bootstrap").exists())

    def test_missing_contradictory_or_unmigrated_proof_and_pre_init_stop(self):
        def drop_delivered_line(ctx):
            log = ctx["host_run"] / "logbook.md"
            log.write_text("".join(line for line in log.read_text().splitlines(True) if "DELIVERED_AND_VERIFIED" not in line))

        def contradictory_branch(ctx):
            log = ctx["host_run"] / "logbook.md"
            log.write_text(log.read_text().replace(f"({BOOTSTRAP_BRANCH})", "(feature/other)"))

        def missing_marker(ctx):
            (ctx["run"] / "021.delivered").unlink()

        def marker_outside_private_history(ctx):
            run_git(ctx["repo"], "checkout", "-q", "-b", "side", "main")
            run_git(ctx["repo"], "commit", "-q", "--allow-empty", "-m", "side work")
            side = run_git(ctx["repo"], "rev-parse", "HEAD")
            run_git(ctx["repo"], "checkout", "-q", "release/v2.0")
            (ctx["run"] / "021.delivered").write_text(side)

        def pre_init_legacy_root(ctx):
            # A v1 checkout before Init: the pre-migration commit has .specs and no .sdd-lite.
            run_git(ctx["repo"], "checkout", "-q", "--detach", ctx["marked"])

        cases = {
            "missing host line": (drop_delivered_line, {}, "DELIVERED_AND_VERIFIED"),
            "contradictory branch": (contradictory_branch, {}, "DELIVERED_AND_VERIFIED"),
            "missing marker": (missing_marker, {}, "marker"),
            "marker outside private history": (marker_outside_private_history, {}, "private"),
            "public release without migration": (lambda ctx: None, {"migrate_origin": False}, "Init migration"),
            "pre-Init legacy root": (pre_init_legacy_root, {}, "init"),
        }
        for label, (mutate, options, expected) in cases.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as td:
                ctx = build_v1_checkpoint(pathlib.Path(td), **options)
                mutate(ctx)
                rejected = self.host(ctx, "--bootstrap-import")
                message = rejected.stdout + rejected.stderr
                self.assertNotEqual(rejected.returncode, 0, message)
                self.assertIn(expected, message)
                self.assertFalse((ctx["run"] / "021.bootstrap").exists())


class BootstrapPauseTests(unittest.TestCase):
    """A 022-style verifier marks the item and exits from inside the hook (S021-07, T021-27)."""

    PAUSE_HOOK = """
DELIVERY_PACE=per-feature
INTEGRATION_BRANCH=main
deliver_item() { :; }
verify_item() {
  case "$1" in
    001-alpha)
      run_deliver --mark-delivered "$1" "$3" || return 1
      %s
      exit 0 ;;
  esac
}
"""

    def host(self, repo, env, *args):
        return subprocess.run(["sh", str(HOST_DELIVER), *args], cwd=repo, env=env, capture_output=True, text=True)

    def test_verifier_mark_and_exit_pauses_then_resumes(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            _, repo, run, host_run, env = setup_project(tmp, self.PAUSE_HOOK % "")
            first = self.host(repo, env, "001-alpha", "002-beta")
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            host_log = (host_run / "logbook.md").read_text()
            container_log = (run / "logbook.md").read_text()
            self.assertEqual(host_log.count("BOOTSTRAP_PAUSE after 001-alpha:"), 1)
            self.assertNotIn("002-beta", host_log)
            self.assertNotIn("HOST_FINISHED", host_log)
            self.assertEqual(container_log.count("001-alpha: MARKED_DELIVERED"), 1)
            self.assertNotIn("RELEASE_DRAFT", container_log)
            self.assertFalse((repo / ".sdd-lite/specs/release-main/pr.md").exists())
            self.assertFalse((repo / ".specs").exists())
            state = pathlib.Path("/tmp") / ("sdd-lite-checkout-" + hashlib.sha256(str(repo.resolve()).encode()).hexdigest()[:12])
            self.assertFalse((state / "projections.json").exists())

            # Resume: the verified item is already delivered, is not marked again, and the run continues.
            resumed = self.host(repo, env, "001-alpha", "002-beta")
            self.assertEqual(resumed.returncode, 0, resumed.stdout + resumed.stderr)
            self.assertIn("001-alpha: already delivered", (host_run / "logbook.md").read_text())
            container_log = (run / "logbook.md").read_text()
            self.assertEqual(container_log.count("001-alpha: MARKED_DELIVERED"), 1)
            self.assertIn("002-beta: MARKED_DELIVERED", container_log)
            self.assertEqual((host_run / "logbook.md").read_text().count("BOOTSTRAP_PAUSE"), 1)

    def test_termination_after_mark_is_not_reported_as_pause(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            _, repo, run, host_run, env = setup_project(tmp, self.PAUSE_HOOK % "kill -TERM $$")
            result = self.host(repo, env, "001-alpha")
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            host_log = (host_run / "logbook.md").read_text()
            self.assertNotIn("BOOTSTRAP_PAUSE", host_log)
            self.assertIn("INTERRUPTED after verified mark of 001-alpha", host_log)
            self.assertFalse((repo / ".sdd-lite/specs/release-main/pr.md").exists())
            self.assertFalse((repo / ".specs").exists())

    def test_pause_with_edited_projection_preserves_journal(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            hook = self.PAUSE_HOOK % "printf edited > .specs/features/001-alpha/review.md"
            _, repo, run, host_run, env = setup_project(tmp, hook)
            result = self.host(repo, env, "001-alpha")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("preserve", result.stderr)
            self.assertIn("BOOTSTRAP_PAUSE after 001-alpha:", (host_run / "logbook.md").read_text())
            self.assertEqual((repo / ".specs/features/001-alpha/review.md").read_text(), "edited")
            state = pathlib.Path("/tmp") / ("sdd-lite-checkout-" + hashlib.sha256(str(repo.resolve()).encode()).hexdigest()[:12])
            self.assertTrue((state / "projections.json").exists())
            shutil.rmtree(state, ignore_errors=True)


def process_alive(pid):
    try:
        state = pathlib.Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return False
    return state != "Z"


FAKE_SOCAT_SCRIPT = r"""#!/usr/bin/env python3
import os
import pathlib
import socket
import sys
import time

listen = next(arg for arg in sys.argv[1:] if arg.startswith("UNIX-LISTEN:"))
path = listen[len("UNIX-LISTEN:"):].split(",", 1)[0]
pathlib.Path(os.environ["FAKE_SOCAT_RECORD"]).write_text(f"{os.getpid()} {path}\n")
server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
server.bind(path)
server.listen(4)
time.sleep(600)
"""


class GenericRunnerTests(unittest.TestCase):
    def _runner_fixture(self, tmp, script, **config_updates):
        repo = pathlib.Path(tmp)
        (repo / ".autopilot").mkdir(exist_ok=True)
        fake = repo / "fake_cli.py"
        fake.write_text(script)
        config = claude_config("main", "true")
        config["clis"]["claude"].update({
            "command": ["python3", str(fake), "{prompt}"], "resume_command": ["python3", str(fake), "resume", "{prompt}", "{session}"],
            "output_parser": {"type": "json_path", "reply": "result", "session_id": "session_id"},
            "quota": {"command": ["python3", str(fake), "quota"], "regex": r"remaining (?P<remaining>\d+)",
                      "reserve": 20, "timeout_seconds": 5},
        })
        config.update(config_updates)
        (repo / ".autopilot/autopilot.json").write_text(json.dumps(config))
        return fake

    def test_active_call_stops_on_reserve_and_unreadable_quota_and_enforces_item_deadline(self):
        script = r'''import json, os, pathlib, sys, time
mode = os.environ.get("FAKE_MODE", "reserve")
if sys.argv[-1] == "quota":
    if mode == "unreadable": print("no quota data")
    else: print("remaining 15")
elif sys.argv[-1] == "sleep":
    time.sleep(5); print(json.dumps({"result":"done"}))
else:
    print(json.dumps({"result":"done"}))
'''
        for mode, expected in (("reserve", "reserve 20% reached"), ("unreadable", "quota unreadable")):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as td:
                repo = pathlib.Path(td)
                self._runner_fixture(repo, script, quota_poll_seconds=0.01)
                probe = r'''import importlib.util, pathlib, sys, time
spec=importlib.util.spec_from_file_location("runner",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.RUN.mkdir(parents=True,exist_ok=True)
inv=m.routing.build_invocation(m.CFG,"claude-cheap","sleep",run_dir=m.RUN)
failure, output=m.run_invocation(inv,"claude","probe",None,"claude",{"start":time.time(),"waited":0})
print(failure)
'''
                result = subprocess.run(["python3", "-c", probe, str(DELIVER_PY)], cwd=repo,
                                        env={**os.environ, "SDD_RUN": str(repo / "run"), "FAKE_MODE": mode},
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)

        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            self._runner_fixture(repo, script, item_minutes=1, quota_poll_seconds=100)
            probe = r'''import importlib.util, pathlib, sys, time
spec=importlib.util.spec_from_file_location("runner",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.RUN.mkdir(parents=True,exist_ok=True); inv=m.routing.build_invocation(m.CFG,"claude-cheap","sleep",run_dir=m.RUN)
failure, output=m.run_invocation(inv,"claude","probe",None,"claude",{"start":time.time()-61,"waited":0}); print(failure)
'''
            result = subprocess.run(["python3", "-c", probe, str(DELIVER_PY)], cwd=repo,
                                    env={**os.environ, "SDD_RUN": str(repo / "run")}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("item time limit reached", result.stdout)

        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            fake = self._runner_fixture(repo, script, quota_poll_seconds=0.01)
            config = json.loads((repo / ".autopilot/autopilot.json").read_text())
            config["clis"]["claude"]["quota"] = "unlimited"
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(config))
            probe = r'''import importlib.util, pathlib, sys, time
spec=importlib.util.spec_from_file_location("runner",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.RUN.mkdir(parents=True,exist_ok=True); m.read_cli=lambda name: (_ for _ in ()).throw(AssertionError("unlimited quota was read"))
inv=m.routing.build_invocation(m.CFG,"claude-cheap","quick",run_dir=m.RUN)
failure, output=m.run_invocation(inv,"claude","probe",None,"claude",{"start":time.time()-10**6,"waited":0})
assert not failure, failure
print(output)
'''
            result = subprocess.run(["python3", "-c", probe, str(DELIVER_PY)], cwd=repo,
                                    env={**os.environ, "SDD_RUN": str(repo / "run")}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('"result": "done"', result.stdout)

    def test_quota_events_have_no_hidden_switch_cap_and_failed_sessions_retry_fresh(self):
        script = r'''import json, os, pathlib, sys
counter=pathlib.Path(os.environ["FAKE_COUNTER"]); trace=pathlib.Path(os.environ["FAKE_TRACE"])
if sys.argv[-1] == "quota": print("remaining 100")
else:
    n=int(counter.read_text())+1 if counter.exists() else 1; counter.write_text(str(n))
    with trace.open("a") as handle: handle.write(("resume" if "old-session" in sys.argv else "fresh") + "\n")
    mode=os.environ["FAKE_MODE"]
    if mode == "quota-events" and n <= 11: print("429 quota"); sys.exit(1)
    if mode == "retry" and n == 1: print("failed"); sys.exit(1)
    print(json.dumps({"result":"ok", "session_id":"new-session"}))
'''
        for mode in ("quota-events", "retry"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as td:
                repo = pathlib.Path(td)
                self._runner_fixture(repo, script, cooldown_minutes=0)
                probe = r'''import importlib.util, pathlib, sys, time
spec=importlib.util.spec_from_file_location("runner",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.RUN.mkdir(parents=True,exist_ok=True)
(m.RUN/"logbook.md").touch()
state={"node":"claude-medium","id":"old-session"} if __import__("os").environ["FAKE_MODE"]=="retry" else {}
answer, model=m.call("probe","run",{"start":time.time(),"waited":0},"plan",session_state=state,tries=2)
print(answer,state)
'''
                result = subprocess.run(["python3", "-c", probe, str(DELIVER_PY)], cwd=repo,
                                        env={**os.environ, "SDD_RUN": str(repo / "run"), "FAKE_MODE": mode,
                                             "FAKE_COUNTER": str(repo / "calls"), "FAKE_TRACE": str(repo / "trace")},
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                if mode == "quota-events":
                    self.assertEqual((repo / "calls").read_text(), "12")
                else:
                    # The first attempt resumes the recorded session; after its failure the retry starts fresh.
                    self.assertEqual((repo / "trace").read_text().split(), ["resume", "fresh"])

    def test_configured_attempts_are_the_only_failure_limit(self):
        script = r'''import json, os, pathlib, sys
counter=pathlib.Path(os.environ["FAKE_COUNTER"])
if sys.argv[-1] == "quota": print("remaining 100")
else:
    n=int(counter.read_text())+1 if counter.exists() else 1; counter.write_text(str(n))
    print("boom"); sys.exit(1)
'''
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            self._runner_fixture(repo, script, cooldown_minutes=0)
            probe = r'''import importlib.util, pathlib, sys, time
spec=importlib.util.spec_from_file_location("runner",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.RUN.mkdir(parents=True,exist_ok=True); (m.RUN/"logbook.md").touch()
try:
    m.call("probe","run",{"start":time.time(),"waited":0},"plan",tries=3)
    print("NO STOP")
except m.Stop as error:
    print("STOP", error)
'''
            result = subprocess.run(["python3", "-c", probe, str(DELIVER_PY)], cwd=repo,
                                    env={**os.environ, "SDD_RUN": str(repo / "run"), "FAKE_COUNTER": str(repo / "calls")},
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("STOP", result.stdout)
            self.assertEqual((repo / "calls").read_text(), "3")

    def test_parallel_quota_samples_charge_each_observed_drop_once(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            self._runner_fixture(repo, "print('{}')\n")
            probe = r'''import importlib.util, pathlib, sys
spec=importlib.util.spec_from_file_location("runner",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
Q=m.routing.QuotaReading; m.PACER=m.routing.Pacer(5)
m.READINGS["claude"]=Q(100,None,100)
sample=Q(95,None,101); m.update_quota("claude",sample); m.update_quota("claude",sample)
assert m.PACER.consumed("claude",101)==5
stale=Q(90,None,99); m.update_quota("claude",stale)
assert m.READINGS["claude"]==sample and m.PACER.consumed("claude",101)==5
'''
            result = subprocess.run(["python3", "-c", probe, str(DELIVER_PY)], cwd=repo,
                                    env={**os.environ, "SDD_RUN": str(repo / "run")}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_legacy_configuration_is_rejected_before_side_effects(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            (repo / ".autopilot").mkdir()
            (repo / ".autopilot/autopilot.json").write_text(json.dumps({"integration_branch": "main", "gate": "true", "models": {}, "reserves": {}}))
            run = repo / "run"
            result = subprocess.run(["python3", str(DELIVER_PY), "--bridge-config"], cwd=repo,
                                    env={**os.environ, "SDD_RUN": str(run)}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("autopilot.v2.json", result.stderr)
            self.assertFalse(run.exists())

    def test_bridge_declarations_list_only_bridges_of_the_used_clis(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            (repo / ".autopilot").mkdir()
            bridged = claude_config("main", "true")
            bridged["clis"]["claude"]["host_bridge"] = {
                "kind": "unix_socket", "socket_path": ".autopilot/.ollama/host.sock",
                "host_target": "127.0.0.1:11434", "health_path": "/api/tags",
            }
            env = {**os.environ, "SDD_RUN": str(repo / "run")}
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(bridged))
            declared = subprocess.run(["python3", str(DELIVER_PY), "--bridge-config"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(declared.returncode, 0, declared.stderr)
            self.assertEqual(declared.stdout, ".autopilot/.ollama/host.sock\t127.0.0.1:11434\t/api/tags\n")
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(claude_config("main", "true")))
            none = subprocess.run(["python3", str(DELIVER_PY), "--bridge-config"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual((none.returncode, none.stdout), (0, ""))

    def test_configured_secret_values_are_redacted(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            (repo / ".autopilot").mkdir()
            config = claude_config("main", "true")
            config["clis"]["claude"]["env"] = {"ROUTER_TOKEN": "tok-SECRET-123"}
            (repo / ".autopilot/autopilot.json").write_text(json.dumps(config))
            script = r"""
import importlib.util, sys
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('runner', sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
assert 'tok-SECRET-123' not in m.redact('value tok-SECRET-123 here'), 'configured env value leaked'
assert m.redact('plain text') == 'plain text'
"""
            result = subprocess.run(["python3", "-c", script, str(DELIVER_PY)], cwd=repo,
                                    env={**os.environ, "SDD_RUN": str(repo / "run")}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_approver_instructions_reject_over_engineered_plans_and_artificial_waves(self):
        source = DELIVER_PY.read_text(encoding="utf-8")
        self.assertIn("over-engineered", source)
        self.assertIn("genuinely parallel", source)

    def test_host_bridge_runs_around_the_container_and_is_cleaned_up(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)

            class Health(http.server.BaseHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b"{}")

                def log_message(self, *args):
                    pass

            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Health)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                origin, repo, run, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n")
                config = claude_config("main", "true")
                socket_path = ".autopilot/.ollama/host.sock"
                config["clis"]["claude"]["host_bridge"] = {
                    "kind": "unix_socket", "socket_path": socket_path,
                    "host_target": f"127.0.0.1:{server.server_address[1]}", "health_path": "/api/tags",
                }
                (repo / ".autopilot/autopilot.json").write_text(json.dumps(config))
                subprocess.run(["git", "add", ".autopilot/autopilot.json"], cwd=repo, check=True)
                subprocess.run(["git", "commit", "-qm", "bridge configuration"], cwd=repo, check=True)
                subprocess.run(["git", "push", "-q", "origin", "main"], cwd=repo, check=True, capture_output=True)
                fake_bin = tmp / "socat-bin"
                fake_bin.mkdir()
                (fake_bin / "socat").write_text(FAKE_SOCAT_SCRIPT)
                (fake_bin / "socat").chmod(0o755)
                record = tmp / "socat.record"
                env.update({"PATH": f"{fake_bin}:{env['PATH']}", "FAKE_SOCAT_RECORD": str(record)})
                result = subprocess.run(["sh", str(HOST_DELIVER), "--check", "001-test"], cwd=repo, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue(record.exists(), "the declared bridge was not started")
                pid, started_path = record.read_text().split(maxsplit=1)
                self.assertEqual(started_path.strip(), socket_path)
                self.assertFalse((repo / socket_path).exists(), "bridge socket was not removed")
                self.assertFalse(process_alive(int(pid)), "bridge process outlived the run")
            finally:
                server.shutdown()
                server.server_close()

    def test_parallel_wave_integrates_every_worker_commit(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            origin, repo, run, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n",
                                                      {"FAKE_TWO_TASKS": "1"})
            (repo / ".sdd-lite").mkdir()
            (repo / ".sdd-lite/project-context.md").write_text("**Spec PR drafts:** enabled\n")
            subprocess.run(["git", "add", ".sdd-lite/project-context.md"], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-qm", "enable manual drafts"], cwd=repo, check=True)
            subprocess.run(["git", "push", "-q", "origin", "main"], cwd=repo, check=True, capture_output=True)
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-pair"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            folder = ".sdd-lite/specs/001-pair"
            execution = subprocess.run(["git", "show", f"spec/001-pair:{folder}/execution.md"], cwd=repo, capture_output=True, text=True).stdout
            self.assertIn("## T001-01 ", execution)
            self.assertIn("## T001-02 ", execution)
            for path in ("app/001-pair.txt", "app/001-pair-b.txt"):
                self.assertEqual(subprocess.run(["git", "cat-file", "-e", f"spec/001-pair:{path}"], cwd=repo, capture_output=True).returncode, 0, path)
            logbook = (run / "logbook.md").read_text()
            self.assertIn("2 task(s) in 1 wave(s)", logbook)
            self.assertIn("T001-02 integrated", logbook)

    def test_later_wave_sees_integrated_prerequisite_code(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            _, repo, _, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n",
                                                {"FAKE_TWO_WAVES": "1"})
            subprocess.run(["sh", str(HOST_DELIVER), "001-sequential"], cwd=repo, env=env,
                           capture_output=True, text=True, check=True)
            second = (repo / "app/001-sequential-b.txt").read_text()
            self.assertIn("001-sequential.txt", second)

    def test_invalid_task_evidence_blocks_next_wave_and_keeps_integrated_work(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            _, repo, _, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n",
                                                {"FAKE_TWO_WAVES": "1", "FAKE_INVALID_EVIDENCE": "T001-02"})
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-preserve"], cwd=repo, env=env,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((repo / "app/001-preserve.txt").exists())
            self.assertFalse((repo / "app/001-preserve-b.txt").exists())

    def test_missing_first_wave_evidence_prevents_dependent_dispatch(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            _, repo, run, _, env = setup_project(tmp, "DELIVERY_PACE=end-of-run\nINTEGRATION_BRANCH=main\ndeliver_run() { :; }\n",
                                                  {"FAKE_TWO_WAVES": "1", "FAKE_INVALID_EVIDENCE": "T001-01"})
            result = subprocess.run(["sh", str(HOST_DELIVER), "001-first-fails"], cwd=repo, env=env,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse((repo / "app/001-first-fails.txt").exists())
            self.assertFalse((repo / "app/001-first-fails-b.txt").exists())
            self.assertIn("wave 1 did not complete", (run / "logbook.md").read_text())


if __name__ == "__main__":
    unittest.main()
