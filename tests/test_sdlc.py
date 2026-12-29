"""Automated tests for skills/sdlc-lite/scripts/sdlc.py.

Uses Python standard library unittest only.
"""

from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SDLC_SCRIPT = REPO_ROOT / "skills" / "sdlc-lite" / "scripts" / "sdlc.py"

# Importing the tool must not leave bytecode inside the skill folder (the security gate rejects it).
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("sdlc_under_test", SDLC_SCRIPT)
assert _spec is not None and _spec.loader is not None
sdlc_module = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = sdlc_module
_spec.loader.exec_module(sdlc_module)


def run_git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        shell=False,
        capture_output=True,
        text=True,
        check=False,
    )
    if check and proc.returncode != 0:
        raise AssertionError(
            f"git {' '.join(args)} failed ({proc.returncode}): {proc.stderr or proc.stdout}"
        )
    return proc


def run_sdlc(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Call the tool in this process (most tests); `cwd` is the project root."""
    argv = [*args] if "--root" in args else [*args, "--root", str(cwd)]
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = sdlc_module.main(argv)
        except SystemExit as exc:  # argparse refusals exit with status 2
            code = exc.code if isinstance(exc.code, int) else 1
    return subprocess.CompletedProcess(argv, code, out.getvalue(), err.getvalue())


def run_sdlc_cli(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Call the tool through the command line, as an agent does (a few tests keep this path)."""
    return subprocess.run(
        [sys.executable, str(SDLC_SCRIPT), *args],
        cwd=str(cwd),
        shell=False,
        capture_output=True,
        text=True,
        check=False,
    )


def create_temp_repo(base_tmp: Path) -> tuple[Path, Path]:
    """Create a bare origin repo and a working clone with .sdlc/project-context.md."""
    origin = base_tmp / "origin.git"
    work = base_tmp / "work"
    origin.mkdir()
    run_git(origin, "init", "--bare", "-b", "main")
    run_git(base_tmp, "clone", str(origin), str(work))
    run_git(work, "config", "user.name", "Test User")
    run_git(work, "config", "user.email", "test@example.com")

    sdlc_dir = work / ".sdlc"
    sdlc_dir.mkdir(parents=True, exist_ok=True)
    (sdlc_dir / "project-context.md").write_text(
        "# PROJECT CONTEXT — Sample\n\n"
        "## Conventions\n\n"
        "The origin integration branch for new feature and bug branches is `origin/main`.\n",
        encoding="utf-8",
    )
    (sdlc_dir / "implementation.md").write_text(
        "# IMPLEMENTATION CONVENTIONS — Sample\n", encoding="utf-8"
    )
    run_git(work, "add", ".sdlc/project-context.md", ".sdlc/implementation.md")
    run_git(work, "commit", "-m", "chore: init repo")
    run_git(work, "push", "-u", "origin", "main")
    return work, origin


def fill_scaffold(path: Path) -> None:
    """What the agent does to a tool-made spec or bug: drop unused optional sections and fill the markers."""
    optional = ("Technical decision", "Alternatives", "Tasks", "Dependencies", "Rollback", "Open items", "Notes", "Status history")
    text = path.read_text(encoding="utf-8")
    keep_tasks = path.name == "bug.md"
    for heading in optional:
        if not (keep_tasks and heading == "Tasks"):
            text = sdlc_module.drop_section(text, heading)
    for _ in range(3):
        text = re.sub(r"<(?!!)[^<>\n]*>", "text", text)
    if path.name == "bug.md":
        text = re.sub(r"(?s)(## Open decisions\n\n).*?(\n\n## )", r"\1None\2", text)
    path.write_text(text, encoding="utf-8")


def write_spec(
    repo: Path,
    folder_name: str,
    *,
    title: str = "Sample Spec",
    status: str = "proposed",
    origin_text: str = "Direct request.",
    approved_commit: str | None = None,
    blocked_line: str | None = None,
    open_items: str | None = None,
    status_history: str | None = None,
    include_branch: bool = True,
) -> Path:
    spec_dir = repo / ".sdlc" / "specs" / folder_name
    spec_dir.mkdir(parents=True, exist_ok=True)
    branch_line = f"**Branch:** `feature/{folder_name}`\n" if include_branch else ""
    approved_line = f"**Approved commit:** {approved_commit}\n" if approved_commit else ""
    blocked_hdr = f"{blocked_line}\n" if blocked_line else ""
    open_items_sec = f"\n## Open items\n\n{open_items}\n" if open_items is not None else ""
    history_sec = f"\n## Status history\n\n{status_history}\n" if status_history is not None else ""
    content = (
        f"# SPEC — {title}\n\n"
        f"**ID:** {folder_name} · **Status:** {status} · **Date:** 2026-12-22\n"
        f"{branch_line}"
        f"{approved_line}"
        f"{blocked_hdr}\n"
        f"## Origin\n\n{origin_text}\n\n"
        "## Need\n\nNeed description.\n\n"
        "## Scope\n\n- **Included:** item\n\n"
        "## Acceptance criteria\n\n- **AC-01:** given x, when y, then z.\n\n"
        "## Impacts and verifications\n\n- **Risk triggers:** none\n"
        f"{open_items_sec}"
        f"{history_sec}"
    )
    spec_file = spec_dir / "spec.md"
    spec_file.write_text(content, encoding="utf-8")
    return spec_file


def write_plan(
    repo: Path,
    folder_name: str,
    *,
    title: str = "Sample Plan",
    status: str = "open",
    approved_commit: str | None = None,
    blocked_line: str | None = None,
    status_history: str | None = None,
) -> Path:
    spec_dir = repo / ".sdlc" / "specs" / folder_name
    spec_dir.mkdir(parents=True, exist_ok=True)
    approved_line = f"**Approved commit:** {approved_commit}\n" if approved_commit else ""
    blocked_hdr = f"{blocked_line}\n" if blocked_line else ""
    history_sec = f"\n## Status history\n\n{status_history}\n" if status_history is not None else ""
    content = (
        f"# PLAN — {title}\n\n"
        f"**Spec:** [spec.md](spec.md) · **Date:** 2026-12-22 · **Status:** {status}\n"
        f"{approved_line}"
        f"{blocked_hdr}\n"
        "## Delivery strategy\n\nOne wave.\n\n"
        "## Tasks\n\n- **T001-01 — Deliver feature.** **Criteria:** AC-01. **Write paths:** `src/`. "
        "**Acceptance:** it works. **Gate:** tests.\n\n"
        "## Execution waves\n\n- **Wave 1:** T001-01.\n"
        f"{history_sec}"
    )
    plan_file = spec_dir / "plan.md"
    plan_file.write_text(content, encoding="utf-8")
    return plan_file


def write_bug(
    repo: Path,
    folder_name: str,
    *,
    title: str = "Sample Bug",
    status: str = "open",
    approved_commit: str | None = None,
    open_decisions: str = "None",
) -> Path:
    bug_dir = repo / ".sdlc" / "bugs" / folder_name
    bug_dir.mkdir(parents=True, exist_ok=True)
    approved_line = f"**Approved commit:** {approved_commit}\n" if approved_commit else ""
    content = (
        f"# BUG — {title}\n\n"
        f"**ID:** {folder_name} · **Status:** {status} · **Date:** 2026-12-22\n"
        f"**Branch:** `fix/{folder_name}`\n"
        f"{approved_line}\n"
        "## Problem\n\nBroken behavior.\n\n"
        "## Reproduction\n\nRun it.\n\n## Root cause\n\nA line.\n\n## Fix\n\nChange it.\n\n"
        f"## Open decisions\n\n{open_decisions}\n\n"
        "## Tasks\n\n- **B001-01 — Fix it.** **Acceptance:** it works. **Test:** a test. **Gate:** tests.\n"
    )
    bug_file = bug_dir / "bug.md"
    bug_file.write_text(content, encoding="utf-8")
    return bug_file


class TestSdlcListAndIndex(unittest.TestCase):
    def test_list_dry_run_and_apply_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(
                repo,
                "001-alpha",
                title="Alpha feature",
                status="approved",
                origin_text="[001](../../backlog/core.md)",
                approved_commit="abc1234",
            )
            write_spec(repo, "002-beta", title="Beta feature", status="proposed")
            write_bug(repo, "003-crash", title="Crash bug", status="open")

            # Dry-run without --apply does not write .sdlc/index.md
            dry = run_sdlc(repo, "list", "--json")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            payload = json.loads(dry.stdout)
            self.assertEqual(payload["schema_version"], 1)
            self.assertTrue(payload["ok"])
            self.assertFalse(payload["applied"])
            self.assertTrue(payload["changed"])
            self.assertEqual(len(payload["items"]), 2)
            self.assertFalse((repo / ".sdlc" / "index.md").exists())

            # Status filter + include bugs
            filtered = run_sdlc(repo, "list", "--status", "open", "--include-bugs", "--json")
            self.assertEqual(filtered.returncode, 0, filtered.stderr)
            f_payload = json.loads(filtered.stdout)
            self.assertEqual(len(f_payload["items"]), 1)
            self.assertEqual(f_payload["items"][0]["id"], "003-crash")
            self.assertEqual(f_payload["items"][0]["kind"], "bug")

            # Apply writes .sdlc/index.md
            first = run_sdlc(repo, "list", "--apply", "--json")
            self.assertEqual(first.returncode, 0, first.stderr)
            p1 = json.loads(first.stdout)
            self.assertTrue(p1["applied"])
            self.assertTrue(p1["changed"])
            index_path = repo / ".sdlc" / "index.md"
            self.assertTrue(index_path.is_file())
            content_first = index_path.read_text(encoding="utf-8")
            self.assertIn("| ID | Title | Status | Front | Link |", content_first)
            self.assertIn("001-alpha", content_first)
            self.assertIn("core", content_first)
            self.assertIn("[spec.md](specs/001-alpha/spec.md)", content_first)
            self.assertIn("002-beta", content_first)
            self.assertNotIn("003-crash", content_first)

            # Second --apply is byte-for-byte idempotent (changed: false)
            second = run_sdlc(repo, "list", "--apply", "--json")
            self.assertEqual(second.returncode, 0, second.stderr)
            p2 = json.loads(second.stdout)
            self.assertTrue(p2["applied"])
            self.assertFalse(p2["changed"])
            self.assertEqual(index_path.read_text(encoding="utf-8"), content_first)


class TestSdlcInitGate(unittest.TestCase):
    def _snapshot(self, repo: Path) -> tuple[str, str, bool]:
        status = run_git(repo, "status", "--porcelain").stdout
        branches = run_git(repo, "branch", "--list").stdout
        return status, branches, (repo / ".sdlc" / "specs").exists()

    def test_new_and_check_refuse_without_project_files(self) -> None:
        for missing in ("project-context.md", "implementation.md"):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as tmp:
                repo, _ = create_temp_repo(Path(tmp))
                write_spec(repo, "001-alpha", status="proposed")
                run_git(repo, "add", ".")
                run_git(repo, "commit", "-m", "spec")
                (repo / ".sdlc" / missing).unlink()
                before = self._snapshot(repo)
                invocations = [
                    ("new", "spec", "beta"),
                    ("new", "spec", "beta", "--apply"),
                    ("check", "001-alpha"),
                    ("check", "001-alpha", "--stage", "code"),
                ]
                for inv in invocations:
                    for as_json in (False, True):
                        args = inv + (("--json",) if as_json else ())
                        first = run_sdlc(repo, *args)
                        second = run_sdlc(repo, *args)
                        self.assertNotEqual(first.returncode, 0, args)
                        self.assertEqual(first.returncode, second.returncode)
                        self.assertEqual(first.stdout, second.stdout)
                        self.assertEqual(first.stderr, second.stderr)
                        out = first.stdout + first.stderr
                        self.assertIn(missing, out)
                        self.assertIn("init", out)
                        if as_json:
                            self.assertFalse(json.loads(first.stdout)["ok"])
                self.assertEqual(before, self._snapshot(repo))

    def test_new_and_check_work_with_both_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            self.assertEqual(run_sdlc(repo, "new", "spec", "beta").returncode, 0)


class TestSdlcNew(unittest.TestCase):
    def test_new_spec_dry_run_apply_and_repeat_refusal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-existing", title="Existing", status="approved", approved_commit="1111111")
            write_bug(repo, "002-existing-bug", title="Existing bug", status="open")
            (repo / ".sdlc" / "backlog.md").write_text(
                "# Backlog (leftover, ignored)\n\n- **003-planned-item:** Planned work\n",
                encoding="utf-8",
            )
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: seed specs bugs backlog")
            run_git(repo, "push", "origin", "main")

            # Dry-run previews next free ID = 003 without creating files or branch
            dry = run_sdlc(repo, "new", "spec", "widget-api", "--json")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            dp = json.loads(dry.stdout)
            self.assertEqual(dp["schema_version"], 1)
            self.assertTrue(dp["ok"])
            self.assertFalse(dp["applied"])
            self.assertEqual(dp["id"], "003-widget-api")
            self.assertEqual(dp["branch"], "feature/003-widget-api")
            self.assertFalse((repo / ".sdlc" / "specs" / "003-widget-api").exists())
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "main")

            # Apply creates spec from template, creates branch, and updates .sdlc/index.md
            applied = run_sdlc(repo, "new", "spec", "widget-api", "--title", "Widget API", "--apply", "--json")
            self.assertEqual(applied.returncode, 0, applied.stderr)
            ap = json.loads(applied.stdout)
            self.assertTrue(ap["applied"])
            self.assertEqual(ap["id"], "003-widget-api")
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "feature/003-widget-api")
            spec_file = repo / ".sdlc" / "specs" / "003-widget-api" / "spec.md"
            self.assertTrue(spec_file.is_file())
            spec_text = spec_file.read_text(encoding="utf-8")
            self.assertIn("# SPEC — Widget API", spec_text)
            self.assertIn("**ID:** 003-widget-api · **Status:** proposed", spec_text)
            self.assertIn("**Branch:** `feature/003-widget-api`", spec_text)
            self.assertNotIn("<C1-short-sha>", spec_text)
            self.assertIn("003-widget-api", (repo / ".sdlc" / "index.md").read_text(encoding="utf-8"))

            # Commit created files so tree is clean, then repeat with same explicit ID -> must fail safely
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: add 003")
            repeat = run_sdlc(repo, "new", "spec", "widget-api", "--id", "003", "--apply", "--json")
            self.assertNotEqual(repeat.returncode, 0)
            rp = json.loads(repeat.stdout)
            self.assertEqual(rp["schema_version"], 1)
            self.assertFalse(rp["ok"])
            self.assertEqual(spec_file.read_text(encoding="utf-8"), spec_text)

    def test_new_bug_creates_fix_branch_and_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            res = run_sdlc(repo, "new", "bug", "null-pointer", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["id"], "001-null-pointer")
            self.assertEqual(payload["branch"], "fix/001-null-pointer")
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "fix/001-null-pointer")
            bug_file = repo / ".sdlc" / "bugs" / "001-null-pointer" / "bug.md"
            self.assertTrue(bug_file.is_file())
            self.assertIn("**ID:** 001-null-pointer · **Status:** open", bug_file.read_text(encoding="utf-8"))
            self.assertFalse((repo / ".sdlc" / "index.md").exists())

    def test_new_refuses_existing_branch_and_id_collision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-first")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: add 001")
            run_git(repo, "push", "origin", "main")

            # Existing branch refusal
            run_git(repo, "branch", "feature/002-taken")
            taken = run_sdlc(repo, "new", "spec", "taken", "--apply", "--json")
            self.assertNotEqual(taken.returncode, 0)
            self.assertFalse(json.loads(taken.stdout)["ok"])
            self.assertFalse((repo / ".sdlc" / "specs" / "002-taken").exists())

            # Explicit ID collision refusal
            collide = run_sdlc(repo, "new", "spec", "other", "--id", "001", "--apply", "--json")
            self.assertNotEqual(collide.returncode, 0)
            self.assertFalse(json.loads(collide.stdout)["ok"])
            self.assertFalse((repo / ".sdlc" / "specs" / "001-other").exists())

    def test_new_keeps_the_users_changes_and_shows_gits_error_when_git_refuses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            (repo / "shared.txt").write_text("base\n", encoding="utf-8")
            run_git(repo, "add", "shared.txt")
            run_git(repo, "commit", "-m", "chore: shared")
            run_git(repo, "push", "origin", "main")

            # A dirty tree no longer blocks: the user's changes stay put and out of the tool's files.
            (repo / "scratch.txt").write_text("mine\n", encoding="utf-8")
            (repo / "shared.txt").write_text("edited by the user\n", encoding="utf-8")
            ok = run_sdlc(repo, "new", "spec", "dirty-ok", "--apply", "--json")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "feature/001-dirty-ok")
            self.assertEqual((repo / "scratch.txt").read_text(encoding="utf-8"), "mine\n")
            self.assertEqual((repo / "shared.txt").read_text(encoding="utf-8"), "edited by the user\n")
            self.assertEqual(run_git(repo, "log", "-1", "--format=%H").stdout, run_git(repo, "rev-parse", "origin/main").stdout)

            # When the branch switch would overwrite the user's change, Git refuses and its error is shown.
            run_git(repo, "checkout", "-q", "--", "shared.txt")
            run_git(repo, "checkout", "-q", "-b", "side", "main")
            (repo / "shared.txt").write_text("side version\n", encoding="utf-8")
            run_git(repo, "commit", "-a", "-m", "side")
            (repo / "shared.txt").write_text("dirty on side\n", encoding="utf-8")
            refused = run_sdlc(repo, "new", "spec", "refused", "--apply", "--json")
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("overwritten", json.loads(refused.stdout)["errors"][0]["message"])
            self.assertFalse((repo / ".sdlc" / "specs" / "002-refused").exists())
            self.assertEqual((repo / "shared.txt").read_text(encoding="utf-8"), "dirty on side\n")

    def test_safety_rejects_path_traversal_and_symlink_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo, _ = create_temp_repo(tmp_path)
            outside = tmp_path / "outside"
            outside.mkdir()

            # Path traversal in slug
            bad_slug = run_sdlc(repo, "new", "spec", "../escape", "--apply", "--json")
            self.assertNotEqual(bad_slug.returncode, 0)
            self.assertEqual(json.loads(bad_slug.stdout)["schema_version"], 1)

            # Symlink escape in .sdlc/specs
            specs_link = repo / ".sdlc" / "specs"
            os.symlink(outside, specs_link)
            escaped = run_sdlc(repo, "list", "--apply", "--json")
            self.assertNotEqual(escaped.returncode, 0)
            self.assertFalse((outside / "index.md").exists())


class TestSdlcCheck(unittest.TestCase):
    def test_check_valid_artifacts_stage_preconditions_and_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-alpha", status="proposed")
            plan_file = write_plan(repo, "001-alpha", status="open")
            bug_file = write_bug(repo, "002-bug", status="open")

            # Approve all three via C1 -> C2
            self.assertEqual(run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "approved", "--apply").returncode, 0)
            self.assertEqual(run_sdlc(repo, "state", str(plan_file.relative_to(repo)), "approved", "--apply").returncode, 0)
            self.assertEqual(run_sdlc(repo, "state", str(bug_file.relative_to(repo)), "approved", "--apply").returncode, 0)

            status_before = run_git(repo, "status", "--porcelain").stdout
            head_before = run_git(repo, "rev-parse", "HEAD").stdout

            first = run_sdlc(repo, "check", ".sdlc/specs/001-alpha", "--stage", "code", "--json")
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            p1 = json.loads(first.stdout)
            self.assertEqual(p1["schema_version"], 1)
            self.assertTrue(p1["ok"])
            self.assertEqual(p1["errors"], [])

            # Running twice yields byte-for-byte identical output and zero mutations
            second = run_sdlc(repo, "check", ".sdlc/specs/001-alpha", "--stage", "code", "--json")
            self.assertEqual(second.returncode, 0)
            self.assertEqual(second.stdout, first.stdout)
            self.assertEqual(run_git(repo, "status", "--porcelain").stdout, status_before)
            self.assertEqual(run_git(repo, "rev-parse", "HEAD").stdout, head_before)

            # Bug stage checks pass
            bug_chk = run_sdlc(repo, "check", ".sdlc/bugs/002-bug", "--stage", "review", "--json")
            self.assertEqual(bug_chk.returncode, 0, bug_chk.stdout + bug_chk.stderr)
            self.assertTrue(json.loads(bug_chk.stdout)["ok"])

    def test_check_detects_invalid_headers_status_and_readiness_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))

            # Missing required Branch header
            missing_hdr = write_spec(repo, "001-no-branch", status="proposed", include_branch=False)
            res = run_sdlc(repo, "check", str(missing_hdr.relative_to(repo)), "--json")
            self.assertNotEqual(res.returncode, 0)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["schema_version"], 1)
            self.assertFalse(payload["ok"])
            self.assertTrue(any("Branch" in e["message"] for e in payload["errors"]))

            # Invalid Status value
            bad_status = write_spec(repo, "002-bad-status", status="draft")
            res2 = run_sdlc(repo, "check", str(bad_status.relative_to(repo)), "--json")
            self.assertNotEqual(res2.returncode, 0)
            self.assertFalse(json.loads(res2.stdout)["ok"])

            # Invalid Status for plan.md (proposed is spec-only)
            bad_plan = write_plan(repo, "003-bad-plan", status="proposed")
            res3 = run_sdlc(repo, "check", str(bad_plan.relative_to(repo)), "--json")
            self.assertNotEqual(res3.returncode, 0)
            self.assertFalse(json.loads(res3.stdout)["ok"])

            # Spec with ## Open items marked approved
            open_spec = write_spec(
                repo,
                "004-open-items",
                status="proposed",
                open_items="- **Question:** Which DB?",
            )
            run_git(repo, "add", str(open_spec.relative_to(repo)))
            run_git(repo, "commit", "-m", "docs: add 004")
            c1 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            write_spec(
                repo,
                "004-open-items",
                status="approved",
                approved_commit=c1,
                open_items="- **Question:** Which DB?",
            )
            res4 = run_sdlc(repo, "check", ".sdlc/specs/004-open-items/spec.md", "--json")
            self.assertNotEqual(res4.returncode, 0)
            p4 = json.loads(res4.stdout)
            self.assertTrue(any(e["code"] == "OPEN_ITEMS_PRESENT" for e in p4["errors"]))

            # Bug with Open decisions != None marked approved
            open_bug = write_bug(repo, "005-open-bug", status="open", open_decisions="- Decide retry limit")
            run_git(repo, "add", str(open_bug.relative_to(repo)))
            run_git(repo, "commit", "-m", "docs: add 005")
            c1_bug = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            write_bug(
                repo,
                "005-open-bug",
                status="approved",
                approved_commit=c1_bug,
                open_decisions="- Decide retry limit",
            )
            res5 = run_sdlc(repo, "check", ".sdlc/bugs/005-open-bug/bug.md", "--json")
            self.assertNotEqual(res5.returncode, 0)
            p5 = json.loads(res5.stdout)
            self.assertTrue(any(e["code"] == "OPEN_DECISIONS_PRESENT" for e in p5["errors"]))

    def test_check_stage_preconditions_and_blocked_cancelled_consistency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-unapproved", status="proposed")
            # Proposed spec cannot proceed to plan/code/review
            for stage in ("plan", "code", "review"):
                r = run_sdlc(repo, "check", ".sdlc/specs/001-unapproved", "--stage", stage, "--json")
                self.assertNotEqual(r.returncode, 0)
                self.assertFalse(json.loads(r.stdout)["ok"])

            # Blocked spec missing Blocked header & Status history fails structural check
            write_spec(repo, "002-bad-blocked", status="blocked")
            r_blk = run_sdlc(repo, "check", ".sdlc/specs/002-bad-blocked/spec.md", "--json")
            self.assertNotEqual(r_blk.returncode, 0)
            self.assertFalse(json.loads(r_blk.stdout)["ok"])

            # Valid blocked spec passes standalone check, but fails downstream --stage code
            write_spec(
                repo,
                "003-valid-blocked",
                status="blocked",
                blocked_line="**Blocked:** Waiting on vendor · **Return to:** code",
                status_history="- **2026-12-22 — blocked:** Waiting on vendor · **Return to:** code",
            )
            r_ok = run_sdlc(repo, "check", ".sdlc/specs/003-valid-blocked/spec.md", "--json")
            self.assertEqual(r_ok.returncode, 0, r_ok.stdout)
            r_down = run_sdlc(repo, "check", ".sdlc/specs/003-valid-blocked", "--stage", "code", "--json")
            self.assertNotEqual(r_down.returncode, 0)

            # Cancelled spec missing Status history fails structural check; valid cancelled fails downstream
            write_spec(repo, "004-bad-cancel", status="cancelled")
            self.assertNotEqual(
                run_sdlc(repo, "check", ".sdlc/specs/004-bad-cancel/spec.md", "--json").returncode, 0
            )
            write_spec(
                repo,
                "005-valid-cancel",
                status="cancelled",
                status_history="- **2026-12-22 — cancelled:** Superseded",
            )
            self.assertEqual(
                run_sdlc(repo, "check", ".sdlc/specs/005-valid-cancel/spec.md", "--json").returncode, 0
            )
            self.assertNotEqual(
                run_sdlc(repo, "check", ".sdlc/specs/005-valid-cancel", "--stage", "plan", "--json").returncode,
                0,
            )

    def test_check_post_approval_contract_body_diff_integrity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-integrity", status="proposed")
            self.assertEqual(
                run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "approved", "--apply").returncode, 0
            )

            # Intact approved spec passes
            ok_res = run_sdlc(repo, "check", str(spec_file.relative_to(repo)), "--stage", "code", "--json")
            self.assertEqual(ok_res.returncode, 0, ok_res.stdout)

            # Mutating contract body after approval must fail check without modifying file
            original = spec_file.read_text(encoding="utf-8")
            tampered = original.replace("Need description.", "Tampered requirement.")
            spec_file.write_text(tampered, encoding="utf-8")

            bad_res = run_sdlc(repo, "check", str(spec_file.relative_to(repo)), "--stage", "code", "--json")
            self.assertNotEqual(bad_res.returncode, 0)
            bp = json.loads(bad_res.stdout)
            self.assertEqual(bp["schema_version"], 1)
            self.assertFalse(bp["ok"])
            self.assertTrue(any(e["code"] == "POST_APPROVAL_BODY_MODIFIED" for e in bp["errors"]))
            # Check must remain strictly read-only
            self.assertEqual(spec_file.read_text(encoding="utf-8"), tampered)

    def test_check_rejects_path_traversal_and_symlink_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo, _ = create_temp_repo(tmp_path)
            outside = tmp_path / "outside.md"
            outside.write_text("# SPEC — Outside\n", encoding="utf-8")

            trav = run_sdlc(repo, "check", "../outside.md", "--json")
            self.assertNotEqual(trav.returncode, 0)
            self.assertEqual(json.loads(trav.stdout)["schema_version"], 1)

            link_path = repo / ".sdlc" / "specs" / "001-link"
            link_path.mkdir(parents=True, exist_ok=True)
            os.symlink(outside, link_path / "spec.md")
            sym = run_sdlc(repo, "check", ".sdlc/specs/001-link/spec.md", "--json")
            self.assertNotEqual(sym.returncode, 0)
            self.assertFalse(json.loads(sym.stdout)["ok"])


class TestSdlcState(unittest.TestCase):
    def test_state_dry_run_previews_without_side_effects(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-dry", status="proposed")
            before_text = spec_file.read_text(encoding="utf-8")
            head_before = run_git(repo, "rev-parse", "HEAD").stdout

            dry = run_sdlc(repo, "state", ".sdlc/specs/001-dry/spec.md", "approved", "--json")
            self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
            dp = json.loads(dry.stdout)
            self.assertEqual(dp["schema_version"], 1)
            self.assertTrue(dp["ok"])
            self.assertFalse(dp["applied"])
            self.assertTrue(dp["changed"])
            self.assertEqual(dp["from_status"], "proposed")
            self.assertEqual(dp["to_status"], "approved")
            self.assertEqual(spec_file.read_text(encoding="utf-8"), before_text)
            self.assertEqual(run_git(repo, "rev-parse", "HEAD").stdout, head_before)
            self.assertFalse((repo / ".sdlc" / "index.md").exists())

    def test_state_spec_c1_c2_isolation_index_sync_and_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            # Create tracked file to dirty later
            (repo / "tracked.txt").write_text("base\n", encoding="utf-8")
            run_git(repo, "add", "tracked.txt")
            run_git(repo, "commit", "-m", "chore: add tracked")

            spec_file = write_spec(repo, "001-feat", status="proposed")

            # proposed -> decision pending -> proposed with --apply
            dp_res = run_sdlc(repo, "state", ".sdlc/specs/001-feat/spec.md", "decision pending", "--apply", "--json")
            self.assertEqual(dp_res.returncode, 0, dp_res.stdout + dp_res.stderr)
            self.assertIn("**Status:** decision pending", spec_file.read_text(encoding="utf-8"))
            self.assertIn("decision pending", (repo / ".sdlc" / "index.md").read_text(encoding="utf-8"))

            back = run_sdlc(repo, "state", ".sdlc/specs/001-feat/spec.md", "proposed", "--apply", "--json")
            self.assertEqual(back.returncode, 0, back.stdout + back.stderr)
            self.assertIn("**Status:** proposed", spec_file.read_text(encoding="utf-8"))

            # Introduce unrelated dirty files (untracked, modified unstaged, and staged!)
            (repo / "scratch.txt").write_text("untracked\n", encoding="utf-8")
            (repo / "tracked.txt").write_text("modified unstaged\n", encoding="utf-8")
            (repo / "staged.txt").write_text("already staged\n", encoding="utf-8")
            run_git(repo, "add", "staged.txt")

            # Approve via C1 -> C2
            app = run_sdlc(repo, "state", ".sdlc/specs/001-feat/spec.md", "approved", "--apply", "--json")
            self.assertEqual(app.returncode, 0, app.stdout + app.stderr)
            ap = json.loads(app.stdout)
            self.assertEqual(ap["schema_version"], 1)
            self.assertTrue(ap["ok"])
            self.assertTrue(ap["applied"])
            self.assertTrue(ap["changed"])
            c1 = ap["approved_commit"]
            c2 = ap["approval_commit"]
            self.assertTrue(c1)
            self.assertTrue(c2)
            self.assertNotEqual(c1, c2)

            # Verify C1 and C2 commit messages and strictly isolated file lists
            c1_msg = run_git(repo, "log", "-1", "--format=%s", c1).stdout.strip()
            c2_msg = run_git(repo, "log", "-1", "--format=%s", c2).stdout.strip()
            self.assertEqual(c1_msg, "docs(001-feat): finalize spec.md")
            self.assertEqual(c2_msg, "docs(001-feat): approve spec.md")

            c1_files = run_git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", c1).stdout.splitlines()
            c2_files = run_git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", c2).stdout.splitlines()
            self.assertEqual(c1_files, [".sdlc/specs/001-feat/spec.md"])
            self.assertEqual(sorted(c2_files), [".sdlc/index.md", ".sdlc/specs/001-feat/spec.md"])
            self.assertEqual(run_git(repo, "status", "--porcelain", "--", ".sdlc/index.md").stdout, "")

            # Verify unrelated dirty files remain untouched in working tree / staging area
            status_out = run_git(repo, "status", "--porcelain").stdout
            self.assertIn("?? scratch.txt", status_out)
            self.assertIn(" M tracked.txt", status_out)
            self.assertIn("A  staged.txt", status_out)

            # Verify header and .sdlc/index.md updated
            spec_text = spec_file.read_text(encoding="utf-8")
            self.assertIn("**Status:** approved", spec_text)
            self.assertIn(f"**Approved commit:** {c1}", spec_text)
            self.assertIn("| 001-feat | Sample Spec | approved |", (repo / ".sdlc" / "index.md").read_text(encoding="utf-8"))

            # Idempotent second approval -> changed: false, zero new commits
            head_after_c2 = run_git(repo, "rev-parse", "HEAD").stdout
            repeat = run_sdlc(repo, "state", ".sdlc/specs/001-feat/spec.md", "approved", "--apply", "--json")
            self.assertEqual(repeat.returncode, 0, repeat.stdout + repeat.stderr)
            rp = json.loads(repeat.stdout)
            self.assertFalse(rp["changed"])
            self.assertEqual(run_git(repo, "rev-parse", "HEAD").stdout, head_after_c2)

    def test_state_c1_reused_when_already_cleanly_committed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            plan_file = write_plan(repo, "001-reuse", status="open")
            run_git(repo, "add", str(plan_file.relative_to(repo)))
            run_git(repo, "commit", "-m", "docs(001-reuse): finalize plan.md")
            existing_c1 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            count_before = int(run_git(repo, "rev-list", "--count", "HEAD").stdout.strip())

            res = run_sdlc(repo, "state", ".sdlc/specs/001-reuse/plan.md", "approved", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["approved_commit"], existing_c1)
            self.assertFalse(payload["c1_created"])
            count_after = int(run_git(repo, "rev-list", "--count", "HEAD").stdout.strip())
            self.assertEqual(count_after, count_before + 1)

    def test_state_readiness_gates_block_approval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-gated", status="proposed", open_items="- **Question:** Open?")
            bug_file = write_bug(repo, "002-gated-bug", status="open", open_decisions="- Need answer")
            head_before = run_git(repo, "rev-parse", "HEAD").stdout

            r_spec = run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "approved", "--apply", "--json")
            self.assertNotEqual(r_spec.returncode, 0)
            self.assertFalse(json.loads(r_spec.stdout)["ok"])
            self.assertIn("**Status:** proposed", spec_file.read_text(encoding="utf-8"))

            r_bug = run_sdlc(repo, "state", str(bug_file.relative_to(repo)), "approved", "--apply", "--json")
            self.assertNotEqual(r_bug.returncode, 0)
            self.assertFalse(json.loads(r_bug.stdout)["ok"])
            self.assertIn("**Status:** open", bug_file.read_text(encoding="utf-8"))
            self.assertEqual(run_git(repo, "rev-parse", "HEAD").stdout, head_before)

            # Once bug Open decisions is None, approval succeeds
            write_bug(repo, "002-gated-bug", status="open", open_decisions="None")
            r_bug_ok = run_sdlc(repo, "state", str(bug_file.relative_to(repo)), "approved", "--apply", "--json")
            self.assertEqual(r_bug_ok.returncode, 0, r_bug_ok.stdout + r_bug_ok.stderr)
            self.assertIn("**Status:** approved", bug_file.read_text(encoding="utf-8"))

    def test_state_blocked_resume_with_and_without_body_edit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-blk", status="proposed")
            self.assertEqual(
                run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "approved", "--apply").returncode, 0
            )
            orig_c1 = json.loads(
                run_sdlc(repo, "check", str(spec_file.relative_to(repo)), "--json").stdout
            )["artifacts"][0]["approved_commit"]

            # Missing --reason or --return-to must fail with zero side effects
            self.assertNotEqual(
                run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "blocked", "--apply", "--json").returncode,
                0,
            )
            self.assertIn("**Status:** approved", spec_file.read_text(encoding="utf-8"))

            # Transition to blocked
            blk = run_sdlc(
                repo,
                "state",
                str(spec_file.relative_to(repo)),
                "blocked",
                "--reason",
                "Waiting API key",
                "--return-to",
                "code",
                "--apply",
                "--json",
            )
            self.assertEqual(blk.returncode, 0, blk.stdout + blk.stderr)
            text_blk = spec_file.read_text(encoding="utf-8")
            self.assertIn("**Status:** blocked", text_blk)
            self.assertIn("**Blocked:** Waiting API key · **Return to:** code", text_blk)
            self.assertIn(f"**Approved commit:** {orig_c1}", text_blk)
            self.assertIn("## Status history", text_blk)
            self.assertIn("Waiting API key", text_blk)

            # Repeat identical blocked -> idempotent (changed: false, no duplicate history entry)
            blk2 = run_sdlc(
                repo,
                "state",
                str(spec_file.relative_to(repo)),
                "blocked",
                "--reason",
                "Waiting API key",
                "--return-to",
                "code",
                "--apply",
                "--json",
            )
            self.assertEqual(blk2.returncode, 0)
            self.assertFalse(json.loads(blk2.stdout)["changed"])
            self.assertEqual(spec_file.read_text(encoding="utf-8").count("Waiting API key"), 2)  # header + 1 history

            # Resume without body edit -> preserves approved + Approved commit
            res1 = run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "resume", "--apply", "--json")
            self.assertEqual(res1.returncode, 0, res1.stdout + res1.stderr)
            r1p = json.loads(res1.stdout)
            self.assertTrue(r1p["changed"])
            self.assertEqual(r1p["to_status"], "approved")
            text_res1 = spec_file.read_text(encoding="utf-8")
            self.assertIn("**Status:** approved", text_res1)
            self.assertIn(f"**Approved commit:** {orig_c1}", text_res1)
            self.assertNotIn("**Blocked:**", text_res1)
            self.assertIn("— resumed:**", text_res1)

            # Repeat resume -> idempotent (changed: false, no duplicate history entry)
            res1_again = run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "resume", "--apply", "--json")
            self.assertEqual(res1_again.returncode, 0)
            self.assertFalse(json.loads(res1_again.stdout)["changed"])
            self.assertEqual(spec_file.read_text(encoding="utf-8").count("— resumed:**"), 1)

            # Block again, edit contract body, then resume -> reverts to proposed and clears Approved commit
            self.assertEqual(
                run_sdlc(
                    repo,
                    "state",
                    str(spec_file.relative_to(repo)),
                    "blocked",
                    "--reason",
                    "Scope change",
                    "--return-to",
                    "spec",
                    "--apply",
                ).returncode,
                0,
            )
            spec_file.write_text(
                spec_file.read_text(encoding="utf-8").replace("Need description.", "Updated need."),
                encoding="utf-8",
            )
            res2 = run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "resume", "--apply", "--json")
            self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
            r2p = json.loads(res2.stdout)
            self.assertEqual(r2p["to_status"], "proposed")
            text_res2 = spec_file.read_text(encoding="utf-8")
            self.assertIn("**Status:** proposed", text_res2)
            self.assertNotIn("**Approved commit:**", text_res2)
            self.assertNotIn("**Blocked:**", text_res2)

    def test_state_cancelled_and_invalid_transitions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-cancel", status="proposed")
            plan_file = write_plan(repo, "001-cancel", status="open")

            # Invalid transitions rejected with zero side effects
            for target, bad_state in [
                (spec_file, "open"),
                (spec_file, "resume"),
                (plan_file, "decision pending"),
                (plan_file, "proposed"),
                (spec_file, "nonexistent"),
            ]:
                before = target.read_text(encoding="utf-8")
                res = run_sdlc(repo, "state", str(target.relative_to(repo)), bad_state, "--apply", "--json")
                self.assertNotEqual(res.returncode, 0)
                self.assertFalse(json.loads(res.stdout)["ok"])
                self.assertEqual(target.read_text(encoding="utf-8"), before)

            # Cancel requires --reason
            self.assertNotEqual(
                run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "cancelled", "--apply", "--json").returncode,
                0,
            )

            # Cancel with --reason succeeds and updates .sdlc/index.md
            can = run_sdlc(
                repo,
                "state",
                str(spec_file.relative_to(repo)),
                "cancelled",
                "--reason",
                "Replaced by 002",
                "--apply",
                "--json",
            )
            self.assertEqual(can.returncode, 0, can.stdout + can.stderr)
            self.assertIn("**Status:** cancelled", spec_file.read_text(encoding="utf-8"))
            self.assertIn("— cancelled:** Replaced by 002", spec_file.read_text(encoding="utf-8"))
            self.assertIn("| 001-cancel | Sample Spec | cancelled |", (repo / ".sdlc" / "index.md").read_text(encoding="utf-8"))

            # Idempotent repeat cancel
            can2 = run_sdlc(
                repo,
                "state",
                str(spec_file.relative_to(repo)),
                "cancelled",
                "--reason",
                "Replaced by 002",
                "--apply",
                "--json",
            )
            self.assertEqual(can2.returncode, 0)
            self.assertFalse(json.loads(can2.stdout)["changed"])
            self.assertEqual(spec_file.read_text(encoding="utf-8").count("— cancelled:**"), 1)

            # Cannot transition out of cancelled
            out = run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "proposed", "--apply", "--json")
            self.assertNotEqual(out.returncode, 0)
            self.assertFalse(json.loads(out.stdout)["ok"])


class TestSdlcEvidence(unittest.TestCase):
    def test_evidence_dry_run_apply_template_creation_and_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-feat", status="proposed")
            app = run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "approved", "--apply", "--json")
            self.assertEqual(app.returncode, 0, app.stdout + app.stderr)
            ap = json.loads(app.stdout)
            c1 = ap["approved_commit"]
            c2 = ap["approval_commit"]

            # Make a delivery commit
            (repo / "src").mkdir()
            (repo / "src" / "app.py").write_text("def greet():\n    return 'hi'\n", encoding="utf-8")
            (repo / "test_app.py").write_text("assert True\n", encoding="utf-8")
            run_git(repo, "add", "src/app.py", "test_app.py")
            run_git(repo, "commit", "-m", "feat(T001-01): implement greet")
            d1 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()

            exec_path = repo / ".sdlc" / "specs" / "001-feat" / "execution.md"

            # Dry-run previews without creating execution.md
            dry = run_sdlc(repo, "evidence", ".sdlc/specs/001-feat", "--json")
            self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
            dp = json.loads(dry.stdout)
            self.assertEqual(dp["schema_version"], 1)
            self.assertTrue(dp["ok"])
            self.assertFalse(dp["applied"])
            self.assertTrue(dp["changed"])
            self.assertEqual(dp["approved_commit"], c1)
            self.assertEqual(dp["base_commit"], c2)
            self.assertEqual([c["sha"] for c in dp["delivery_commits"]], [d1])
            self.assertEqual(dp["changed_files"], ["src/app.py", "test_app.py"])
            self.assertFalse(exec_path.exists())

            # Text dry-run also succeeds
            txt_dry = run_sdlc(repo, "evidence", ".sdlc/specs/001-feat")
            self.assertEqual(txt_dry.returncode, 0, txt_dry.stderr)
            self.assertIn(c1, txt_dry.stdout)
            self.assertIn(d1, txt_dry.stdout)
            self.assertFalse(exec_path.exists())

            # Apply creates execution.md from template with all 5 frozen sections
            first = run_sdlc(repo, "evidence", ".sdlc/specs/001-feat", "--apply", "--json")
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            fp = json.loads(first.stdout)
            self.assertTrue(fp["applied"])
            self.assertTrue(fp["changed"])
            self.assertTrue(fp["created"])
            self.assertTrue(exec_path.is_file())
            content_first = exec_path.read_text(encoding="utf-8")
            for heading in (
                "## References",
                "## Checks",
                "## Acceptance criteria",
                "## Spec deviations",
                "## Pending items",
            ):
                self.assertIn(heading, content_first)
            self.assertIn(f"- **Approved commit:** {c1}", content_first)
            self.assertIn(f"- **Base commit:** {c2}", content_first)
            self.assertIn(d1, content_first)
            self.assertIn("- **Changed files:**", content_first)
            self.assertIn("`src/app.py`", content_first)
            self.assertIn("`test_app.py`", content_first)
            self.assertNotIn("@@", content_first)

            # Second --apply with no new commits is idempotent (changed: false)
            second = run_sdlc(repo, "evidence", ".sdlc/specs/001-feat", "--apply", "--json")
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
            sp = json.loads(second.stdout)
            self.assertTrue(sp["applied"])
            self.assertFalse(sp["changed"])
            self.assertFalse(sp["created"])
            self.assertEqual(exec_path.read_text(encoding="utf-8"), content_first)

    def test_evidence_append_preserves_prior_commits_checks_and_frozen_sections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec_file = write_spec(repo, "001-keep", status="proposed")
            app = run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "approved", "--apply", "--json")
            self.assertEqual(app.returncode, 0, app.stdout + app.stderr)
            ap = json.loads(app.stdout)
            c1 = ap["approved_commit"]
            c2 = ap["approval_commit"]

            # Seed an existing execution.md with prior commit, Checks rows, and custom sections
            exec_path = repo / ".sdlc" / "specs" / "001-keep" / "execution.md"
            exec_path.write_text(
                "# Code execution record — 001-keep\n\n"
                "**ID:** 001-keep · **Mode:** direct · **Status:** SUCCESS\n\n"
                "## References\n\n"
                f"- **Approved commit:** {c1}\n"
                f"- **Base commit:** {c2}\n"
                "- **Delivery commits:**\n"
                "  - T001-01: 111aaaa (SUCCESS)\n\n"
                "## Checks\n\n"
                "| Task | Command | Result | Exit code | Failure summary |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| T001-01 | `python3 -m unittest` | pass | 0 |  |\n"
                "| T001-01 | `python3 tools/lint.py` | fail | 1 | trailing space |\n\n"
                "## Acceptance criteria\n\n"
                "- **Covered:** AC-01\n"
                "- **Pending:** AC-02\n\n"
                "## Spec deviations\n\n"
                "- D-01 — Kept parser simple.\n\n"
                "## Pending items\n\n"
                "- T001-02 remaining.\n",
                encoding="utf-8",
            )

            # First new delivery commit
            (repo / "mod_a.py").write_text("A = 1\n", encoding="utf-8")
            run_git(repo, "add", "mod_a.py")
            run_git(repo, "commit", "-m", "feat(T001-02): add mod_a")
            d1 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()

            r1 = run_sdlc(repo, "evidence", ".sdlc/specs/001-keep", "--apply", "--json")
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertTrue(json.loads(r1.stdout)["changed"])
            text1 = exec_path.read_text(encoding="utf-8")
            self.assertIn("  - T001-01: 111aaaa (SUCCESS)", text1)
            self.assertIn(d1, text1)
            self.assertIn("`mod_a.py`", text1)
            self.assertIn("| T001-01 | `python3 -m unittest` | pass | 0 |  |", text1)
            self.assertIn("| T001-01 | `python3 tools/lint.py` | fail | 1 | trailing space |", text1)
            self.assertIn("- **Covered:** AC-01", text1)
            self.assertIn("- D-01 — Kept parser simple.", text1)
            self.assertIn("- T001-02 remaining.", text1)

            # Second new delivery commit appends without losing prior entries
            (repo / "mod_b.py").write_text("B = 2\n", encoding="utf-8")
            run_git(repo, "add", "mod_b.py")
            run_git(repo, "commit", "-m", "feat(T001-03): add mod_b")
            d2 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()

            r2 = run_sdlc(repo, "evidence", ".sdlc/specs/001-keep", "--apply", "--json")
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertTrue(json.loads(r2.stdout)["changed"])
            text2 = exec_path.read_text(encoding="utf-8")
            self.assertIn("  - T001-01: 111aaaa (SUCCESS)", text2)
            self.assertIn(d1, text2)
            self.assertIn(d2, text2)
            self.assertIn("`mod_a.py`", text2)
            self.assertIn("`mod_b.py`", text2)
            self.assertIn("| T001-01 | `python3 tools/lint.py` | fail | 1 | trailing space |", text2)

            # Repeat with no new commits -> changed: false
            r3 = run_sdlc(repo, "evidence", ".sdlc/specs/001-keep", "--apply", "--json")
            self.assertEqual(r3.returncode, 0)
            self.assertFalse(json.loads(r3.stdout)["changed"])
            self.assertEqual(exec_path.read_text(encoding="utf-8"), text2)

    def test_evidence_refuses_invalid_unapproved_out_of_root_and_symlink_targets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo, _ = create_temp_repo(tmp_path)
            outside = tmp_path / "outside"
            outside.mkdir()
            outside_exec = outside / "execution.md"
            outside_exec.write_text("sentinel\n", encoding="utf-8")

            # Unapproved spec must be refused with zero writes
            write_spec(repo, "001-unapproved", status="proposed")
            r_un = run_sdlc(repo, "evidence", ".sdlc/specs/001-unapproved", "--apply", "--json")
            self.assertNotEqual(r_un.returncode, 0)
            p_un = json.loads(r_un.stdout)
            self.assertEqual(p_un["schema_version"], 1)
            self.assertFalse(p_un["ok"])
            self.assertFalse((repo / ".sdlc" / "specs" / "001-unapproved" / "execution.md").exists())

            # Out-of-root path traversal refused
            r_trav = run_sdlc(repo, "evidence", "../outside", "--apply", "--json")
            self.assertNotEqual(r_trav.returncode, 0)
            self.assertEqual(json.loads(r_trav.stdout)["schema_version"], 1)
            self.assertFalse(json.loads(r_trav.stdout)["ok"])
            self.assertEqual(outside_exec.read_text(encoding="utf-8"), "sentinel\n")

            # Symlink escaping root for execution.md refused
            spec_ok = write_spec(repo, "002-sym", status="proposed")
            self.assertEqual(
                run_sdlc(repo, "state", str(spec_ok.relative_to(repo)), "approved", "--apply").returncode, 0
            )
            os.symlink(outside_exec, repo / ".sdlc" / "specs" / "002-sym" / "execution.md")
            r_sym = run_sdlc(repo, "evidence", ".sdlc/specs/002-sym", "--apply", "--json")
            self.assertNotEqual(r_sym.returncode, 0)
            self.assertFalse(json.loads(r_sym.stdout)["ok"])
            self.assertEqual(outside_exec.read_text(encoding="utf-8"), "sentinel\n")

    def test_evidence_supports_bug_and_plan_upstream_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            # Feature with approved spec + plan -> uses plan's Approved commit
            spec_file = write_spec(repo, "001-planned", status="proposed")
            plan_file = write_plan(repo, "001-planned", status="open")
            self.assertEqual(
                run_sdlc(repo, "state", str(spec_file.relative_to(repo)), "approved", "--apply").returncode, 0
            )
            plan_app = run_sdlc(
                repo, "state", str(plan_file.relative_to(repo)), "approved", "--apply", "--json"
            )
            self.assertEqual(plan_app.returncode, 0, plan_app.stdout + plan_app.stderr)
            plan_c1 = json.loads(plan_app.stdout)["approved_commit"]

            (repo / "feature.py").write_text("X = 1\n", encoding="utf-8")
            run_git(repo, "add", "feature.py")
            run_git(repo, "commit", "-m", "feat(T001-01): deliver planned feature")

            ev_feat = run_sdlc(repo, "evidence", ".sdlc/specs/001-planned", "--apply", "--json")
            self.assertEqual(ev_feat.returncode, 0, ev_feat.stdout + ev_feat.stderr)
            self.assertEqual(json.loads(ev_feat.stdout)["approved_commit"], plan_c1)

            # Bug workflow -> uses bug.md's Approved commit
            bug_file = write_bug(repo, "002-fixme", status="open")
            bug_app = run_sdlc(
                repo, "state", str(bug_file.relative_to(repo)), "approved", "--apply", "--json"
            )
            self.assertEqual(bug_app.returncode, 0, bug_app.stdout + bug_app.stderr)
            bug_c1 = json.loads(bug_app.stdout)["approved_commit"]

            (repo / "bugfix.py").write_text("FIXED = True\n", encoding="utf-8")
            run_git(repo, "add", "bugfix.py")
            run_git(repo, "commit", "-m", "fix(B002-01): resolve bug")

            ev_bug = run_sdlc(repo, "evidence", ".sdlc/bugs/002-fixme", "--apply", "--json")
            self.assertEqual(ev_bug.returncode, 0, ev_bug.stdout + ev_bug.stderr)
            ep_bug = json.loads(ev_bug.stdout)
            self.assertEqual(ep_bug["approved_commit"], bug_c1)
            self.assertEqual(ep_bug["changed_files"], ["bugfix.py"])


class TestSdlcJsonContract(unittest.TestCase):
    """The `--json` contract in docs/specs/cli-contract.md against what sdlc.py emits and defines."""

    CONTRACT = REPO_ROOT / "docs" / "specs" / "cli-contract.md"
    TYPES = {"string": str, "boolean": bool, "integer": int, "list": list, "null": type(None)}

    def names(self, label: str) -> list[str]:
        """The backticked names of the contract's '- <label>: ...' line."""
        lines = [ln for ln in self.CONTRACT.read_text(encoding="utf-8").splitlines() if ln.startswith(f"- {label}: ")]
        self.assertEqual(len(lines), 1, f"one '- {label}:' line in the contract")
        return re.findall(r"`([^`]+)`", lines[0].removeprefix(f"- {label}: "))

    def assert_shape(self, label: str, value: dict) -> None:
        """Same field names as the contract line, each value of a declared type."""
        line = next(ln for ln in self.CONTRACT.read_text(encoding="utf-8").splitlines() if ln.startswith(f"- {label}: "))
        declared = dict(re.findall(r"`([^`]+)` \(([^)]+)\)", line))
        self.assertEqual(set(value), set(declared), label)
        for name, types in declared.items():
            self.assertIsInstance(value[name], tuple(self.TYPES[t] for t in types.split(" or ")), f"{label}.{name}")

    def read(self, repo: Path, *args: str, code: int = 0) -> dict:
        proc = run_sdlc(repo, *args, "--json")
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def test_consumer_lists_validates_and_reads_status_from_json_alone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-sample", status="proposed")
            item = self.read(repo, "list")["items"][0]
            checked = self.read(repo, "check", item["id"])
            self.assertTrue(checked["ok"])
            self.assertEqual([a["status"] for a in checked["artifacts"] if a["kind"] == item["kind"]], ["proposed"])

    def test_refusals_are_objects_with_code_and_message(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            before = run_git(repo, "status", "--porcelain").stdout
            for args in (("new", "spec", "Bad Slug"), ("backlog", "none"), ("check", "999"),
                         ("state", "999", "approved"), ("evidence", "999"), ("round", "999")):
                payload = self.read(repo, *args, code=1)
                self.assert_shape("Refusal", payload)
                self.assertFalse(payload["ok"])
                for error in payload["errors"]:
                    self.assert_shape("Refusal entry", error)
                    self.assertEqual(error["code"], "REFUSED")
                text = run_sdlc(repo, *args)
                self.assertEqual(text.stderr, f"ERROR: {payload['errors'][0]['message']}\n")
            self.assertEqual(run_git(repo, "status", "--porcelain").stdout, before)

    def test_refused_approval_changes_no_file(self) -> None:
        hooks = {
            "C1": ("pre-commit", "#!/bin/sh\nexit 1\n"),
            "C2": ("commit-msg", '#!/bin/sh\n! grep -q ": approve " "$1"\n'),
        }
        for (commit, (name, script)), staged in itertools.product(hooks.items(), (False, True)):
            with self.subTest(rejects=commit, staged=staged), tempfile.TemporaryDirectory() as tmp:
                repo, _ = create_temp_repo(Path(tmp))
                spec = write_spec(repo, "001-sample", status="proposed")
                if staged:  # a staged version and a later unstaged edit must both survive
                    run_git(repo, "add", str(spec))
                    spec.write_text(spec.read_text(encoding="utf-8") + "\nLater edit.\n", encoding="utf-8")
                hook = repo / ".git" / "hooks" / name
                hook.write_text(script, encoding="utf-8")
                hook.chmod(0o755)

                def snapshot() -> tuple:
                    return (
                        spec.read_bytes(),
                        (repo / ".sdlc" / "index.md").exists(),
                        run_git(repo, "status", "--porcelain", "-uall").stdout,
                        run_git(repo, "ls-files", "-s").stdout,
                        run_git(repo, "rev-parse", "HEAD").stdout,
                    )

                before = snapshot()
                payload = self.read(repo, "state", "001", "approved", "--apply", code=1)
                self.assertEqual(payload["errors"][0]["code"], "REFUSED")
                self.assertIn(commit, payload["errors"][0]["message"])
                self.assertEqual(snapshot(), before)

    def test_payload_fields_match_the_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-sample", status="approved")
            front = repo / ".sdlc" / "backlog" / "checkout.md"
            front.parent.mkdir(parents=True)
            front.write_text("# Checkout\n\n## Objective\n\nSell.\n\n## Items\n\n### cart\n\nText.\n", encoding="utf-8")

            listed = self.read(repo, "list")
            self.assert_shape("`list` payload", listed)
            self.assert_shape("`list` item", listed["items"][0])

            checked = self.read(repo, "check", "001", code=1)
            self.assert_shape("`check` payload", checked)
            self.assert_shape("`check` artifact", checked["artifacts"][0])
            self.assert_shape("Check finding", checked["errors"][0])

            fronts = self.read(repo, "backlog")
            self.assert_shape("`backlog` payload", fronts)
            self.assert_shape("`backlog` front", fronts["fronts"][0])
            one = self.read(repo, "backlog", "checkout")
            self.assert_shape("`backlog <front>` payload", one)
            self.assert_shape("`backlog <front>` item", one["items"][0])

            front.write_text("# Checkout\n", encoding="utf-8")
            self.assert_shape("Structure finding", self.read(repo, "check", ".sdlc/backlog/checkout.md", code=1)["errors"][0])

    def test_frozen_values_match_sdlc(self) -> None:
        self.assertEqual(self.names("`schema_version`"), [str(sdlc_module.SCHEMA_VERSION)])
        for kind, statuses in sdlc_module.CONTRACT_STATUS_ORDER.items():
            self.assertEqual(self.names(f"`{kind}.md` status"), list(statuses))
        self.assertEqual(set(self.names("`review.md` status")), set(sdlc_module.REVIEW_STATUSES))
        self.assertEqual(set(self.names("`review.md` result")), set(sdlc_module.REVIEW_RESULTS))
        self.assertEqual(set(self.names("`review.md` self-review")), set(sdlc_module.SELF_REVIEW_VALUES))
        self.assertEqual(set(self.names("`execution.md` status")), set(sdlc_module.EXECUTION_STATUSES))
        self.assertEqual(set(self.names("Return stages")), set(sdlc_module.RETURN_STAGES))
        for kind, headers in sdlc_module.REQUIRED_HEADERS.items():
            self.assertEqual(self.names(f"`{kind}.md` headers"), list(headers))
        self.assertEqual(self.names("Optional headers"), list(sdlc_module.OPTIONAL_HEADERS))
        self.assertEqual(self.names("`review.md` marker"), [f"{sdlc_module.PENDING_ROUND_PREFIX}N"])
        self.assertEqual(self.names("Artifact kinds"), list(sdlc_module.ARTIFACT_KINDS))
        self.assertEqual(self.names("Front states"), list(sdlc_module.FRONT_STATES))
        self.assertEqual(self.names("Backlog item states"), list(sdlc_module.BACKLOG_ITEM_STATES))
        self.assertEqual(self.names("Tool paths"), [f"{sdlc_module.BACKLOG_DIR}/<front>.md", sdlc_module.INDEX_FILE])
        self.assertEqual(set(self.names("Artifact files")), set(sdlc_module.ARTIFACT_FILES))
        self.assertEqual(self.names("Item folders"), [f".sdlc/{d}/" for d in sdlc_module.ITEM_DIRS])
        self.assertEqual(run_sdlc(REPO_ROOT, "check", "docs/specs/cli-contract.md").returncode, 0)


class TestSdlcStaticHygiene(unittest.TestCase):
    def test_sdlc_script_ast_scanner_hygiene(self) -> None:
        source = SDLC_SCRIPT.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(SDLC_SCRIPT))

        forbidden_modules = {
            "urllib",
            "http",
            "socket",
            "requests",
            "httpx",
            "aiohttp",
            "ftplib",
            "smtplib",
            "telnetlib",
            "xmlrpc",
        }
        forbidden_builtins = {"eval", "exec", "compile", "__import__"}
        forbidden_os_attrs = {"system", "popen", "environ", "getenv"}
        forbidden_subprocess_attrs = {"Popen", "call", "check_call", "check_output"}

        subprocess_run_calls: list[tuple[str | None, ast.Call]] = []

        class Visitor(ast.NodeVisitor):
            def __init__(self) -> None:
                self.func_stack: list[str] = []

            def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
                self.func_stack.append(node.name)
                self.generic_visit(node)
                self.func_stack.pop()

            def visit_Import(self, node: ast.Import) -> None:
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    assert top not in forbidden_modules, f"Forbidden import: {alias.name}"
                self.generic_visit(node)

            def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
                if node.module:
                    top = node.module.split(".")[0]
                    assert top not in forbidden_modules, f"Forbidden import from: {node.module}"
                self.generic_visit(node)

            def visit_Attribute(self, node: ast.Attribute) -> None:
                if isinstance(node.value, ast.Name):
                    if node.value.id == "os" and node.attr in forbidden_os_attrs:
                        raise AssertionError(f"Forbidden os.{node.attr} usage")
                    if node.value.id == "subprocess" and node.attr in forbidden_subprocess_attrs:
                        raise AssertionError(f"Forbidden subprocess.{node.attr} usage")
                self.generic_visit(node)

            def visit_Constant(self, node: ast.Constant) -> None:
                if isinstance(node.value, str) and ".env" in node.value:
                    raise AssertionError(f"Forbidden .env string literal: {node.value!r}")
                self.generic_visit(node)

            def visit_Call(self, node: ast.Call) -> None:
                # Reject shell=True anywhere
                for kw in node.keywords:
                    if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        raise AssertionError("Forbidden shell=True call")

                if isinstance(node.func, ast.Name) and node.func.id in forbidden_builtins:
                    raise AssertionError(f"Forbidden builtin call: {node.func.id}")

                if (
                    isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "subprocess"
                    and node.func.attr == "run"
                ):
                    current_fn = self.func_stack[-1] if self.func_stack else None
                    subprocess_run_calls.append((current_fn, node))

                self.generic_visit(node)

        Visitor().visit(tree)

        self.assertEqual(
            len(subprocess_run_calls),
            1,
            f"Expected strictly 1 subprocess.run call, found {len(subprocess_run_calls)}",
        )
        fn_name, call_node = subprocess_run_calls[0]
        self.assertEqual(fn_name, "run_git")

        # Verify shell=False keyword argument
        shell_kws = [kw for kw in call_node.keywords if kw.arg == "shell"]
        self.assertEqual(len(shell_kws), 1)
        self.assertIsInstance(shell_kws[0].value, ast.Constant)
        self.assertIs(shell_kws[0].value.value, False)

        # Verify first argument is a list starting with literal "git"
        self.assertGreaterEqual(len(call_node.args), 1)
        first_arg = call_node.args[0]
        self.assertIsInstance(first_arg, ast.List)
        self.assertGreaterEqual(len(first_arg.elts), 1)
        self.assertIsInstance(first_arg.elts[0], ast.Constant)
        self.assertEqual(first_arg.elts[0].value, "git")


class TestSdlcEndToEndWorkflow(unittest.TestCase):
    def test_full_feature_lifecycle_spec_code_review(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))

            # 1. Triage via sdlc list (read-only)
            ls0 = run_sdlc_cli(repo, "list", "--json")
            self.assertEqual(ls0.returncode, 0, ls0.stderr)
            self.assertEqual(json.loads(ls0.stdout)["items"], [])

            # 2. Spec creation via sdlc new (ID and branch chosen automatically)
            created = run_sdlc_cli(
                repo, "new", "spec", "hello-world", "--title", "Hello World", "--apply", "--json"
            )
            self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
            cp = json.loads(created.stdout)
            item_id = cp["id"]
            branch = cp["branch"]
            spec_rel = cp["artifact"]
            folder_rel = cp["folder"]
            self.assertEqual(item_id, "001-hello-world")
            self.assertEqual(branch, "feature/001-hello-world")
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), branch)
            self.assertIn(item_id, (repo / ".sdlc" / "index.md").read_text(encoding="utf-8"))

            # Complete the spec by resolving ## Open items
            spec_path = repo / spec_rel
            fill_scaffold(spec_path)

            # Check spec stage passes, code stage still blocked before approval
            self.assertEqual(run_sdlc_cli(repo, "check", folder_rel, "--stage", "spec", "--json").returncode, 0)
            self.assertNotEqual(run_sdlc_cli(repo, "check", folder_rel, "--stage", "code", "--json").returncode, 0)

            # 3. Approve spec via sdlc state (automated C1 -> C2 commits + index sync)
            approved = run_sdlc_cli(repo, "state", spec_rel, "approved", "--apply", "--json")
            self.assertEqual(approved.returncode, 0, approved.stdout + approved.stderr)
            ap = json.loads(approved.stdout)
            c1 = ap["approved_commit"]
            c2 = ap["approval_commit"]
            self.assertTrue(c1 and c2 and c1 != c2)
            self.assertIn(f"| {item_id} | Hello World | approved |", (repo / ".sdlc" / "index.md").read_text(encoding="utf-8"))

            # 4. Code stage precondition passes
            chk_code = run_sdlc_cli(repo, "check", folder_rel, "--stage", "code", "--json")
            self.assertEqual(chk_code.returncode, 0, chk_code.stdout + chk_code.stderr)

            # Deliver implementation commit locally
            (repo / "hello.py").write_text("def hello():\n    return 'hello world'\n", encoding="utf-8")
            run_git(repo, "add", "hello.py")
            run_git(repo, "commit", "-m", "feat(T001-01): add hello module")
            d1 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()

            # Collect evidence into execution.md via sdlc evidence --apply
            ev = run_sdlc_cli(repo, "evidence", folder_rel, "--apply", "--json")
            self.assertEqual(ev.returncode, 0, ev.stdout + ev.stderr)
            ep = json.loads(ev.stdout)
            self.assertTrue(ep["ok"])
            self.assertTrue(ep["applied"])
            self.assertTrue(ep["changed"])
            self.assertEqual(ep["approved_commit"], c1)
            self.assertEqual(ep["base_commit"], c2)
            self.assertEqual([c["sha"] for c in ep["delivery_commits"]], [d1])
            self.assertEqual(ep["changed_files"], ["hello.py"])

            # Idempotent evidence re-run
            ev2 = run_sdlc_cli(repo, "evidence", folder_rel, "--apply", "--json")
            self.assertEqual(ev2.returncode, 0)
            self.assertFalse(json.loads(ev2.stdout)["changed"])

            # 5. Review stage precondition passes (validates spec.md + execution.md)
            chk_review = run_sdlc_cli(repo, "check", folder_rel, "--stage", "review", "--json")
            self.assertEqual(chk_review.returncode, 0, chk_review.stdout + chk_review.stderr)
            rp = json.loads(chk_review.stdout)
            self.assertTrue(rp["ok"])
            kinds = {a["kind"] for a in rp["artifacts"]}
            self.assertEqual(kinds, {"spec", "execution"})

            # Index is already synced -> sdlc list --apply is a no-op
            ls_final = run_sdlc_cli(repo, "list", "--apply", "--json")
            self.assertEqual(ls_final.returncode, 0)
            self.assertFalse(json.loads(ls_final.stdout)["changed"])


class TestSdlcNewChangeAndIds(unittest.TestCase):
    def _seed(self, repo: Path) -> None:
        write_spec(repo, "001-existing", status="approved", approved_commit="1111111")
        write_bug(repo, "002-existing-bug")
        (repo / ".sdlc" / "backlog.md").write_text(
            "# Backlog\n\n- **003-planned-item:** Planned work\n", encoding="utf-8"
        )
        change = repo / ".sdlc" / "changes" / "004-old-tweak"
        change.mkdir(parents=True)
        (change / "execution.md").write_text("# Code execution record — 004-old-tweak\n", encoding="utf-8")
        run_git(repo, "add", ".")
        run_git(repo, "commit", "-m", "docs: seed items")
        run_git(repo, "push", "origin", "main")

    def test_new_change_accepts_external_ids_and_creates_record(self) -> None:
        for given in ("PROJ-123", "v1.2_a", "BUG-45", "a"):
            with self.subTest(given=given), tempfile.TemporaryDirectory() as tmp:
                repo, _ = create_temp_repo(Path(tmp))
                dry = run_sdlc(repo, "new", "change", "--id", given, "--json")
                self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
                dp = json.loads(dry.stdout)
                self.assertEqual(dp["id"], given)
                self.assertEqual(dp["branch"], f"change/{given}")
                self.assertFalse((repo / ".sdlc" / "changes").exists())
                res = run_sdlc(repo, "new", "change", "--id", given, "--apply", "--json")
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                folder = repo / ".sdlc" / "changes" / given
                text = (folder / "execution.md").read_text(encoding="utf-8")
                self.assertIn(f"**ID:** {given} ·", text)
                self.assertIn("## Instruction", text)
                self.assertIn("**Approved commit:** none", text)
                self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), f"change/{given}")
                head = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
                self.assertIn(f"**Base commit:** {head}", text)
                self.assertFalse((repo / ".sdlc" / "index.md").exists())

    def test_new_change_with_slug_and_next_free_nnn_across_four_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            self._seed(repo)
            res = run_sdlc(repo, "new", "change", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(json.loads(res.stdout)["id"], "005")
            self.assertTrue((repo / ".sdlc" / "changes" / "005" / "execution.md").is_file())
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: record 005")
            run_git(repo, "checkout", "main")
            res2 = run_sdlc(repo, "new", "change", "tweak-copy", "--id", "PROJ-9", "--apply", "--json")
            self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
            p2 = json.loads(res2.stdout)
            self.assertEqual(p2["id"], "PROJ-9-tweak-copy")
            self.assertEqual(p2["branch"], "change/PROJ-9-tweak-copy")

    def test_new_spec_and_bug_accept_external_id_and_still_require_slug(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            res = run_sdlc(repo, "new", "spec", "widget", "--id", "PROJ-1", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(json.loads(res.stdout)["id"], "PROJ-1-widget")
            self.assertTrue((repo / ".sdlc" / "specs" / "PROJ-1-widget" / "spec.md").is_file())
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: add")
            run_git(repo, "checkout", "main")
            noslug = run_sdlc(repo, "new", "bug", "--json")
            self.assertNotEqual(noslug.returncode, 0)
            self.assertFalse(json.loads(noslug.stdout)["ok"])

    def test_new_refuses_malformed_and_used_ids_without_side_effects(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            self._seed(repo)
            bad = ["-a", "a..b", "a.", "x" * 17, "a b", "a/b", "_a", "001", "004", "002-existing-bug", "PROJ?1"]
            for given in bad:
                with self.subTest(given=given):
                    res = run_sdlc(repo, "new", "change", f"--id={given}", "--apply", "--json")
                    self.assertNotEqual(res.returncode, 0, given)
                    self.assertFalse(json.loads(res.stdout)["ok"])
                    self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "main")
                    self.assertEqual(run_git(repo, "status", "--porcelain").stdout.strip(), "")
                    self.assertEqual(
                        sorted(p.name for p in (repo / ".sdlc" / "changes").iterdir()), ["004-old-tweak"]
                    )
            ok16 = run_sdlc(repo, "new", "change", "--id", "a" * 16, "--json")
            self.assertEqual(ok16.returncode, 0, ok16.stdout + ok16.stderr)

    def test_id_prefix_is_never_read_as_a_kind(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            res = run_sdlc(repo, "new", "change", "--id", "BUG-45", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue((repo / ".sdlc" / "changes" / "BUG-45" / "execution.md").is_file())
            self.assertFalse((repo / ".sdlc" / "bugs").exists())


FRONT = """# BACKLOG — checkout

**Updated:** 2026-12-23

## Objective

Let buyers pay.

## Items

### add-cart

- **Key:** PROJ-7

The cart keeps items between visits.

### fix-total

Total ignores discounts.

```
not a heading
```

### later-idea
"""


def seed_front(repo: Path, name: str = "checkout", text: str = FRONT) -> Path:
    """Write a front file and put it on origin/main."""
    front = repo / ".sdlc" / "backlog" / f"{name}.md"
    front.parent.mkdir(parents=True, exist_ok=True)
    front.write_bytes(text.encode("utf-8"))
    run_git(repo, "add", str(front))
    run_git(repo, "commit", "-m", f"docs: front {name}")
    run_git(repo, "push", "origin", "HEAD:main")
    return front


def new_from(repo: Path, kind: str, ref: str, *extra: str) -> subprocess.CompletedProcess[str]:
    return run_sdlc(repo, "new", kind, "--from-backlog", ref, *extra, "--json")


def worktree_snapshot(repo: Path) -> tuple[str, str, str, str]:
    """Everything a refusal must leave untouched."""
    return (
        run_git(repo, "status", "--porcelain", "--untracked-files=all").stdout,
        run_git(repo, "branch", "--list").stdout,
        run_git(repo, "rev-parse", "HEAD").stdout,
        "".join(p.read_text(encoding="utf-8") for p in sorted((repo / ".sdlc").rglob("*.md"))),
    )


class TestSdlcNewFromBacklog(unittest.TestCase):
    def assert_refused(self, repo: Path, ref: str, reason: str) -> None:
        for extra in ((), ("--apply",)):
            before = worktree_snapshot(repo)
            res = new_from(repo, "spec", ref, *extra)
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn(reason, res.stdout)
            self.assertEqual(worktree_snapshot(repo), before)

    def test_spec_takes_key_bug_takes_next_number(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            front = seed_front(repo)
            dry = new_from(repo, "spec", "PROJ-7")
            self.assertEqual(dry.returncode, 0, dry.stdout)
            self.assertEqual(json.loads(dry.stdout)["id"], "PROJ-7-add-cart")
            self.assertEqual(front.read_bytes(), FRONT.encode())

            res = new_from(repo, "spec", "PROJ-7", "--apply")
            self.assertEqual(res.returncode, 0, res.stdout)
            spec = (repo / ".sdlc/specs/PROJ-7-add-cart/spec.md").read_text(encoding="utf-8")
            self.assertIn("## Origin\n\n[checkout/add-cart](../../backlog/checkout.md#add-cart)\n", spec)
            self.assertIn("# SPEC — Add cart", spec)
            self.assertEqual(
                front.read_text(encoding="utf-8"),
                FRONT.replace("- **Key:** PROJ-7\n", "- **Key:** PROJ-7\n- **ID:** PROJ-7\n"),
            )
            index = (repo / ".sdlc/index.md").read_text(encoding="utf-8")
            self.assertIn("| PROJ-7-add-cart | Add cart | proposed | checkout |", index)

    def test_key_alone_finds_the_item(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            seed_front(repo)
            seed_front(repo, "other", "# BACKLOG — other\n\n## Objective\n\nShip.\n\n## Items\n\n### ship-it\n")
            for kind in ("spec", "bug"):
                res = new_from(repo, kind, "PROJ-7")
                self.assertEqual(res.returncode, 0, res.stdout)
                self.assertEqual(json.loads(res.stdout)["front_item"], "checkout/add-cart")
            by_name = new_from(repo, "spec", "checkout/add-cart")
            self.assertEqual(json.loads(by_name.stdout)["id"], "PROJ-7-add-cart", by_name.stdout)
            text = run_sdlc(repo, "new", "bug", "--from-backlog", "PROJ-7").stdout
            self.assertIn("item: checkout/add-cart", text)
            # The front is found on origin/<base> even when this branch does not carry it.
            run_git(repo, "checkout", "-q", "-b", "old", "HEAD~2")
            res = new_from(repo, "bug", "PROJ-7", "--apply")
            self.assertEqual(res.returncode, 0, res.stdout)
            self.assertEqual(json.loads(res.stdout)["id"], "PROJ-7-add-cart")

    def test_key_refusals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            front = seed_front(repo)
            self.assert_refused(repo, "PROJ-8", "No backlog item has Key 'PROJ-8'")
            front.write_text(FRONT + "\n### only-local\n- **Key:** LOC-1\n", encoding="utf-8")
            self.assert_refused(repo, "LOC-1", "not in the front file on origin/main")
            front.write_text(FRONT + "\n### later-idea\n", encoding="utf-8")
            self.assert_refused(repo, "PROJ-7", "is repeated")
            self.assert_refused(repo, "PROJ-8", "is repeated")
            front.write_bytes(FRONT.encode())
            seed_front(repo, "payments", "# BACKLOG — payments\n\n## Objective\n\nPay.\n\n## Items\n\n### pay\n- **Key:** PROJ-7\n")
            self.assert_refused(repo, "PROJ-7", "checkout/add-cart, payments/pay")

    def test_bug_records_origin_header_and_next_free_number(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            front = seed_front(repo)
            res = new_from(repo, "bug", "checkout/fix-total", "--title", "Wrong total", "--apply")
            self.assertEqual(res.returncode, 0, res.stdout)
            bug = (repo / ".sdlc/bugs/001-fix-total/bug.md").read_text(encoding="utf-8")
            self.assertIn("**Origin:** [checkout/fix-total](../../backlog/checkout.md#fix-total)\n", bug)
            self.assertEqual(
                front.read_text(encoding="utf-8"),
                FRONT.replace("### fix-total\n", "### fix-total\n- **ID:** 001\n"),
            )
            self.assertFalse((repo / ".sdlc/index.md").exists())
            plain = run_sdlc(repo, "new", "bug", "other", "--apply", "--json")
            self.assertEqual(json.loads(plain.stdout)["id"], "002-other")
            self.assertNotIn("**Origin:**", (repo / ".sdlc/bugs/002-other/bug.md").read_text(encoding="utf-8"))

    def test_crlf_front_keeps_its_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            crlf = FRONT.replace("\n", "\r\n")
            front = seed_front(repo, text=crlf)
            res = new_from(repo, "spec", "checkout/later-idea", "--apply")
            self.assertEqual(res.returncode, 0, res.stdout)
            self.assertEqual(
                front.read_bytes(), crlf.replace("### later-idea\r\n", "### later-idea\r\n- **ID:** 001\r\n").encode()
            )

    def test_refusals_have_no_side_effect(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            front = seed_front(repo)
            self.assert_refused(repo, "nope/add-cart", "Unknown front")
            self.assert_refused(repo, "checkout/nope", "Unknown item")
            self.assert_refused(repo, "checkout/not-an-item", "Unknown item")
            self.assert_refused(repo, "checkout", "<front>/<item>")
            self.assert_refused(repo, "../x/add-cart", "<front>/<item>")

            local = FRONT + "\n### only-local\n"
            front.write_text(local, encoding="utf-8")
            self.assert_refused(repo, "checkout/only-local", "not in the front file on origin/main")
            front.write_text(FRONT + "\n### later-idea\n", encoding="utf-8")
            self.assert_refused(repo, "checkout/later-idea", "is repeated")
            front.write_bytes(FRONT.encode())

            self.assertEqual(new_from(repo, "spec", "PROJ-7", "--apply").returncode, 0)
            self.assert_refused(repo, "PROJ-7", "already has an ID")

    def test_id_recorded_on_another_branch_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            front = seed_front(repo)
            run_git(repo, "checkout", "-b", "elsewhere")
            front.write_text(FRONT.replace("### later-idea\n", "### later-idea\n- **ID:** 009\n"), encoding="utf-8")
            run_git(repo, "commit", "-am", "docs: recorded elsewhere")
            run_git(repo, "push", "origin", "elsewhere")
            run_git(repo, "checkout", "main")
            run_git(repo, "branch", "-D", "elsewhere")
            self.assert_refused(repo, "checkout/later-idea", "origin/elsewhere")

    def test_flag_conflicts_and_missing_template_marker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            seed_front(repo)
            for args in (
                ("new", "spec", "a-slug", "--from-backlog", "PROJ-7"),
                ("new", "spec", "--from-backlog", "PROJ-7", "--id", "5"),
                ("new", "change", "--from-backlog", "PROJ-7"),
            ):
                res = run_sdlc(repo, *args, "--apply", "--json")
                self.assertNotEqual(res.returncode, 0, res.stdout)
                self.assertIn("--from-backlog", res.stdout)
            for kind in ("spec", "bug"):
                before = worktree_snapshot(repo)
                with mock.patch.object(sdlc_module, "read_template", return_value="# no marker\n"):
                    res = new_from(repo, kind, "PROJ-7", "--apply")
                self.assertNotEqual(res.returncode, 0, res.stdout)
                self.assertIn("marker", res.stdout)
                self.assertEqual(worktree_snapshot(repo), before)


def make_ready(artifact: Path) -> None:
    """Fill the scaffold enough to pass the readiness gate and the format rules."""
    fill_scaffold(artifact)


def commit_files(repo: Path, rev: str) -> list[str]:
    return sorted(run_git(repo, "show", "--name-only", "--format=", rev).stdout.split())


class TestSdlcApprovalCarriesTheItemId(unittest.TestCase):
    def test_c1_holds_the_artifact_and_id_line(self) -> None:
        for kind, ref, folder, extra in (
            ("spec", "PROJ-7", "specs/PROJ-7-add-cart", [".sdlc/index.md"]),
            ("bug", "checkout/fix-total", "bugs/001-fix-total", []),
        ):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                repo, _ = create_temp_repo(Path(tmp))
                seed_front(repo)
                self.assertEqual(new_from(repo, kind, ref, "--apply").returncode, 0)
                artifact = repo / ".sdlc" / folder / f"{kind}.md"
                make_ready(artifact)
                res = run_sdlc(repo, "state", str(artifact.relative_to(repo)), "approved", "--apply", "--json")
                self.assertEqual(res.returncode, 0, res.stdout)
                rel = f".sdlc/{folder}/{kind}.md"
                self.assertEqual(commit_files(repo, "HEAD~1"), sorted([rel, ".sdlc/backlog/checkout.md"]))
                self.assertEqual(commit_files(repo, "HEAD"), sorted([rel, *extra]))
                self.assertEqual(run_git(repo, "status", "--porcelain").stdout, "")

    def test_each_item_approved_before_the_next_is_created(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            seed_front(repo)
            for kind, ref, folder in (
                ("spec", "PROJ-7", "specs/PROJ-7-add-cart"),
                ("bug", "checkout/fix-total", "bugs/001-fix-total"),
            ):
                made = new_from(repo, kind, ref, "--apply")
                self.assertEqual(made.returncode, 0, made.stdout)
                artifact = repo / ".sdlc" / folder / f"{kind}.md"
                make_ready(artifact)
                res = run_sdlc(repo, "state", str(artifact.relative_to(repo)), "approved", "--apply", "--json")
                self.assertEqual(res.returncode, 0, res.stdout)
                self.assertEqual(run_git(repo, "status", "--porcelain").stdout, "")

    def test_committed_artifact_with_pending_id_line_still_commits_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            seed_front(repo)
            self.assertEqual(new_from(repo, "spec", "PROJ-7", "--apply").returncode, 0)
            rel = ".sdlc/specs/PROJ-7-add-cart/spec.md"
            make_ready(repo / rel)
            run_git(repo, "add", rel)
            run_git(repo, "commit", "-m", "docs: draft")
            res = run_sdlc(repo, "state", rel, "approved", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout)
            self.assertEqual(commit_files(repo, "HEAD~1"), [".sdlc/backlog/checkout.md"])
            self.assertEqual(run_git(repo, "status", "--porcelain", "--", ".sdlc/backlog").stdout, "")

    def test_other_front_change_stops_before_any_commit(self) -> None:
        for edit in (lambda t: t + "\nmore text\n", lambda t: t.replace("### later-idea\n", "### later-idea\n- **ID:** 002\n")):
            with self.subTest(), tempfile.TemporaryDirectory() as tmp:
                repo, _ = create_temp_repo(Path(tmp))
                front = seed_front(repo)
                self.assertEqual(new_from(repo, "spec", "PROJ-7", "--apply").returncode, 0)
                make_ready(repo / ".sdlc/specs/PROJ-7-add-cart/spec.md")
                front.write_text(edit(front.read_text(encoding="utf-8")), encoding="utf-8")
                for extra in ((), ("--apply",)):
                    before = worktree_snapshot(repo)
                    res = run_sdlc(repo, "state", "PROJ-7", "approved", *extra, "--json")
                    self.assertNotEqual(res.returncode, 0, res.stdout)
                    self.assertIn(".sdlc/backlog/checkout.md", res.stdout)
                    self.assertEqual(worktree_snapshot(repo), before)


def view(repo: Path, *args: str) -> dict:
    res = run_sdlc(repo, "backlog", *args, "--json")
    assert res.returncode == 0, res.stdout
    return json.loads(res.stdout)


def item_states(payload: dict) -> list[tuple[str, str | None, str]]:
    return [(item["name"], item["id"], item["state"]) for item in payload["items"]]


def deliver(repo: Path, folder: str, result: str = "pass") -> None:
    """Put a review.md for the item on origin/main."""
    review = repo / ".sdlc" / folder / "review.md"
    review.parent.mkdir(parents=True, exist_ok=True)
    review.write_text(f"# REVIEW\n\n**Source:** x · **Result:** {result}\n", encoding="utf-8")
    run_git(repo, "add", str(review))
    run_git(repo, "commit", "-m", "docs: review")
    run_git(repo, "push", "origin", "HEAD:main")


VALID = "# BACKLOG — p\n\n## Objective\n\nSell.\n\n## Items\n\n"


def check_front(repo: Path, text: str) -> subprocess.CompletedProcess[str]:
    front = repo / ".sdlc" / "backlog" / "p.md"
    front.parent.mkdir(parents=True, exist_ok=True)
    front.write_text(text, encoding="utf-8")
    return run_sdlc(repo, "check", ".sdlc/backlog/p.md", "--json")


class TestFrontCheck(unittest.TestCase):
    def test_valid_fronts_pass(self) -> None:
        template = (Path(sdlc_module.TEMPLATES_DIR) / "backlog.md").read_text(encoding="utf-8")
        key_placeholder = "<task ID from the source or the command's numbering, only when there is one>"
        self.assertIn(key_placeholder, template)
        filled = template.replace("<item-title>", "add-cart").replace(key_placeholder, "PROJ-7")
        for _ in range(3):
            filled = re.sub(r"<(?!!)[^<>\n]*>", "text", filled)
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            for text in (
                filled,
                FRONT,
                FRONT.replace("\n", "\r\n"),
                VALID,
                VALID + "### one\n\n- **Key:** A-1\n- **ID:** A-1\n\n#### detail\n\n`<!--` and ```x``` are literal.\n"
                "\n```sh\n# comment\n```\n\n<!-- note -->\n",
            ):
                with self.subTest(text=text):
                    res = check_front(repo, text)
                    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_each_broken_rule_names_line_and_reason(self) -> None:
        one = VALID + "### one\n"  # the item heading is line 9
        cases = [
            ("## Objective\n\nx\n\n## Items\n", 1, "title"),
            ("# B\n\n## Items\n", 1, "## Objective"),
            ("# B\n\n## Objective\n\n<!-- later -->\n\n## Items\n", 3, "empty"),
            ("# B\n\n## Objective\n\nx\n", 1, "## Items"),
            (VALID + "## Notes\n", 9, "neither"),
            (VALID + "## Objective\n", 9, "neither"),
            (one + "\n## why\n", 11, "neither"),
            (one + "###two\n", 10, "neither"),
            (one + "\n##Items\n", 11, "neither"),
            ("# B\n\n## Objective\n\nx\n### early\n\n## Items\n", 6, "neither"),
            (one + "\n```\n### two\n```\n", 12, "code block or HTML comment"),
            (one + "\n<!--\n### two\n-->\n", 12, "code block or HTML comment"),
            (VALID + "### Add Cart\n", 9, "kebab-case"),
            (one + "\n### one\n", 11, "repeated"),
            (one + "\nText.\n- **Key:** A-1\n", 12, "directly under"),
            (one + "- **Key:** A-1\n\n- **ID:** A-1\n", 12, "directly under"),
            ("# B\n\n## Objective\n\n- **ID:** 1\n\n## Items\n", 5, "directly under"),
            (one + "- **Key:**\n", 10, "empty"),
            (one + "- **ID:**  \n", 10, "empty"),
            (one + "- **Key:** a b\n", 10, "invalid"),
            (one + "- **ID:** a..b\n", 10, "invalid"),
            (one + "- **Key:** A-1\n- **Key:** A-2\n", 11, "more than one"),
            (one + "- **Key:** A-1\n\n### two\n- **ID:** A-1\n", 13, "already used"),
            (one + "\n```\nopen\n", 11, "never closed"),
            (one + "\n~~~~\n~~~\n", 11, "never closed"),
            (one + "\ntext <!-- open\n", 11, "never closed"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            for text, line, reason in cases:
                with self.subTest(text=text):
                    res = check_front(repo, text)
                    self.assertNotEqual(res.returncode, 0, res.stdout)
                    errors = json.loads(res.stdout)["errors"]
                    self.assertTrue(
                        any(e["message"].startswith(f"line {line}: ") and reason in e["message"] for e in errors),
                        errors,
                    )

    def test_view_and_new_refuse_with_the_same_messages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            front = seed_front(repo)
            front.write_text(FRONT + "\n## Notes\n", encoding="utf-8")
            expected = json.loads(run_sdlc(repo, "check", ".sdlc/backlog/checkout.md", "--json").stdout)["errors"]
            self.assertTrue(expected)
            before = worktree_snapshot(repo)
            results = [
                run_sdlc(repo, "backlog", "checkout", "--json"),
                run_sdlc(repo, "backlog", "--json"),
                new_from(repo, "spec", "PROJ-7"),
                new_from(repo, "spec", "PROJ-7", "--apply"),
            ]
            for res in results:
                self.assertNotEqual(res.returncode, 0, res.stdout)
                self.assertEqual(json.loads(res.stdout)["errors"], expected)
            self.assertIn("(.sdlc/backlog/checkout.md): line ", run_sdlc(repo, "backlog").stderr)
            self.assertEqual(worktree_snapshot(repo), before)

    def test_next_number_skips_keys_of_the_front(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            seed_front(repo, "p", VALID + "### one\n\n### two\n- **Key:** 001\n")
            res = new_from(repo, "spec", "p/one", "--apply")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(json.loads(res.stdout)["id"], "002-one")
            self.assertEqual(run_sdlc(repo, "check", ".sdlc/backlog/p.md").returncode, 0)


class TestFrontItems(unittest.TestCase):
    def test_fields_are_read_only_directly_under_the_heading(self) -> None:
        items = sdlc_module.front_items(
            "## Items\n\n### one\n\n- **Key:** PROJ-1\n- **ID:** PROJ-1\n\nText.\n\n- **Key:** the primary key\n"
            "\n### two\n- **ID:** 002\n\n- **ID:** customer number\n"
            "\n### three\n\nText.\n- **ID:** customer number\n- **Key:** the primary key\n"
        )
        self.assertEqual(
            [(item["name"], item["key"], item["id"]) for item in items],
            [("one", "PROJ-1", "PROJ-1"), ("two", None, "002"), ("three", None, None)],
        )


class TestSdlcBacklogView(unittest.TestCase):
    def test_fronts_and_item_states_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            front = seed_front(repo)
            seed_front(repo, "payments", "# BACKLOG — payments\n\n## Objective\n\nPay.\n\n## Items\n\n### refunds\n")
            listing = view(repo)["fronts"]
            self.assertEqual(
                [(f["front"], f["items"], f["state"]) for f in listing],
                [("checkout", 3, "active"), ("payments", 1, "active")],
            )
            front.write_text(
                FRONT.replace("- **Key:** PROJ-7\n", "- **Key:** PROJ-7\n- **ID:** PROJ-7\n")
                .replace("### fix-total\n", "### fix-total\n- **ID:** 001\n"),
                encoding="utf-8",
            )
            (repo / ".sdlc/specs/PROJ-7-add-cart").mkdir(parents=True)
            (repo / ".sdlc/specs/PROJ-7-add-cart/spec.md").write_text("x\n", encoding="utf-8")
            before = worktree_snapshot(repo)
            payload = view(repo, "checkout")
            self.assertEqual(
                item_states(payload),
                [
                    ("add-cart", "PROJ-7", "in progress"),
                    ("fix-total", "001", "missing"),
                    ("later-idea", None, "no spec or bug"),
                ],
            )
            self.assertEqual(payload["state"], "active")
            self.assertEqual(len(payload["warnings"]), 1)
            self.assertIn("fix-total", payload["warnings"][0])
            self.assertEqual(worktree_snapshot(repo), before)
            text = run_sdlc(repo, "backlog", "checkout").stdout
            self.assertIn("add-cart · PROJ-7 · in progress", text)
            self.assertIn("checkout · active", run_sdlc(repo, "backlog").stdout)

    def test_ids_and_folders_from_other_branches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            seed_front(repo)
            run_git(repo, "checkout", "-b", "elsewhere")
            self.assertEqual(new_from(repo, "bug", "checkout/fix-total", "--apply").returncode, 0)
            made = run_git(repo, "branch", "--show-current").stdout.strip()
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: bug")
            run_git(repo, "push", "origin", made)
            run_git(repo, "checkout", "main")
            run_git(repo, "branch", "-D", made, "elsewhere")
            self.assertEqual(item_states(view(repo, "checkout"))[1], ("fix-total", "001", "in progress"))

    def test_delivered_and_front_finished_then_reactivated_then_deleted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            text = "# BACKLOG — one\n\n## Objective\n\nSell.\n\n## Items\n\n### add-cart\n"
            front = seed_front(repo, "one", text)
            self.assertEqual(new_from(repo, "spec", "one/add-cart", "--apply").returncode, 0)
            fill_scaffold(repo / ".sdlc/specs/001-add-cart/spec.md")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: spec")
            deliver(repo, "specs/001-add-cart", "changes_requested")
            self.assertEqual(view(repo, "one")["items"][0]["state"], "in progress")
            deliver(repo, "specs/001-add-cart")
            payload = view(repo, "one")
            self.assertEqual((payload["items"][0]["state"], payload["state"]), ("delivered", "finished"))
            self.assertEqual(view(repo)["fronts"][0]["state"], "finished")

            front.write_text(front.read_text(encoding="utf-8") + "\n### more\n", encoding="utf-8")
            self.assertEqual(view(repo, "one")["state"], "active")

            front.unlink()
            self.assertEqual(run_sdlc(repo, "list", "--apply", "--json").returncode, 0)
            self.assertIn("| one |", (repo / ".sdlc/index.md").read_text(encoding="utf-8"))
            self.assertEqual(run_sdlc(repo, "check", "001", "--json").returncode, 0)
            self.assertIn("Unknown front", run_sdlc(repo, "backlog", "one", "--json").stdout)

    def test_empty_project_has_no_fronts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            self.assertEqual(view(repo)["fronts"], [])


def add_header_line(path: Path, line: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = next(i for i, ln in enumerate(lines) if ln.startswith("**ID:**"))
    lines.insert(idx + 1, line)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class TestSdlcRelatesTo(unittest.TestCase):
    def test_check_and_list_read_relates_to_and_report_unknown_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "007-old", status="proposed")
            write_bug(repo, "PROJ-9-bug")
            spec = write_spec(repo, "010-new", status="proposed")
            add_header_line(spec, "**Relates to:** 007, PROJ-9")

            ok = run_sdlc(repo, "check", "010", "--json")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            payload = json.loads(ok.stdout)
            self.assertEqual(payload["artifacts"][0]["relates_to"], ["007", "PROJ-9"])

            lst = json.loads(run_sdlc(repo, "list", "--json", "--include-bugs").stdout)
            by_id = {i["id"]: i for i in lst["items"]}
            self.assertEqual(by_id["010-new"]["relates_to"], ["007", "PROJ-9"])
            self.assertEqual(by_id["007-old"]["relates_to"], [])

            add_header_line(spec, "**Relates to:** 007, NOPE-1")
            bad = run_sdlc(repo, "check", "010", "--json")
            self.assertNotEqual(bad.returncode, 0)
            codes = [e["code"] for e in json.loads(bad.stdout)["errors"]]
            self.assertIn("UNKNOWN_RELATED_ID", codes)

    def test_new_writes_relates_to_header_and_refuses_unknown_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "007-old", status="proposed")
            write_spec(repo, "006-older", status="proposed")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: seed")
            run_git(repo, "push", "origin", "main")

            unknown = run_sdlc(repo, "new", "spec", "x", "--relates-to", "NOPE", "--apply", "--json")
            self.assertNotEqual(unknown.returncode, 0)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "main")

            res = run_sdlc(repo, "new", "spec", "follow-up", "--relates-to", "007", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            text = (repo / ".sdlc" / "specs" / "008-follow-up" / "spec.md").read_text(encoding="utf-8")
            self.assertIn("**Relates to:** 007", text)
            fill_scaffold(repo / ".sdlc" / "specs" / "008-follow-up" / "spec.md")
            chk = json.loads(run_sdlc(repo, "check", "008-follow-up", "--json").stdout)
            self.assertEqual(chk["artifacts"][0]["relates_to"], ["007"])
            self.assertTrue(chk["ok"])

            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: add 008")
            run_git(repo, "checkout", "main")
            chg = run_sdlc(repo, "new", "change", "--relates-to", "007, 006", "--apply", "--json")
            self.assertEqual(chg.returncode, 0, chg.stdout + chg.stderr)
            # 008 exists on the other branch, so the next free NNN is 009.
            ctext = (repo / ".sdlc" / "changes" / "009" / "execution.md").read_text(encoding="utf-8")
            self.assertIn("**Relates to:** 007, 006", ctext)

    def test_items_without_the_field_read_as_before(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-plain", status="proposed")
            payload = json.loads(run_sdlc(repo, "check", "001", "--json").stdout)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["artifacts"][0]["relates_to"], [])


FILLED_INSTRUCTION = "- **I-01:** Rename the label · Expected: label reads Save · Check: manual"


def fill_instruction(execution: Path, text: str = FILLED_INSTRUCTION) -> None:
    body = execution.read_text(encoding="utf-8")
    start = body.index("- **I-01:**")
    end = body.index("\n", start)
    body = body[:start] + text + body[end:]
    triggers = "none | <trigger> — user chose to proceed | <trigger> — skipped, see Pending items"
    execution.write_text(body.replace(triggers, "none"), encoding="utf-8")


def round_entry(number: int = 2, base: str = "abc1234", instruction: str = FILLED_INSTRUCTION) -> str:
    return (
        f"\n## Round {number} — 2026-12-23\n\n{instruction}\n\n"
        f"**Risk triggers:** none\n**Base commit:** {base}\n"
    )


class TestSdlcChangesAndRounds(unittest.TestCase):
    def _change(self, repo: Path, item_id: str = "PROJ-1") -> Path:
        res = run_sdlc(repo, "new", "change", "--id", item_id, "--apply", "--json")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        return repo / ".sdlc" / "changes" / item_id / "execution.md"

    def test_check_change_record_needs_filled_instruction_and_no_approval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            execution = self._change(repo)
            for stage in ("code", "review"):
                empty = run_sdlc(repo, "check", "PROJ-1", "--stage", stage, "--json")
                self.assertNotEqual(empty.returncode, 0)
                self.assertIn("INSTRUCTION_MISSING", [e["code"] for e in json.loads(empty.stdout)["errors"]])
            fill_instruction(execution)
            for stage in ("code", "review"):
                good = run_sdlc(repo, "check", "PROJ-1", "--stage", stage, "--json")
                self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
                payload = json.loads(good.stdout)
                self.assertEqual(payload["warnings"], [])
                self.assertEqual(payload["artifacts"][0]["kind"], "execution")
            self.assertNotEqual(run_sdlc(repo, "check", "PROJ-1", "--stage", "spec", "--json").returncode, 0)
            text = run_sdlc(repo, "check", "PROJ-1", "--stage", "code")
            self.assertEqual(text.returncode, 0, text.stderr)

    def test_state_refuses_change_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            execution = self._change(repo)
            before = execution.read_text(encoding="utf-8")
            for target in ("PROJ-1", ".sdlc/changes/PROJ-1", ".sdlc/changes/PROJ-1/execution.md"):
                res = run_sdlc(repo, "state", target, "approved", "--apply", "--json")
                self.assertNotEqual(res.returncode, 0, target)
                self.assertIn("change record", json.loads(res.stdout)["errors"][0]["message"])
            self.assertEqual(execution.read_text(encoding="utf-8"), before)

    def test_round_mode_turns_approval_failures_into_warnings_but_blocked_and_cancelled_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec = write_spec(repo, "007-old", status="approved", approved_commit="deadbeef")
            normal = run_sdlc(repo, "check", "007", "--stage", "code", "--json")
            self.assertNotEqual(normal.returncode, 0)

            flagged = run_sdlc(repo, "check", "007", "--stage", "code", "--round", "--json")
            self.assertEqual(flagged.returncode, 0, flagged.stdout + flagged.stderr)
            fp = json.loads(flagged.stdout)
            self.assertTrue(fp["ok"])
            self.assertEqual(fp["errors"], [])
            warn_codes = {w["code"] for w in fp["warnings"]}
            self.assertEqual(warn_codes, {"UNKNOWN_APPROVED_COMMIT"})
            self.assertIn("WARNING", run_sdlc(repo, "check", "007", "--stage", "code", "--round").stdout)

            # A missing Branch header is the one format problem that only warns in round mode.
            write_spec(repo, "007-old", status="approved", approved_commit="deadbeef", include_branch=False)
            nobranch = run_sdlc(repo, "check", "007", "--stage", "code", "--round", "--json")
            self.assertEqual(nobranch.returncode, 0, nobranch.stdout + nobranch.stderr)
            self.assertIn("MISSING_HEADER", [w["code"] for w in json.loads(nobranch.stdout)["warnings"]])
            self.assertNotEqual(run_sdlc(repo, "check", "007", "--stage", "code", "--json").returncode, 0)

            # Any other missing header, or a really open decision, still blocks.
            spec_path = write_spec(repo, "007-old", status="approved", approved_commit="deadbeef")
            spec_path.write_text(
                spec_path.read_text(encoding="utf-8").replace(" · **Date:** 2026-12-22", ""), encoding="utf-8"
            )
            nodate = run_sdlc(repo, "check", "007", "--stage", "code", "--round", "--json")
            self.assertNotEqual(nodate.returncode, 0)
            self.assertIn("MISSING_HEADER", [e["code"] for e in json.loads(nodate.stdout)["errors"]])
            write_bug(repo, "008-bug", status="approved", approved_commit="deadbeef", open_decisions="- Decide the limit")
            open_dec = run_sdlc(repo, "check", "008", "--stage", "code", "--round", "--json")
            self.assertNotEqual(open_dec.returncode, 0)
            self.assertIn("OPEN_DECISIONS_PRESENT", [e["code"] for e in json.loads(open_dec.stdout)["errors"]])
            write_bug(repo, "008-bug", status="open", open_decisions="`None`")
            ticks = json.loads(run_sdlc(repo, "check", "008", "--json").stdout)
            self.assertTrue(ticks["artifacts"][0]["ready_for_approval"])
            write_spec(repo, "007-old", status="approved", approved_commit="deadbeef")
            (repo / ".sdlc" / "bugs" / "008-bug" / "bug.md").unlink()
            (repo / ".sdlc" / "bugs" / "008-bug").rmdir()

            # A recorded round entry puts the item in round mode without the flag.
            execution = spec.parent / "execution.md"
            execution.write_text(
                "# Code execution record — 007-old\n\n**ID:** 007-old · **Mode:** direct · **Status:** SUCCESS\n\n"
                "## References\n\n- **Base commit:** abc1234\n\n## Checks\n\n## Acceptance criteria\n\n"
                "## Spec deviations\n\n- None\n\n## Pending items\n\n- None\n" + round_entry(),
                encoding="utf-8",
            )
            auto = run_sdlc(repo, "check", "007", "--stage", "review", "--json")
            self.assertEqual(auto.returncode, 0, auto.stdout + auto.stderr)

            # A round entry without a filled instruction fails.
            execution.write_text(
                execution.read_text(encoding="utf-8").replace(FILLED_INSTRUCTION, "- **I-01:** <verbatim>"),
                encoding="utf-8",
            )
            empty = run_sdlc(repo, "check", "007", "--stage", "review", "--json")
            self.assertNotEqual(empty.returncode, 0)
            self.assertIn("INSTRUCTION_MISSING", [e["code"] for e in json.loads(empty.stdout)["errors"]])
            execution.unlink()

            for status, extra in (
                ("blocked", "**Blocked:** waiting · **Return to:** spec"),
                ("cancelled", ""),
            ):
                write_spec(
                    repo,
                    "007-old",
                    status=status,
                    blocked_line=extra or None,
                    status_history=f"- **2026-12-23 — {status}:** reason",
                )
                res = run_sdlc(repo, "check", "007", "--stage", "code", "--round", "--json")
                self.assertNotEqual(res.returncode, 0, status)

    def test_state_reverts_approved_spec_and_bug_but_not_plan_or_cancelled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec = write_spec(repo, "001-done", status="proposed")
            self.assertEqual(run_sdlc(repo, "state", "001", "approved", "--apply", "--json").returncode, 0)
            self.assertIn("**Approved commit:**", spec.read_text(encoding="utf-8"))
            back = run_sdlc(repo, "state", "001", "decision pending", "--apply", "--json")
            self.assertEqual(back.returncode, 0, back.stdout + back.stderr)
            text = spec.read_text(encoding="utf-8")
            self.assertIn("**Status:** decision pending", text)
            self.assertNotIn("Approved commit", text)
            self.assertNotIn("Status history", text)
            self.assertEqual(run_sdlc(repo, "state", "001", "approved", "--apply", "--json").returncode, 0)
            self.assertEqual(run_sdlc(repo, "state", "001", "proposed", "--apply", "--json").returncode, 0)

            bug = write_bug(repo, "002-bug", status="open")
            self.assertEqual(run_sdlc(repo, "state", "002", "approved", "--apply", "--json").returncode, 0)
            back_bug = run_sdlc(repo, "state", "002", "open", "--apply", "--json")
            self.assertEqual(back_bug.returncode, 0, back_bug.stdout + back_bug.stderr)
            btext = bug.read_text(encoding="utf-8")
            self.assertIn("**Status:** open", btext)
            self.assertNotIn("Approved commit", btext)

            plan = write_plan(repo, "003-plan", status="approved", approved_commit="1111111")
            before = plan.read_text(encoding="utf-8")
            self.assertNotEqual(run_sdlc(repo, "state", str(plan.relative_to(repo)), "open", "--apply", "--json").returncode, 0)
            self.assertEqual(plan.read_text(encoding="utf-8"), before)

            cancelled = write_bug(repo, "004-gone", status="open")
            self.assertEqual(
                run_sdlc(repo, "state", "004", "cancelled", "--reason", "no", "--apply", "--json").returncode, 0
            )
            self.assertNotEqual(run_sdlc(repo, "state", "004", "open", "--apply", "--json").returncode, 0)
            self.assertIn("**Status:** cancelled", cancelled.read_text(encoding="utf-8"))

    def test_ambiguous_id_lists_changes_and_accepts_chosen_folder_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "BUG-7-spec", status="proposed")
            change = repo / ".sdlc" / "changes" / "BUG-7"
            change.mkdir(parents=True)
            (change / "execution.md").write_text("# x\n", encoding="utf-8")
            res = run_sdlc(repo, "check", "BUG-7", "--json")
            self.assertNotEqual(res.returncode, 0)
            msg = json.loads(res.stdout)["errors"][0]["message"]
            self.assertIn("Ambiguous", msg)
            self.assertIn(".sdlc/specs/BUG-7-spec", msg)
            self.assertIn(".sdlc/changes/BUG-7", msg)
            chosen = run_sdlc(repo, "check", ".sdlc/specs/BUG-7-spec", "--json")
            self.assertEqual(chosen.returncode, 0, chosen.stdout + chosen.stderr)

    def test_evidence_fills_change_record_and_round_without_upstream_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            execution = self._change(repo)
            fill_instruction(execution)
            base = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            (repo / "app.txt").write_text("v1\n", encoding="utf-8")
            run_git(repo, "add", "app.txt")
            run_git(repo, "commit", "-m", "feat(PROJ-1): v1")
            d1 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            dry = run_sdlc(repo, "evidence", "PROJ-1", "--json")
            self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
            self.assertEqual(json.loads(dry.stdout)["delivery_commits"][0]["sha"], d1)
            res = run_sdlc(repo, "evidence", "PROJ-1", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["approved_commit"], "none")
            self.assertEqual(payload["base_commit"], base)
            text = execution.read_text(encoding="utf-8")
            self.assertIn(f"{d1}: feat(PROJ-1): v1", text)
            self.assertIn("`app.txt`", text)
            self.assertIn("- **Approved commit:** none", text)

    def test_evidence_round_uses_round_base_and_preserves_earlier_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec = write_spec(repo, "007-old", status="proposed")
            self.assertEqual(run_sdlc(repo, "state", "007", "approved", "--apply", "--json").returncode, 0)
            (repo / "a.txt").write_text("a\n", encoding="utf-8")
            run_git(repo, "add", "a.txt")
            run_git(repo, "commit", "-m", "feat(T007-01): a")
            first = run_sdlc(repo, "evidence", "007", "--apply", "--json")
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            execution = spec.parent / "execution.md"
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs(T007-01): record execution")
            round_base = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            execution.write_text(
                execution.read_text(encoding="utf-8") + round_entry(2, round_base), encoding="utf-8"
            )
            (repo / "b.txt").write_text("b\n", encoding="utf-8")
            run_git(repo, "add", "b.txt")
            run_git(repo, "commit", "-m", "fix(007): b")
            d2 = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()

            res = run_sdlc(repo, "evidence", "007", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["base_commit"], round_base)
            self.assertEqual([c["sha"] for c in payload["delivery_commits"]], [d2])
            text = execution.read_text(encoding="utf-8")
            self.assertIn("feat(T007-01): a", text)
            self.assertIn(f"{d2}: fix(007): b", text)
            self.assertIn("`a.txt`", text)
            self.assertIn("`b.txt`", text)
            self.assertEqual(text.count("## Round 2"), 1)
            # Idempotent
            again = json.loads(run_sdlc(repo, "evidence", "007", "--apply", "--json").stdout)
            self.assertFalse(again["changed"])


EXECUTION_BODY = (
    "# Code execution record — 007-old\n\n**ID:** 007-old · **Mode:** direct · **Status:** SUCCESS\n\n"
    "## References\n\n- **Approved commit:** 1111111\n- **Base commit:** 2222222\n"
    "- **Delivery commits:** None\n- **Changed files:** None\n\n## Checks\n\n"
    "## Acceptance criteria\n\n- **Covered:** AC-01\n\n## Spec deviations\n\n- None\n\n"
    "## Pending items\n\n- None\n"
)


def start_delivered_item(repo: Path, name: str = "007-old") -> Path:
    """Create the item's own branch with spec + execution.md, committed and pushed."""
    run_git(repo, "checkout", "-q", "-b", f"feature/{name}")
    spec = write_spec(repo, name, status="proposed")
    (spec.parent / "execution.md").write_text(EXECUTION_BODY, encoding="utf-8")
    run_git(repo, "add", ".")
    run_git(repo, "commit", "-m", f"feat({name}): deliver")
    run_git(repo, "push", "-u", "origin", f"feature/{name}")
    return spec.parent


def integrate(repo: Path, branch: str, *, squash: bool) -> None:
    run_git(repo, "checkout", "-q", "main")
    if squash:
        run_git(repo, "merge", "--squash", branch)
        run_git(repo, "commit", "-m", f"squash {branch}")
    else:
        run_git(repo, "merge", "--no-ff", "-m", f"merge {branch}", branch)
    run_git(repo, "push", "origin", "main")


def round_json(repo: Path, *args: str) -> dict:
    res = run_sdlc(repo, "round", *args, "--json")
    return json.loads(res.stdout)


class TestSdlcRoundConsultation(unittest.TestCase):
    def _snapshot(self, repo: Path) -> tuple[str, str, str]:
        return (
            run_git(repo, "branch", "--show-current").stdout.strip(),
            run_git(repo, "branch", "--list").stdout,
            run_git(repo, "status", "--porcelain").stdout,
        )

    def test_item_on_the_base_offers_both_choices_and_changes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            integrate(repo, "feature/007-old", squash=False)
            before = self._snapshot(repo)
            res = run_sdlc(repo, "round", "007", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertFalse(payload["applied"])
            self.assertTrue(payload["on_base"])
            self.assertEqual(payload["last_branch"], "feature/007-old")
            self.assertEqual(payload["continue"], {"branch": "feature/007-old", "next_round": 2})
            self.assertEqual(
                payload["new_branch"], {"name": "change/007-r2", "start_point": "origin/main", "next_round": 2}
            )
            self.assertEqual(self._snapshot(repo), before)
            self.assertIn("feature/007-old", run_sdlc(repo, "round", "007").stdout)

    def test_item_only_on_its_unmerged_branch_is_not_on_the_base(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            payload = round_json(repo, "007")
            self.assertFalse(payload["on_base"])
            self.assertEqual(payload["last_branch"], "feature/007-old")
            self.assertEqual(payload["continue"]["branch"], "feature/007-old")

    def test_later_round_branch_is_the_last_one_and_next_round_comes_from_its_entries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            folder = start_delivered_item(repo)
            integrate(repo, "feature/007-old", squash=False)
            run_git(repo, "checkout", "-q", "-b", "change/007-r2", "origin/main")
            execution = folder / "execution.md"
            execution.write_text(execution.read_text(encoding="utf-8") + round_entry(2, "abc1234"), encoding="utf-8")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "fix(007): round 2")
            run_git(repo, "push", "-u", "origin", "change/007-r2")
            run_git(repo, "checkout", "-q", "main")
            payload = round_json(repo, "007")
            self.assertEqual(payload["last_branch"], "change/007-r2")
            self.assertEqual(payload["continue"], {"branch": "change/007-r2", "next_round": 3})
            # From the base, round 2 is not there yet.
            self.assertEqual(payload["new_branch"]["name"], "change/007-r2")

    def test_item_found_only_on_another_branch_is_refused_by_new_with_the_branch_named(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            run_git(repo, "checkout", "-q", "main")
            before = run_git(repo, "branch", "--list").stdout
            for extra in ([], ["--apply"]):
                new = run_sdlc(repo, "new", "change", "--id", "007", *extra, "--json")
                self.assertNotEqual(new.returncode, 0)
                self.assertIn("feature/007-old", new.stdout + new.stderr)
            self.assertEqual(run_git(repo, "branch", "--list").stdout, before)
            # Only on origin (local branch deleted): still found.
            run_git(repo, "branch", "-D", "feature/007-old")
            self.assertNotEqual(run_sdlc(repo, "new", "change", "--id", "007", "--json").returncode, 0)
            # An ID that exists nowhere still becomes a new change record.
            ok = run_sdlc(repo, "new", "change", "--id", "099", "--json")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

    def test_git_failures_show_gits_error_and_stop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            run_git(repo, "remote", "set-url", "origin", str(Path(tmp) / "gone.git"))
            res = run_sdlc(repo, "round", "007", "--json")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("refresh origin", res.stdout + res.stderr)
            run_git(repo, "remote", "remove", "origin")
            self.assertNotEqual(run_sdlc(repo, "round", "007", "--json").returncode, 0)

    def test_round_requires_a_known_item(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            res = run_sdlc(repo, "round", "404", "--json")
            self.assertNotEqual(res.returncode, 0)
            self.assertFalse(json.loads(res.stdout)["ok"])


class TestSdlcRoundExecution(unittest.TestCase):
    def _head(self, repo: Path, ref: str = "HEAD") -> str:
        return run_git(repo, "rev-parse", ref).stdout.strip()

    def _commit_on_main(self, repo: Path, name: str, body: str) -> None:
        run_git(repo, "checkout", "-q", "main")
        (repo / name).write_text(body, encoding="utf-8")
        run_git(repo, "add", name)
        run_git(repo, "commit", "-m", f"chore: {name}")
        run_git(repo, "push", "origin", "main")

    def test_new_branch_starts_from_the_base_and_is_refused_when_the_item_is_not_there(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            refused = run_sdlc(repo, "round", "007", "--branch", "new", "--apply", "--json")
            self.assertNotEqual(refused.returncode, 0)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "feature/007-old")

        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            folder = start_delivered_item(repo)
            integrate(repo, "feature/007-old", squash=False)
            main_tip = self._head(repo)
            dry = run_sdlc(repo, "round", "007", "--branch", "new", "--json")
            self.assertFalse(json.loads(dry.stdout)["applied"])
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "main")
            res = run_sdlc(repo, "round", "007", "--branch", "new", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "change/007-r2")
            self.assertEqual(self._head(repo), main_tip)
            self.assertTrue((folder / "execution.md").is_file())

    def test_new_branch_keeps_the_users_changes_but_continue_needs_a_clean_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            integrate(repo, "feature/007-old", squash=False)
            (repo / "dirty.txt").write_text("x\n", encoding="utf-8")
            dirty_continue = run_sdlc(repo, "round", "007", "--branch", "continue", "--apply", "--json")
            self.assertNotEqual(dirty_continue.returncode, 0)
            self.assertIn("dirty", json.loads(dirty_continue.stdout)["errors"][0]["message"])
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "main")
            fresh = run_sdlc(repo, "round", "007", "--branch", "new", "--apply", "--json")
            self.assertEqual(fresh.returncode, 0, fresh.stdout + fresh.stderr)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "change/007-r2")
            self.assertEqual((repo / "dirty.txt").read_text(encoding="utf-8"), "x\n")

    def test_apply_refuses_missing_or_unknown_choice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            integrate(repo, "feature/007-old", squash=False)
            self.assertNotEqual(run_sdlc(repo, "round", "007", "--apply", "--json").returncode, 0)
            self.assertNotEqual(run_sdlc(repo, "round", "007", "--branch", "other", "--json").returncode, 0)

    def test_continue_updates_the_item_branch_with_the_base(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            self._commit_on_main(repo, "other.txt", "from main\n")
            main_tip = self._head(repo)
            run_git(repo, "checkout", "-q", "feature/007-old")
            res = run_sdlc(repo, "round", "007", "--branch", "continue", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(json.loads(res.stdout)["updated"])
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "feature/007-old")
            self.assertEqual(run_git(repo, "merge-base", "--is-ancestor", main_tip, "HEAD", check=False).returncode, 0)
            self.assertTrue((repo / ".sdlc" / "specs" / "007-old" / "execution.md").is_file())

    def test_continue_keeps_unpushed_local_commits_and_uses_the_origin_copy_when_no_local_branch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            (repo / "local.txt").write_text("unpushed\n", encoding="utf-8")
            run_git(repo, "add", "local.txt")
            run_git(repo, "commit", "-m", "feat(007): unpushed")
            local_tip = self._head(repo)
            res = run_sdlc(repo, "round", "007", "--branch", "continue", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(run_git(repo, "merge-base", "--is-ancestor", local_tip, "HEAD", check=False).returncode, 0)
            self.assertTrue((repo / "local.txt").is_file())

            # Local branch deleted, origin copy kept: it comes from the origin copy.
            run_git(repo, "push", "origin", "feature/007-old")
            integrate(repo, "feature/007-old", squash=False)
            run_git(repo, "branch", "-D", "feature/007-old")
            res2 = run_sdlc(repo, "round", "007", "--branch", "continue", "--apply", "--json")
            self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "feature/007-old")

    def test_continue_conflict_aborts_and_leaves_the_branch_as_it_was(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            (repo / "shared.txt").write_text("branch version\n", encoding="utf-8")
            run_git(repo, "add", "shared.txt")
            run_git(repo, "commit", "-m", "feat(007): shared")
            run_git(repo, "push", "origin", "feature/007-old")
            item_tip = self._head(repo)
            self._commit_on_main(repo, "shared.txt", "main version\n")
            run_git(repo, "checkout", "-q", "feature/007-old")
            res = run_sdlc(repo, "round", "007", "--branch", "continue", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertFalse(payload["updated"])
            self.assertIn("MERGE_CONFLICT", [w["code"] for w in payload["warnings"]])
            self.assertEqual(self._head(repo), item_tip)
            self.assertEqual(run_git(repo, "status", "--porcelain").stdout, "")

    def test_continue_on_a_missing_branch_shows_gits_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            start_delivered_item(repo)
            integrate(repo, "feature/007-old", squash=True)
            run_git(repo, "branch", "-D", "feature/007-old")
            run_git(repo, "push", "origin", "--delete", "feature/007-old")
            res = run_sdlc(repo, "round", "007", "--branch", "continue", "--apply", "--json")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("feature/007-old", res.stdout + res.stderr)


def write_review(folder: Path, status: str) -> Path:
    review = folder / "review.md"
    review.write_text(
        "# REVIEW — Old\n\n"
        f"**Source:** [spec.md](spec.md) · **Date:** 2026-12-22 · **Status:** {status} · **Result:** pass · **Self-review:** no\n"
        "**Verdict:** awaiting user acceptance\n\n## Findings\n\n- None\n",
        encoding="utf-8",
    )
    return review


class TestSdlcPendingRoundMarker(unittest.TestCase):
    def _start(self, tmp: str, status: str | None) -> tuple[Path, Path | None]:
        repo, _ = create_temp_repo(Path(tmp))
        folder = start_delivered_item(repo)
        review = None
        if status is not None:
            review = write_review(folder, status)
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs(007): review")
            run_git(repo, "push", "origin", "feature/007-old")
        integrate(repo, "feature/007-old", squash=False)
        return repo, review

    def test_complete_review_reopens_and_gets_the_marker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, review = self._start(tmp, "complete")
            assert review is not None
            res = run_sdlc(repo, "round", "007", "--branch", "new", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(json.loads(res.stdout)["pending_round"], 2)
            text = review.read_text(encoding="utf-8")
            self.assertEqual(text.splitlines()[0], "Pending round: 2")
            self.assertEqual(text.count("Pending round:"), 1)
            self.assertIn("**Status:** open", text)
            self.assertNotIn("**Status:** complete", text)
            self.assertIn("**Result:** pass", text)

    def test_corrections_pending_keeps_status_and_open_corrections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, review = self._start(tmp, "corrections pending")
            assert review is not None
            res = run_sdlc(repo, "round", "007", "--branch", "new", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            text = review.read_text(encoding="utf-8")
            self.assertEqual(text.splitlines()[0], "Pending round: 2")
            self.assertIn("**Status:** corrections pending", text)
            self.assertIn("## Findings\n\n- None", text)

    def test_open_review_keeps_status_and_marker_is_single_and_replaced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, review = self._start(tmp, "open")
            assert review is not None
            review.write_text("Pending round: 9\n\n" + review.read_text(encoding="utf-8"), encoding="utf-8")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: stale marker")
            res = run_sdlc(repo, "round", "007", "--branch", "new", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            text = review.read_text(encoding="utf-8")
            self.assertEqual(text.count("Pending round:"), 1)
            self.assertEqual(text.splitlines()[0], "Pending round: 2")
            self.assertIn("**Status:** open", text)

    def test_no_review_file_means_no_marker_and_dry_run_or_conflict_write_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = self._start(tmp, None)
            res = run_sdlc(repo, "round", "007", "--branch", "new", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIsNone(json.loads(res.stdout)["pending_round"])
            self.assertFalse((repo / ".sdlc" / "specs" / "007-old" / "review.md").exists())

        with tempfile.TemporaryDirectory() as tmp:
            repo, review = self._start(tmp, "complete")
            assert review is not None
            before = review.read_text(encoding="utf-8")
            dry = run_sdlc(repo, "round", "007", "--branch", "new", "--json")
            self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
            self.assertEqual(review.read_text(encoding="utf-8"), before)


class TestSdlcNewSkeletons(unittest.TestCase):
    """AC-01/AC-02: every `.sdlc/` file starts from a tool-made skeleton."""

    CASES = (
        (("plan", "001-demo"), ".sdlc/specs/001-demo/plan.md", "# PLAN — Sample Spec"),
        (("review", "001-demo"), ".sdlc/specs/001-demo/review.md", "# REVIEW — Sample Spec"),
        (("poc", "001-demo", "cache"), ".sdlc/specs/001-demo/pocs/POC-01-cache.md", "# POC-01 — cache"),
        (("pr", "001-demo"), ".sdlc/specs/001-demo/pr.md", "(001-demo)"),
        (("front", "payments"), ".sdlc/backlog/payments.md", "# BACKLOG — payments"),
    )
    PROJECT_CASES = (
        (("project-context",), ".sdlc/project-context.md", "# PROJECT CONTEXT"),
        (("implementation",), ".sdlc/implementation.md", "# IMPLEMENTATION CONVENTIONS"),
    )

    def check_creation(self, root: Path, args: tuple[str, ...], rel: str, expected: str) -> None:
        dry = run_sdlc(root, "new", *args)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertFalse((root / rel).exists())
        applied = run_sdlc(root, "new", *args, "--apply", "--json")
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(json.loads(applied.stdout)["artifact"], rel)
        text = (root / rel).read_text(encoding="utf-8")
        self.assertIn(expected, text)
        self.assertNotIn("YYYY-MM-DD ·", text)
        self.assertNotIn("**Updated:** YYYY-MM-DD", text)
        text_before = text + "written by the agent\n"
        (root / rel).write_text(text_before, encoding="utf-8")
        again = run_sdlc(root, "new", *args, "--apply")
        self.assertEqual(again.returncode, 1)
        self.assertIn("already exists", again.stderr)
        self.assertEqual((root / rel).read_text(encoding="utf-8"), text_before)

    def test_item_and_front_skeletons_are_created_without_a_branch(self) -> None:
        for args, rel, expected in self.CASES:
            with self.subTest(kind=args[0]), tempfile.TemporaryDirectory() as tmp:
                repo, _ = create_temp_repo(Path(tmp))
                write_spec(repo, "001-demo")
                head = run_git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout
                self.check_creation(repo, args, rel, expected)
                self.assertEqual(run_git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout, head)

    def test_project_files_are_created_in_an_empty_folder(self) -> None:
        for args, rel, expected in self.PROJECT_CASES:
            with self.subTest(kind=args[0]), tempfile.TemporaryDirectory() as tmp:
                self.check_creation(Path(tmp), args, rel, expected)

    def test_headers_are_filled_from_the_item(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-demo")
            write_bug(repo, "002-broken")
            for args in (("plan", "001"), ("review", "001"), ("review", "002"), ("poc", "001", "cache")):
                self.assertEqual(run_sdlc(repo, "new", *args, "--apply").returncode, 0)
            folder = repo / ".sdlc/specs/001-demo"
            plan = (folder / "plan.md").read_text(encoding="utf-8")
            self.assertIn("**Status:** open\n", plan)
            self.assertNotIn("Approved commit:", plan)
            self.assertNotIn("## Status history", plan)
            review = (folder / "review.md").read_text(encoding="utf-8")
            self.assertIn("**Source:** [spec.md](spec.md) · [plan.md](plan.md) · ", review)
            self.assertIn("**Status:** open · ", review)
            self.assertNotIn("## Round history", review)
            bug_review = (repo / ".sdlc/bugs/002-broken/review.md").read_text(encoding="utf-8")
            self.assertIn("**Source:** [bug.md](bug.md) · ", bug_review)
            poc = (folder / "pocs/POC-01-cache.md").read_text(encoding="utf-8")
            self.assertIn("**Spec:** 001-demo · **Status:** proposed · ", poc)
            self.assertIn("`poc/001-POC-01-cache`", poc)
            self.assertEqual(run_sdlc(repo, "new", "poc", "001", "queue", "--apply").returncode, 0)
            self.assertTrue((folder / "pocs/POC-02-queue.md").is_file())

    def test_refusals_change_no_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_bug(repo, "002-broken")
            refused = (
                ("plan", "999"),
                ("review", "999"),
                ("pr", "999"),
                ("poc", "999", "cache"),
                ("plan", "002"),
                ("poc", "002", "cache"),
                ("poc", "002"),
                ("plan",),
                ("front", "Bad Name"),
                ("project-context",),
                ("implementation",),
                ("spec", "a", "b"),
            )
            before = run_git(repo, "status", "--porcelain", "--untracked-files=all").stdout
            for args in refused:
                with self.subTest(args=args):
                    proc = run_sdlc(repo, "new", *args, "--apply")
                    self.assertEqual(proc.returncode, 1, proc.stdout)
                    self.assertIn("ERROR", proc.stderr)
            self.assertEqual(run_sdlc(repo, "new", "nonsense", "x", "--apply").returncode, 2)
            self.assertEqual(run_git(repo, "status", "--porcelain", "--untracked-files=all").stdout, before)


def approve(repo: Path, target: str) -> subprocess.CompletedProcess[str]:
    return run_sdlc(repo, "state", target, "approved", "--apply", "--json")


def check_json(repo: Path, *args: str) -> dict:
    return json.loads(run_sdlc(repo, "check", *args, "--json").stdout)


def codes(findings: list[dict]) -> set[str]:
    return {finding["code"] for finding in findings}


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, (old, path)
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


TASK = (
    "- **T001-01 — Deliver it.**\n"
    "  - **Criteria:** AC-01\n"
    "  - **Write paths:** `src/`\n"
    "  - **Acceptance:** given x, when y, then z\n"
    "  - **Test:** a test\n"
    "  - **Gate:** the suite\n"
)
FINDING = (
    "- **R-01 — Broken.** **Severity:** major. **Status:** open. **Evidence:** file:1. **Impact:** bad. "
    "**Correction:** fix. **Acceptance and test:** a test.\n"
)
POINT = (
    "- **P-01 — Choice.** **Status:** open. **Source:** D-01. **Criterion:** AC-01. **Impact:** small. "
    "**Classification:** non-blocking.\n"
)
DECISION = "- D-01 — Chose a. Basis: AC-01. Reason: simple. Alternatives: none.\n"
REVIEW = (
    "# REVIEW — Demo\n\n"
    "**Source:** [spec.md](spec.md) · **Date:** 2026-12-22 · **Status:** open · **Result:** changes_requested · "
    "**Self-review:** unknown\n**Verdict:** one open\n\n"
    "## Baseline and limits\n\nx\n\n## Verified requirements\n\nx\n\n## Findings\n\n" + FINDING
    + "\n## Decision audit\n\n" + POINT + "\n## Conclusion\n\nx\n"
)
EXECUTION = (
    "# Code execution record — 001-demo\n\n**ID:** 001-demo · **Mode:** direct · **Status:** SUCCESS\n\n"
    "## References\n\n- **Base commit:** abc1234\n\n## Checks\n\nnone\n\n## Acceptance criteria\n\nnone\n\n"
    "## Spec deviations\n\n" + DECISION + "\n## Pending items\n\n- None\n"
)


class TestSdlcStructureRules(unittest.TestCase):
    """AC-04, AC-05, AC-09, AC-10: structure and leftover template markers."""

    def test_draft_contract_is_refused_and_approved_one_only_warns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec = write_spec(repo, "001-demo")
            edit(spec, "Need description.", "<Who is affected, the current verified problem (with code/contract reference where applicable), and the desired outcome.>")
            edit(spec, "## Scope", "## Range")
            payload = check_json(repo, "001")
            self.assertFalse(payload["ok"])
            self.assertEqual(codes(payload["errors"]), {"TEMPLATE_MARKER", "STRUCTURE_INVALID"})
            marker = next(e for e in payload["errors"] if e["code"] == "TEMPLATE_MARKER")
            self.assertIn("<Who is affected", marker["message"])
            self.assertEqual(marker["artifact"], ".sdlc/specs/001-demo/spec.md")
            self.assertGreater(marker["line"], 1)
            text = spec.read_text(encoding="utf-8")
            for args in (("state", "001", "approved"), ("state", "001", "approved", "--apply")):
                proc = run_sdlc(repo, *args, "--json")
                self.assertEqual(proc.returncode, 1)
                self.assertEqual(codes(json.loads(proc.stdout)["errors"]), {"TEMPLATE_MARKER", "STRUCTURE_INVALID"})
            self.assertEqual(spec.read_text(encoding="utf-8"), text)

            run_git(repo, "add", ".sdlc")
            run_git(repo, "commit", "-m", "spec")
            sha = run_git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            edit(spec, "**Status:** proposed", "**Status:** approved")
            edit(spec, "**Branch:**", f"**Approved commit:** {sha}\n**Branch:**")
            for stage in ((), ("--stage", "code"), ("--stage", "review")):
                payload = check_json(repo, "001", *stage)
                self.assertTrue(payload["ok"], payload["errors"])
                self.assertEqual(codes(payload["warnings"]), {"TEMPLATE_MARKER", "STRUCTURE_INVALID"})

    def test_quoted_markers_and_other_angle_text_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec = write_spec(repo, "001-demo")
            edit(
                spec,
                "Need description.",
                "Run `sdlc check <target> --stage <stage>` and `git show <sha>` for <other> text.\n"
                "The template says `<Optional — include only when a notable technical choice was made or selected from `Alternatives`; omit if empty.>` here.\n"
                "Quoted ``**Approved commit:** <C1-short-sha from spec.md, plan.md, or bug.md>`` too.\n"
                "<!-- <AC-XX covered> -->\n\n```\n- **AC-01:** <Relative link to the backlog item>\n<short title>\n```",
            )
            self.assertEqual(check_json(repo, "001")["errors"], [])

    def test_poc_parts_follow_its_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-demo")
            self.assertEqual(run_sdlc(repo, "new", "poc", "001", "cache", "--apply").returncode, 0)
            poc = repo / ".sdlc/specs/001-demo/pocs/POC-01-cache.md"
            template = poc.read_text(encoding="utf-8")
            running = ("## Execution log", "## Results", "## Learning", "## User decision and date",
                       "## Consequences", "## Spec impact", "## Code location and runs history")

            def filled(keep_open: tuple[str, ...], keep_lines: tuple[str, ...]) -> None:
                section, out = "", []
                for line in template.splitlines():
                    if line.startswith("## "):
                        section = line
                    elif section not in keep_open and not line.startswith(keep_lines):
                        line = re.sub(r"<(?:[^<>]|<[^<>]*>)*>", "text", line)
                    out.append(line)
                poc.write_text("\n".join(out) + "\n", encoding="utf-8")

            actual, budget, go = "- **Actual cost:**", "- **Authorized budget:**", "- **User go/no-go"
            table = {
                "proposed": ((running, (actual, budget, go)), True),
                "authorized": ((running, (actual,)), True),
                "declined": ((running, (actual, budget)), True),
                "concluded": (((), ()), True),
            }
            refused = {
                "authorized": (running, (actual, go)),
                "declined": (running, (go,)),
                "concluded": (running, (actual,)),
                "proposed": ((*running, "## Method"), (actual, budget, go)),
            }
            for status, (parts, _) in table.items():
                filled(*parts)
                edit(poc, "**Status:** proposed", f"**Status:** {status}")
                self.assertEqual(check_json(repo, str(poc.relative_to(repo)))["errors"], [], status)
            for status, parts in refused.items():
                filled(*parts)
                edit(poc, "**Status:** proposed", f"**Status:** {status}")
                payload = check_json(repo, str(poc.relative_to(repo)))
                self.assertEqual(codes(payload["errors"]), {"TEMPLATE_MARKER"}, status)
                # A spec's check and approval include its POC records.
                self.assertFalse(check_json(repo, "001")["ok"])
                self.assertEqual(approve(repo, "001").returncode, 1)

    def test_files_without_approval_fail_directly_and_warn_through_an_approved_item(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-demo")
            self.assertEqual(approve(repo, "001").returncode, 0)
            for kind in ("pr", "review"):
                self.assertEqual(run_sdlc(repo, "new", kind, "001", "--apply").returncode, 0)
            folder = repo / ".sdlc/specs/001-demo"
            for name in ("pr.md", "review.md"):
                payload = check_json(repo, f".sdlc/specs/001-demo/{name}")
                self.assertFalse(payload["ok"], name)
                self.assertIn("TEMPLATE_MARKER", codes(payload["errors"]))
            (folder / "execution.md").write_text(EXECUTION.replace("## Spec deviations", "## Spec deviations\n\n<ID>"), encoding="utf-8")
            payload = check_json(repo, "001", "--stage", "review")
            self.assertTrue(payload["ok"], payload["errors"])
            self.assertIn("TEMPLATE_MARKER", codes(payload["warnings"]))
            (folder / "execution.md").write_text(EXECUTION + "\n## Round 2 — 2026-12-23\n\n- **I-01:** x · Expected: y · Check: z\n\n**Risk triggers:** none\n", encoding="utf-8")
            payload = check_json(repo, ".sdlc/specs/001-demo/pr.md")
            self.assertTrue(payload["ok"], payload["errors"])
            self.assertIn("TEMPLATE_MARKER", codes(payload["warnings"]))

    def test_reapproval_inside_a_round_is_not_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec = write_spec(repo, "001-demo")
            edit(spec, "Need description.", "<short title>")
            (spec.parent / "review.md").write_text("Pending round: 2\n\n" + REVIEW, encoding="utf-8")
            proc = approve(repo, "001")
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_project_files_and_front_are_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            for name in ("project-context.md", "implementation.md"):
                (repo / ".sdlc" / name).unlink()
                self.assertEqual(run_sdlc(repo, "new", name[:-3], "--apply").returncode, 0)
                payload = check_json(repo, f".sdlc/{name}")
                self.assertEqual(codes(payload["errors"]), {"TEMPLATE_MARKER"}, payload)
            self.assertEqual(run_sdlc(repo, "new", "front", "pay", "--apply").returncode, 0)
            front = repo / ".sdlc/backlog/pay.md"
            text = front.read_text(encoding="utf-8")
            text = text[: text.index("<Items in")] + "### one\n\nfree <ID> text\n"
            front.write_text(text, encoding="utf-8")
            payload = check_json(repo, ".sdlc/backlog/pay.md")
            self.assertEqual(codes(payload["errors"]), {"TEMPLATE_MARKER"}, payload)
            # `backlog` refuses a front only for the structural reasons it already had.
            self.assertEqual(run_sdlc(repo, "backlog", "pay", "--base", "main").returncode, 0)

    def test_rule_tables_agree_with_the_templates(self) -> None:
        for kind, name in sdlc_module.TEMPLATE_FILES.items():
            template = sdlc_module.read_template(name)
            headings = {line[3:].split(" (")[0].strip() for line in template.splitlines() if line.startswith("## ")}
            for section in sdlc_module.REQUIRED_SECTIONS.get(kind, ()):
                self.assertTrue(any(line.startswith(f"## {section}") for line in template.splitlines()), (kind, section, headings))
            for header in (*sdlc_module.REQUIRED_HEADERS.get(kind, ()), *sdlc_module.STRUCTURE_HEADERS.get(kind, ())):
                self.assertIn(f"**{header}:**", template, (kind, header))
            self.assertTrue(sdlc_module.template_markers(kind), kind)
        for kind, fields in sdlc_module.TASK_FIELDS.items():
            for field in fields:
                self.assertIn(f"**{field}:**", sdlc_module.read_template(f"{kind}.md"), (kind, field))
        for field in sdlc_module.FINDING_FIELDS:
            self.assertIn(f"**{field}:**", sdlc_module.read_template("review.md"), field)


class TestSdlcItemRules(unittest.TestCase):
    """AC-06: tasks, criteria, findings, points, decisions, and instructions."""

    def assert_item(self, repo: Path, path: Path, text: str, old: str, new: str, *expected: str) -> None:
        path.write_text(text, encoding="utf-8")
        rel = str(path.relative_to(repo))
        self.assertEqual(check_json(repo, rel)["errors"], [])
        edit(path, old, new)
        found = check_json(repo, rel)["errors"]
        self.assertEqual(codes(found), {"ITEM_INVALID"}, (old, new, found))
        for word in expected:
            self.assertIn(word, " ".join(e["message"] for e in found))

    def test_each_item_type_has_a_passing_and_a_failing_case(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            spec = write_spec(repo, "001-demo")
            text = spec.read_text(encoding="utf-8") + "\n## Tasks\n\n" + TASK
            self.assert_item(repo, spec, text, "- **AC-01:** given", "- **AC-1:** given", "AC-NN")
            self.assert_item(repo, spec, text, "  - **Gate:** the suite\n", "", "T001-01", "Gate")
            self.assert_item(repo, spec, text, "T001-01 —", "T001-1 —", "T<ID>-XX")
            plan = write_plan(repo, "001-demo")
            text = re.sub(r"(?m)^- \*\*T001-01 .*\n", lambda _: TASK, plan.read_text(encoding="utf-8"))
            self.assert_item(repo, plan, text, "  - **Write paths:** `src/`\n", "", "Write paths")
            bug = write_bug(repo, "002-broken")
            line = "- **B002-01 — Fix.** **Acceptance:** given a. **Test:** b. **Gate:** c.\n"
            text = bug.read_text(encoding="utf-8") + line.replace("B002-01", "B002-02")
            self.assert_item(repo, bug, text, "**Test:** b. ", "", "B002-02", "Test")
            review = spec.parent / "review.md"
            self.assert_item(repo, review, REVIEW, "major", "severe", "R-01", "Severity")
            self.assert_item(repo, review, REVIEW, "**Impact:** bad. ", "", "R-01", "Impact")
            self.assert_item(repo, review, REVIEW, "non-blocking", "maybe", "P-01", "Classification")
            self.assert_item(repo, review, REVIEW, "**Criterion:** AC-01. ", "", "P-01", "Criterion")
            execution = spec.parent / "execution.md"
            self.assert_item(repo, execution, EXECUTION, "Reason: simple. ", "", "D-01", "Reason")
            self.assert_item(repo, execution, EXECUTION, "D-01", "D-1", "D-NN")

    def test_closed_findings_need_less(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-demo")
            review = repo / ".sdlc/specs/001-demo/review.md"
            closed = "- **R-02 — Old.** **Severity:** minor. **Status:** closed (`abc`). **Original evidence:** gone.\n"
            note = "- **D-01 to D-03:** consistent.\n"
            review.write_text(REVIEW.replace(FINDING, FINDING + closed).replace(POINT, POINT + note), encoding="utf-8")
            self.assertEqual(check_json(repo, ".sdlc/specs/001-demo/review.md")["errors"], [])

    def test_change_record_scaffold_and_instructions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            self.assertEqual(run_sdlc(repo, "new", "change", "tidy", "--apply").returncode, 0)
            record = repo / ".sdlc/changes/001-tidy/execution.md"
            self.assertFalse(check_json(repo, "001", "--stage", "code")["ok"])
            edit(record, "<verbatim instruction>", "Tidy it")
            edit(record, "<observable result>", "tidy")
            edit(record, "<command or manual check>", "look")
            edit(record, "none | <trigger> — user chose to proceed | <trigger> — skipped, see Pending items", "none")
            payload = check_json(repo, "001", "--stage", "code")
            self.assertTrue(payload["ok"], payload["errors"])
            edit(record, " · Check: look", "")
            payload = check_json(repo, "001", "--stage", "code")
            self.assertEqual(codes(payload["errors"]), {"ITEM_INVALID"})
            self.assertIn("Check", payload["errors"][0]["message"])


if __name__ == "__main__":
    unittest.main()


CAPABILITY = """# Approval

## Purpose

How an artifact gets approved.

## Requirements

### Requirement: Explicit approval

The tool SHALL approve only on request.

#### Scenario: Approved on request

- WHEN the user approves
- THEN the status is `approved`
"""

DECISION = """# Keep one file

## Context and Problem Statement

The tool must be auditable.

## Considered Options

- One standard-library file

## Decision Outcome

One standard-library file, because it can be read in one pass.
"""

KEYWORDS_PT = "shall=DEVE\nmust=PRECISA\nwhen=QUANDO\nthen=ENTÃO\n"


class TestDocCheck(unittest.TestCase):
    """`sdlc check` on the living documentation: structure, not prose."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ("project-context.md", "implementation.md"):
            self.write(f".sdlc/{name}", "# X\n")

    def write(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def check(self, rel: str, text: str | None = None) -> tuple[int, list[dict]]:
        if text is not None:
            self.write(rel, text)
        proc = run_sdlc(self.root, "check", rel, "--json")
        return proc.returncode, json.loads(proc.stdout or proc.stderr)["errors"]

    def assert_refused(self, rel: str, text: str, reason: str, line: int | None = None) -> None:
        code, errors = self.check(rel, text)
        self.assertEqual(code, 1, errors)
        found = [e for e in errors if reason in e["message"]]
        self.assertTrue(found, errors)
        if line is not None:
            self.assertEqual(found[0]["line"], line)
            self.assertIn(f"line {line}:", found[0]["message"])

    def test_valid_capability_and_decision_pass_without_changing_anything(self) -> None:
        extra = CAPABILITY + "\n## Notes\n\nFree text.\n\n```md\n### Requirement: Explicit approval\n```\n"
        self.assertEqual(self.check("docs/specs/approval.md", extra), (0, []))
        self.assertEqual(self.check("docs/decisions/0001-keep-one-file.md", DECISION), (0, []))
        self.assertEqual((self.root / "docs/specs/approval.md").read_text(encoding="utf-8"), extra)

    def test_templates_have_the_checked_structure(self) -> None:
        templates = REPO_ROOT / "skills" / "sdlc-lite" / "templates"
        for rel, name in (("docs/specs/x.md", "capability.md"), ("docs/decisions/0001-x.md", "decision.md")):
            self.assertEqual(self.check(rel, (templates / name).read_text(encoding="utf-8")), (0, []))

    def test_capability_refusals(self) -> None:
        rel = "docs/specs/approval.md"
        requirement = CAPABILITY[CAPABILITY.index("### Requirement:") :]
        cases = [
            (CAPABILITY.replace("# Approval\n", "Approval\n"), "'# <title>'", 1),
            (CAPABILITY.replace("## Purpose\n\nHow an artifact gets approved.\n", ""), "'## Purpose' section", 1),
            (CAPABILITY.replace("How an artifact gets approved.", "<!-- later -->"), "'## Purpose' is empty", 3),
            (CAPABILITY.replace("How an artifact gets approved.", "```\ncode\n```"), "'## Purpose' is empty", 3),
            (CAPABILITY.replace("## Requirements", "## Behavior"), "'## Requirements' section", 1),
            (CAPABILITY[: CAPABILITY.index("### Requirement:")], "no '### Requirement:'", 7),
            (CAPABILITY.replace("Requirement: Explicit approval", "Requirement:"), "has no name", 9),
            (CAPABILITY + "\n" + requirement, "is repeated", 18),
            (CAPABILITY.replace("SHALL approve", "approves"), "SHALL or MUST", 9),
            (CAPABILITY.replace("SHALL approve", "shall approve"), "SHALL or MUST", 9),
            (CAPABILITY.replace("The tool SHALL approve only on request.", "```\nSHALL\n```"), "SHALL or MUST", 9),
            (CAPABILITY.replace("#### Scenario:", "#### Example:"), "no '#### Scenario:'", 9),
            (CAPABILITY.replace("- WHEN the user", "- When the user"), "WHEN and THEN", 9),
            (CAPABILITY.replace("- THEN the status", "- and the status"), "WHEN and THEN", 9),
            (CAPABILITY + "\n```\n", "code block is never closed", 18),
        ]
        for text, reason, line in cases:
            with self.subTest(reason=reason, text=text):
                self.assert_refused(rel, text, reason, line)

    def test_comment_marker_in_inline_code_hides_nothing(self) -> None:
        rel = "docs/specs/approval.md"
        for sentence in (
            "The tool ignores `<!--` markers and SHALL skip them.",
            "The tool reads ``a ` <!--`` and SHALL skip it. <!-- note -->",
        ):
            with self.subTest(sentence=sentence):
                text = CAPABILITY.replace("The tool SHALL approve only on request.", sentence)
                self.assertEqual(self.check(rel, text), (0, []))
        hidden = CAPABILITY.replace("The tool SHALL approve only on request.", "`x` <!-- SHALL -->")
        self.assert_refused(rel, hidden, "SHALL or MUST", 9)

    def test_repeated_required_section_is_refused(self) -> None:
        again = CAPABILITY + "\n## Requirements\n\n### Requirement: Explicit approval\n\nThe tool SHALL.\n"
        self.assert_refused("docs/specs/approval.md", again, "'## Requirements' section is repeated", 18)
        self.assert_refused(
            "docs/specs/approval.md", CAPABILITY + "\n## Purpose\n", "'## Purpose' section is repeated", 18
        )
        self.assert_refused(
            "docs/decisions/0001-keep-one-file.md",
            DECISION + "\n## Decision Outcome\n",
            "'## Decision Outcome' section is repeated",
            DECISION.count("\n") + 2,
        )

    def test_decision_refusals(self) -> None:
        rel = "docs/decisions/0001-keep-one-file.md"
        for bad in ("docs/decisions/keep-one-file.md", "docs/decisions/001-x.md", "docs/decisions/0001-Keep_File.md"):
            with self.subTest(name=bad):
                self.assert_refused(bad, DECISION, "NNNN-<kebab-title>.md")
        self.assert_refused(rel, DECISION.replace("# Keep one file\n", "Keep one file\n"), "'# <title>'", 1)
        for heading in ("Context and Problem Statement", "Considered Options", "Decision Outcome"):
            with self.subTest(heading=heading):
                self.assert_refused(rel, DECISION.replace(f"## {heading}", "## Other"), f"'## {heading}' section", 1)
                start = DECISION.index(f"## {heading}")
                end = DECISION.find("\n## ", start + 3)
                empty = DECISION[:start] + f"## {heading}\n\n### Sub\n" + (DECISION[end:] if end > 0 else "")
                self.assert_refused(rel, empty, f"'## {heading}' is empty")

    def test_project_keywords_replace_the_english_ones(self) -> None:
        portuguese = (
            CAPABILITY.replace("SHALL approve", "DEVE aprovar")
            .replace("- WHEN", "- QUANDO")
            .replace("- THEN", "- ENTÃO")
        )
        rel = "docs/specs/approval.md"
        self.assert_refused(rel, portuguese, "SHALL or MUST")
        keywords = self.write(".sdlc/keywords.properties", "# pt-BR\n" + KEYWORDS_PT)
        self.assertEqual(self.check(rel, portuguese), (0, []))
        self.assert_refused(rel, CAPABILITY, "DEVE or PRECISA")
        self.assertEqual(keywords.read_text(encoding="utf-8"), "# pt-BR\n" + KEYWORDS_PT)

    def test_incomplete_keyword_file_is_an_error_naming_the_key(self) -> None:
        rel = "docs/specs/approval.md"
        for key in ("shall", "must", "when", "then"):
            lines = KEYWORDS_PT.splitlines()
            missing = "\n".join(line for line in lines if not line.startswith(f"{key}="))
            empty = "\n".join(f"{key}=" if line.startswith(f"{key}=") else line for line in lines)
            for text in (missing, empty):
                with self.subTest(key=key, text=text):
                    self.write(".sdlc/keywords.properties", text)
                    self.assert_refused(rel, CAPABILITY, f"'{key}'")

    def test_stage_does_not_apply(self) -> None:
        self.write("docs/specs/approval.md", CAPABILITY)
        proc = run_sdlc(self.root, "check", "docs/specs/approval.md", "--stage", "code")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("do not apply", proc.stderr)


class TestSdlcCommandLine(unittest.TestCase):
    """The few tests that go through the real command line: exit codes, streams, and the plain text output."""

    def test_exit_codes_streams_and_text_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            ok = run_sdlc_cli(repo, "new", "spec", "cli-check")
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("[dry-run] spec 001-cli-check", ok.stdout)
            refused = run_sdlc_cli(repo, "new", "spec", "Bad Slug")
            self.assertEqual(refused.returncode, 1)
            self.assertIn("Invalid slug", refused.stderr)
            self.assertEqual(refused.stdout, "")
            usage = run_sdlc_cli(repo, "new", "spec", "x", "--nope")
            self.assertEqual(usage.returncode, 2)

    def test_in_process_and_command_line_agree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            inside = run_sdlc(repo, "new", "bug", "same-answer", "--json")
            outside = run_sdlc_cli(repo, "new", "bug", "same-answer", "--json")
            self.assertEqual(inside.returncode, outside.returncode)
            self.assertEqual(json.loads(inside.stdout), json.loads(outside.stdout))


def commit_item(repo: Path, message: str = "docs: items") -> None:
    run_git(repo, "add", ".sdlc")
    run_git(repo, "commit", "-m", message)


def archive(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return run_sdlc(repo, "archive", *args, "--json")


def archive_state(repo: Path) -> tuple[str, ...]:
    """Everything a refused or failed archive must leave untouched."""
    return (
        *worktree_snapshot(repo),
        run_git(repo, "tag", "--list").stdout,
        run_git(repo, "ls-files", "--stage").stdout,
    )


class TestSdlcArchive(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo, self.origin = create_temp_repo(Path(tmp.name))

    def delivered(self, kind: str, folder: str) -> Path:
        """A committed item of this kind whose review passed on origin/main."""
        if kind == "spec":
            write_spec(self.repo, folder)
            self.assertEqual(run_sdlc(self.repo, "list", "--apply").returncode, 0)
        elif kind == "bug":
            write_bug(self.repo, folder)
        else:
            record = self.repo / ".sdlc" / "changes" / folder / "execution.md"
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text("# EXECUTION\n", encoding="utf-8")
        commit_item(self.repo)
        deliver(self.repo, f"{kind}s/{folder}")
        return self.repo / ".sdlc" / f"{kind}s" / folder

    def assert_refused(self, reason: str, *args: str) -> str:
        message = ""
        for extra in ((), ("--apply",)):
            before = archive_state(self.repo)
            res = archive(self.repo, *args, *extra)
            self.assertNotEqual(res.returncode, 0, res.stdout)
            message = json.loads(res.stdout)["errors"][0]["message"]
            self.assertIn(reason, message)
            self.assertEqual(archive_state(self.repo), before)
        return message

    def test_each_item_type_is_tagged_removed_in_one_commit_and_recovered(self) -> None:
        for kind, folder, ref in (
            ("spec", "001-cart", "001"),
            ("bug", "002-total", "002-total"),
            ("change", "PROJ-7", "PROJ-7"),
        ):
            with self.subTest(kind=kind):
                path = self.delivered(kind, folder)
                rel = f".sdlc/{kind}s/{folder}"
                files = {p.name: p.read_bytes() for p in path.iterdir()}
                tag = f"archive/{kind}/{'002' if kind == 'bug' else ref}"
                head = run_git(self.repo, "rev-parse", "HEAD").stdout
                (self.repo / "mine.txt").write_text("staged\n", encoding="utf-8")
                (self.repo / "loose.txt").write_text("loose\n", encoding="utf-8")
                run_git(self.repo, "add", "mine.txt")
                before = archive_state(self.repo)
                self.assertEqual(archive(self.repo, kind, ref).returncode, 0)
                self.assertEqual(archive_state(self.repo), before)

                res = archive(self.repo, kind, ref, "--apply")
                self.assertEqual(res.returncode, 0, res.stdout)
                payload = json.loads(res.stdout)
                self.assertEqual(payload["tag"], tag)
                self.assertIn(tag, payload["push_command"])
                self.assertEqual(run_git(self.repo, "rev-parse", tag).stdout, head)
                self.assertEqual(run_git(self.repo, "rev-parse", "HEAD~1").stdout, head)
                self.assertFalse(path.exists())
                expected = [f"{rel}/{name}" for name in files]
                if kind == "spec":
                    expected.append(".sdlc/index.md")
                    self.assertNotIn(folder, (self.repo / ".sdlc" / "index.md").read_text(encoding="utf-8"))
                self.assertEqual(commit_files(self.repo, "HEAD"), sorted(expected))
                self.assertEqual(run_git(self.repo, "status", "--porcelain").stdout, "A  mine.txt\n?? loose.txt\n")
                self.assertEqual(run_git(self.origin, "tag", "--list").stdout, "")

                run_git(self.repo, *payload["recovery_command"].split()[1:])
                self.assertEqual({p.name: p.read_bytes() for p in path.iterdir()}, files)
                run_git(self.repo, "reset", "-q")
                run_git(self.repo, "clean", "-qfd")
                run_git(self.repo, "checkout", "-q", "--", ".")

    def test_uncommitted_index_rows_stay_out_of_the_commit(self) -> None:
        self.delivered("spec", "001-cart")
        write_spec(self.repo, "002-draft")
        self.assertEqual(run_sdlc(self.repo, "list", "--apply").returncode, 0)
        self.assertEqual(archive(self.repo, "spec", "001", "--apply").returncode, 0)
        committed = run_git(self.repo, "show", "HEAD:.sdlc/index.md").stdout
        worktree = (self.repo / ".sdlc" / "index.md").read_text(encoding="utf-8")
        self.assertNotIn("002-draft", committed)
        self.assertNotIn("001-cart", committed)
        self.assertIn("002-draft", worktree)
        self.assertNotIn("001-cart", worktree)

    def test_delivered_front_is_archived_without_touching_items(self) -> None:
        seed_front(self.repo, text=VALID + "### add-cart\n- **ID:** 001\n\nCart.\n")
        path = self.delivered("spec", "001-add-cart")
        res = archive(self.repo, "backlog", "checkout", "--apply")
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertEqual(commit_files(self.repo, "HEAD"), [".sdlc/backlog/checkout.md"])
        self.assertTrue(run_git(self.repo, "tag", "--list", "archive/backlog/checkout").stdout)
        self.assertTrue(path.is_dir())
        self.assert_refused("archived", "backlog", "checkout")

    def test_refusals_change_nothing(self) -> None:
        path = self.delivered("spec", "001-cart")
        self.assert_refused("No bug", "bug", "001")
        self.assert_refused("No spec", "spec", "999")
        self.assert_refused("front", "backlog", "nope")
        self.assertNotEqual(archive(self.repo, "epic", "001", "--apply").returncode, 0)
        (path / "notes.md").write_text("untracked\n", encoding="utf-8")
        self.assert_refused("uncommitted", "spec", "001")
        (path / "notes.md").unlink()
        spec = path / "spec.md"
        spec.write_text(spec.read_text(encoding="utf-8") + "edit\n", encoding="utf-8")
        self.assert_refused("uncommitted", "spec", "001")
        run_git(self.repo, "checkout", "-q", "--", ".sdlc")
        write_spec(self.repo, "001-other")
        commit_item(self.repo)
        self.assert_refused("more than one", "spec", "001")

    def test_existing_tag_is_refused_with_the_rename_commands(self) -> None:
        self.delivered("spec", "001-cart")
        run_git(self.repo, "tag", "archive/spec/001")
        message = self.assert_refused("already exists", "spec", "001")
        self.assertIn("git tag archive-previous/spec/001 refs/tags/archive/spec/001", message)
        self.assertIn("git tag -d archive/spec/001", message)

    def test_undelivered_needs_the_flag(self) -> None:
        write_spec(self.repo, "001-cart")
        commit_item(self.repo)
        review = self.repo / ".sdlc" / "specs" / "001-cart" / "review.md"
        review.write_text("**Result:** pass\n", encoding="utf-8")
        commit_item(self.repo, "docs: review not integrated")
        self.assert_refused("not delivered", "spec", "001")
        self.assertEqual(archive(self.repo, "spec", "001", "--undelivered", "--apply").returncode, 0)
        seed_front(self.repo, "empty", VALID)
        self.assert_refused("not delivered", "backlog", "empty")
        seed_front(self.repo)
        self.assert_refused("not delivered", "backlog", "checkout")
        self.assertEqual(archive(self.repo, "backlog", "checkout", "--undelivered", "--apply").returncode, 0)

    def test_commit_refused_by_git_leaves_everything_as_before(self) -> None:
        self.delivered("spec", "001-cart")
        write_spec(self.repo, "002-draft")
        run_git(self.repo, "add", ".sdlc/specs/002-draft")
        self.assertEqual(run_sdlc(self.repo, "list", "--apply").returncode, 0)
        hook = self.repo / ".git" / "hooks" / "pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        before = archive_state(self.repo)
        self.assertNotEqual(archive(self.repo, "spec", "001", "--apply").returncode, 0)
        self.assertEqual(archive_state(self.repo), before)

    def test_locked_index_leaves_no_tag_and_shows_git_error(self) -> None:
        self.delivered("spec", "001-cart")
        lock = self.repo / ".git" / "index.lock"
        lock.write_text("", encoding="utf-8")
        before = archive_state(self.repo)
        res = archive(self.repo, "spec", "001", "--apply")
        lock.unlink()
        self.assertNotEqual(res.returncode, 0, res.stdout)
        self.assertIn("Failed to remove", json.loads(res.stdout)["errors"][0]["message"])
        self.assertEqual(archive_state(self.repo), before)

    def test_archived_id_is_reserved_referenced_and_targets_name_the_tag(self) -> None:
        path = self.delivered("spec", "007-cart")
        self.assertEqual(archive(self.repo, "spec", "007", "--apply").returncode, 0)
        run_git(self.repo, "push", "-q", "origin", "HEAD:main")
        made = json.loads(run_sdlc(self.repo, "new", "bug", "next", "--json").stdout)
        self.assertEqual(made["id"], "008-next")
        for taken in ("007", "007-cart"):
            refused = run_sdlc(self.repo, "new", "bug", "again", "--id", taken, "--json")
            self.assertNotEqual(refused.returncode, 0, refused.stdout)
            self.assertIn("archive/spec/007", refused.stdout)
        related = run_sdlc(self.repo, "new", "bug", "linked", "--relates-to", "007", "--apply", "--json")
        self.assertEqual(related.returncode, 0, related.stdout)
        fill_scaffold(self.repo / ".sdlc" / "bugs" / "008-linked" / "bug.md")
        checked = json.loads(run_sdlc(self.repo, "check", ".sdlc/bugs/008-linked", "--json").stdout)
        self.assertTrue(checked["ok"], checked)
        self.assertEqual(checked["warnings"], [])
        for args in (
            ("check", "007"),
            ("check", ".sdlc/specs/007-cart/spec.md"),
            ("state", "007", "blocked", "--reason", "x", "--return-to", "spec"),
            ("round", "007"),
        ):
            with self.subTest(args=args):
                refused = run_sdlc(self.repo, *args, "--json")
                self.assertNotEqual(refused.returncode, 0, refused.stdout)
                self.assertIn("archive/spec/007", refused.stdout)
        run_git(self.repo, "checkout", "-q", "archive/spec/007", "--", str(path.relative_to(self.repo)))
        self.assertEqual(run_sdlc(self.repo, "check", "007", "--json").returncode, 0)

    def test_same_id_of_another_type_on_disk_resolves_normally(self) -> None:
        self.delivered("change", "PROJ-7")
        self.assertEqual(archive(self.repo, "change", "PROJ-7", "--apply").returncode, 0)
        write_spec(self.repo, "PROJ-7-cart")
        self.assertEqual(run_sdlc(self.repo, "check", "PROJ-7", "--json").returncode, 0)

    def test_backlog_state_comes_from_the_tag(self) -> None:
        seed_front(self.repo, text=VALID + "### add-cart\n- **ID:** 001\n\n### fix-total\n- **ID:** 002\n")
        self.delivered("spec", "001-add-cart")
        write_bug(self.repo, "002-fix-total")
        commit_item(self.repo)
        self.assertEqual(archive(self.repo, "spec", "001", "--apply").returncode, 0)
        self.assertEqual(archive(self.repo, "bug", "002", "--undelivered", "--apply").returncode, 0)
        run_git(self.repo, "push", "-q", "origin", "HEAD:main")
        payload = view(self.repo, "checkout")
        self.assertEqual(
            item_states(payload), [("add-cart", "001", "delivered"), ("fix-total", "002", "in progress")]
        )
        self.assertEqual(payload["warnings"], [])

    def test_item_deleted_without_archiving_only_warns(self) -> None:
        self.delivered("change", "PROJ-7")
        run_git(self.repo, "rm", "-rq", ".sdlc/changes/PROJ-7")
        run_git(self.repo, "commit", "-qm", "docs: delete by hand")
        spec = write_spec(self.repo, "001-cart")
        add_header_line(spec, "**Relates to:** PROJ-7")
        res = run_sdlc(self.repo, "check", "001", "--json")
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertEqual([w["code"] for w in json.loads(res.stdout)["warnings"]], ["DELETED_RELATED_ID"])
        self.assertIn("DELETED_RELATED_ID", run_sdlc(self.repo, "check", "001").stdout)
        spec.write_text(spec.read_text(encoding="utf-8").replace("PROJ-7", "PROJ-8"), encoding="utf-8")
        res = run_sdlc(self.repo, "check", "001", "--json")
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(json.loads(res.stdout)["errors"][0]["code"], "UNKNOWN_RELATED_ID")


class TestSdlcBaseAndBranchName(unittest.TestCase):
    """The agent can pass the base branch and the branch name instead of the tool guessing them."""

    def _repo_without_declared_base(self, tmp: str) -> Path:
        repo, _ = create_temp_repo(Path(tmp))
        (repo / ".sdlc" / "project-context.md").write_text("# PROJECT CONTEXT\n\nNo base declared.\n", encoding="utf-8")
        run_git(repo, "commit", "-a", "-m", "docs: no base")
        run_git(repo, "push", "origin", "main")
        return repo

    def test_unclear_base_asks_for_the_parameter_and_the_parameter_resolves_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._repo_without_declared_base(tmp)
            refused = run_sdlc(repo, "new", "spec", "needs-base", "--json")
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("--base", json.loads(refused.stdout)["errors"][0]["message"])
            run_git(repo, "branch", "-f", "develop", "main")
            run_git(repo, "push", "origin", "develop")
            created = run_sdlc(repo, "new", "spec", "needs-base", "--base", "develop", "--apply", "--json")
            self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
            self.assertEqual(json.loads(created.stdout)["base_branch"], "origin/develop")
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "feature/001-needs-base")
            unsafe = run_sdlc(repo, "new", "spec", "other", "--base", "--upload-pack=x", "--json")
            self.assertNotEqual(unsafe.returncode, 0)

    def test_declared_base_still_works_without_the_parameters(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            plain = json.loads(run_sdlc(repo, "new", "bug", "plain", "--json").stdout)
            self.assertEqual((plain["base_branch"], plain["branch"]), ("origin/main", "fix/001-plain"))

    def test_custom_branch_name_is_used_recorded_and_found_by_the_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            created = run_sdlc(repo, "new", "spec", "named", "--branch-name", "team/JIRA-1_named", "--apply", "--json")
            self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "team/JIRA-1_named")
            spec = repo / ".sdlc" / "specs" / "001-named" / "spec.md"
            self.assertIn("**Branch:** `team/JIRA-1_named`", spec.read_text(encoding="utf-8"))
            (spec.parent / "execution.md").write_text(EXECUTION_BODY, encoding="utf-8")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "feat(001): deliver")
            run_git(repo, "push", "-u", "origin", "team/JIRA-1_named")
            situation = round_json(repo, "001")
            self.assertEqual(situation["last_branch"], "team/JIRA-1_named")
            self.assertEqual(situation["continue"]["branch"], "team/JIRA-1_named")
            run_git(repo, "checkout", "-q", "main")
            run_git(repo, "merge", "--no-ff", "-m", "merge", "team/JIRA-1_named")
            run_git(repo, "push", "origin", "main")
            renamed = run_sdlc(repo, "round", "001", "--branch", "new", "--branch-name", "team/JIRA-1_round2", "--apply", "--json")
            self.assertEqual(renamed.returncode, 0, renamed.stdout + renamed.stderr)
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "team/JIRA-1_round2")

    def test_change_record_with_custom_branch_records_it_and_unsafe_names_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            created = run_sdlc(repo, "new", "change", "--id", "QA-7", "--branch-name", "qa/fix-7", "--apply", "--json")
            self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
            record = repo / ".sdlc" / "changes" / "QA-7" / "execution.md"
            self.assertIn("**Branch:** `qa/fix-7`", record.read_text(encoding="utf-8"))
            self.assertEqual(item_branch(record.parent), "qa/fix-7")
            for bad in ("-x", "a..b", "a b", "x/"):
                refused = run_sdlc(repo, "new", "change", "--branch-name", bad, "--json")
                self.assertNotEqual(refused.returncode, 0, bad)

    def test_default_branch_name_keeps_the_header_free_of_a_branch_line_for_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            run_sdlc(repo, "new", "change", "--id", "QA-8", "--apply")
            record = repo / ".sdlc" / "changes" / "QA-8" / "execution.md"
            self.assertNotIn("**Branch:**", record.read_text(encoding="utf-8"))
            self.assertEqual(item_branch(record.parent), "change/QA-8")


def item_branch(folder: Path) -> str:
    return sdlc_module.item_branch_name(folder)


class TestSdlcApprovalCommitCarriesTheIndex(unittest.TestCase):
    def test_a_new_item_after_an_approval_needs_no_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            created = run_sdlc(repo, "new", "spec", "first", "--apply", "--json")
            self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
            spec = repo / ".sdlc" / "specs" / "001-first" / "spec.md"
            fill_scaffold(spec)
            approved = run_sdlc(repo, "state", "001", "approved", "--apply", "--json")
            self.assertEqual(approved.returncode, 0, approved.stdout + approved.stderr)
            self.assertTrue(json.loads(approved.stdout)["index_updated"])
            self.assertEqual(run_git(repo, "status", "--porcelain").stdout, "")
            run_git(repo, "push", "-u", "origin", "feature/001-first")
            second = run_sdlc(repo, "new", "spec", "second", "--apply", "--json")
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)

