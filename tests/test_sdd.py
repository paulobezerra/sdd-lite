"""Automated tests for skills/sdd-lite/scripts/sdd.py.

Uses Python standard library unittest only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SDD_SCRIPT = REPO_ROOT / "skills" / "sdd-lite" / "scripts" / "sdd.py"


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


def run_sdd(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SDD_SCRIPT), *args],
        cwd=str(cwd),
        shell=False,
        capture_output=True,
        text=True,
        check=False,
    )


def create_temp_repo(base_tmp: Path, *, backlog_path: str | None = None) -> tuple[Path, Path]:
    """Create a bare origin repo and a working clone with .sdd/project-context.md."""
    origin = base_tmp / "origin.git"
    work = base_tmp / "work"
    origin.mkdir()
    run_git(origin, "init", "--bare", "-b", "main")
    run_git(base_tmp, "clone", str(origin), str(work))
    run_git(work, "config", "user.name", "Test User")
    run_git(work, "config", "user.email", "test@example.com")

    sdd_dir = work / ".sdd"
    sdd_dir.mkdir(parents=True, exist_ok=True)
    backlog_line = (
        f"\nBacklog path: `{backlog_path}`\n"
        if backlog_path
        else "\nBacklog path: `.sdd/backlog.md`\n"
    )
    (sdd_dir / "project-context.md").write_text(
        "# PROJECT CONTEXT — Sample\n\n"
        "## Conventions\n\n"
        "The origin integration branch for new feature and bug branches is `origin/main`.\n"
        + backlog_line,
        encoding="utf-8",
    )
    run_git(work, "add", ".sdd/project-context.md")
    run_git(work, "commit", "-m", "chore: init repo")
    run_git(work, "push", "-u", "origin", "main")
    return work, origin


def write_spec(
    repo: Path,
    folder_name: str,
    *,
    title: str = "Sample Spec",
    status: str = "proposed",
    origin_text: str = "Direct request.",
    approved_commit: str | None = None,
) -> Path:
    spec_dir = repo / ".sdd" / "specs" / folder_name
    spec_dir.mkdir(parents=True, exist_ok=True)
    approved_line = f"**Approved commit:** {approved_commit}\n" if approved_commit else ""
    content = (
        f"# SPEC — {title}\n\n"
        f"**ID:** {folder_name} · **Status:** {status} · **Date:** 2026-12-22\n"
        f"**Branch:** `feature/{folder_name}`\n"
        f"{approved_line}\n"
        f"## Origin\n\n{origin_text}\n\n"
        "## Need\n\nNeed description.\n\n"
        "## Scope\n\n- **Included:** item\n\n"
        "## Acceptance criteria\n\n- **AC-01:** given x, when y, then z.\n\n"
        "## Impacts and verifications\n\n- **Risk triggers:** none\n"
    )
    spec_file = spec_dir / "spec.md"
    spec_file.write_text(content, encoding="utf-8")
    return spec_file


def write_bug(
    repo: Path,
    folder_name: str,
    *,
    title: str = "Sample Bug",
    status: str = "open",
) -> Path:
    bug_dir = repo / ".sdd" / "bugs" / folder_name
    bug_dir.mkdir(parents=True, exist_ok=True)
    content = (
        f"# BUG — {title}\n\n"
        f"**ID:** {folder_name} · **Status:** {status} · **Date:** 2026-12-22\n"
        f"**Branch:** `fix/{folder_name}`\n\n"
        "## Problem\n\nBroken behavior.\n\n"
        "## Open decisions\n\nNone\n"
    )
    bug_file = bug_dir / "bug.md"
    bug_file.write_text(content, encoding="utf-8")
    return bug_file


class TestSddListAndIndex(unittest.TestCase):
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

            # Dry-run without --apply does not write .sdd/index.md
            dry = run_sdd(repo, "list", "--json")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            payload = json.loads(dry.stdout)
            self.assertEqual(payload["schema_version"], 1)
            self.assertTrue(payload["ok"])
            self.assertFalse(payload["applied"])
            self.assertTrue(payload["changed"])
            self.assertEqual(len(payload["items"]), 2)
            self.assertFalse((repo / ".sdd" / "index.md").exists())

            # Status filter + include bugs
            filtered = run_sdd(repo, "list", "--status", "open", "--include-bugs", "--json")
            self.assertEqual(filtered.returncode, 0, filtered.stderr)
            f_payload = json.loads(filtered.stdout)
            self.assertEqual(len(f_payload["items"]), 1)
            self.assertEqual(f_payload["items"][0]["id"], "003-crash")
            self.assertEqual(f_payload["items"][0]["kind"], "bug")

            # Apply writes .sdd/index.md
            first = run_sdd(repo, "list", "--apply", "--json")
            self.assertEqual(first.returncode, 0, first.stderr)
            p1 = json.loads(first.stdout)
            self.assertTrue(p1["applied"])
            self.assertTrue(p1["changed"])
            index_path = repo / ".sdd" / "index.md"
            self.assertTrue(index_path.is_file())
            content_first = index_path.read_text(encoding="utf-8")
            self.assertIn("| ID | Title | Status | Front | Link |", content_first)
            self.assertIn("001-alpha", content_first)
            self.assertIn("core", content_first)
            self.assertIn("[spec.md](specs/001-alpha/spec.md)", content_first)
            self.assertIn("002-beta", content_first)
            self.assertNotIn("003-crash", content_first)

            # Second --apply is byte-for-byte idempotent (changed: false)
            second = run_sdd(repo, "list", "--apply", "--json")
            self.assertEqual(second.returncode, 0, second.stderr)
            p2 = json.loads(second.stdout)
            self.assertTrue(p2["applied"])
            self.assertFalse(p2["changed"])
            self.assertEqual(index_path.read_text(encoding="utf-8"), content_first)


class TestSddNew(unittest.TestCase):
    def test_new_spec_dry_run_apply_and_repeat_refusal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-existing", title="Existing", status="approved", approved_commit="1111111")
            write_bug(repo, "002-existing-bug", title="Existing bug", status="open")
            (repo / ".sdd" / "backlog.md").write_text(
                "# Backlog\n\n- **003-planned-item:** Planned work\n",
                encoding="utf-8",
            )
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: seed specs bugs backlog")
            run_git(repo, "push", "origin", "main")

            # Dry-run previews next free ID = 004 without creating files or branch
            dry = run_sdd(repo, "new", "spec", "widget-api", "--json")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            dp = json.loads(dry.stdout)
            self.assertEqual(dp["schema_version"], 1)
            self.assertTrue(dp["ok"])
            self.assertFalse(dp["applied"])
            self.assertEqual(dp["id"], "004-widget-api")
            self.assertEqual(dp["branch"], "feature/004-widget-api")
            self.assertFalse((repo / ".sdd" / "specs" / "004-widget-api").exists())
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "main")

            # Apply creates spec from template, creates branch, and updates .sdd/index.md
            applied = run_sdd(repo, "new", "spec", "widget-api", "--title", "Widget API", "--apply", "--json")
            self.assertEqual(applied.returncode, 0, applied.stderr)
            ap = json.loads(applied.stdout)
            self.assertTrue(ap["applied"])
            self.assertEqual(ap["id"], "004-widget-api")
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "feature/004-widget-api")
            spec_file = repo / ".sdd" / "specs" / "004-widget-api" / "spec.md"
            self.assertTrue(spec_file.is_file())
            spec_text = spec_file.read_text(encoding="utf-8")
            self.assertIn("# SPEC — Widget API", spec_text)
            self.assertIn("**ID:** 004-widget-api · **Status:** proposed", spec_text)
            self.assertIn("**Branch:** `feature/004-widget-api`", spec_text)
            self.assertNotIn("<C1-short-sha>", spec_text)
            self.assertIn("004-widget-api", (repo / ".sdd" / "index.md").read_text(encoding="utf-8"))

            # Commit created files so tree is clean, then repeat with same explicit ID -> must fail safely
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: add 004")
            repeat = run_sdd(repo, "new", "spec", "widget-api", "--id", "004", "--apply", "--json")
            self.assertNotEqual(repeat.returncode, 0)
            rp = json.loads(repeat.stdout)
            self.assertEqual(rp["schema_version"], 1)
            self.assertFalse(rp["ok"])
            self.assertEqual(spec_file.read_text(encoding="utf-8"), spec_text)

    def test_new_bug_creates_fix_branch_and_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            res = run_sdd(repo, "new", "bug", "null-pointer", "--apply", "--json")
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["id"], "001-null-pointer")
            self.assertEqual(payload["branch"], "fix/001-null-pointer")
            self.assertEqual(run_git(repo, "branch", "--show-current").stdout.strip(), "fix/001-null-pointer")
            bug_file = repo / ".sdd" / "bugs" / "001-null-pointer" / "bug.md"
            self.assertTrue(bug_file.is_file())
            self.assertIn("**ID:** 001-null-pointer · **Status:** open", bug_file.read_text(encoding="utf-8"))
            self.assertFalse((repo / ".sdd" / "index.md").exists())

    def test_new_refuses_dirty_tree_existing_branch_and_id_collision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = create_temp_repo(Path(tmp))
            write_spec(repo, "001-first")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "docs: add 001")
            run_git(repo, "push", "origin", "main")

            # Existing branch refusal
            run_git(repo, "branch", "feature/002-taken")
            taken = run_sdd(repo, "new", "spec", "taken", "--apply", "--json")
            self.assertNotEqual(taken.returncode, 0)
            self.assertFalse(json.loads(taken.stdout)["ok"])
            self.assertFalse((repo / ".sdd" / "specs" / "002-taken").exists())

            # Explicit ID collision refusal
            collide = run_sdd(repo, "new", "spec", "other", "--id", "001", "--apply", "--json")
            self.assertNotEqual(collide.returncode, 0)
            self.assertFalse(json.loads(collide.stdout)["ok"])
            self.assertFalse((repo / ".sdd" / "specs" / "001-other").exists())

            # Dirty working tree refusal
            (repo / "dirty.txt").write_text("uncommitted\n", encoding="utf-8")
            dirty = run_sdd(repo, "new", "spec", "clean-check", "--apply", "--json")
            self.assertNotEqual(dirty.returncode, 0)
            self.assertFalse(json.loads(dirty.stdout)["ok"])
            self.assertFalse((repo / ".sdd" / "specs" / "002-clean-check").exists())

    def test_safety_rejects_path_traversal_and_symlink_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo, _ = create_temp_repo(tmp_path)
            outside = tmp_path / "outside"
            outside.mkdir()

            # Path traversal in slug
            bad_slug = run_sdd(repo, "new", "spec", "../escape", "--apply", "--json")
            self.assertNotEqual(bad_slug.returncode, 0)
            self.assertEqual(json.loads(bad_slug.stdout)["schema_version"], 1)

            # Symlink escape in .sdd/specs
            specs_link = repo / ".sdd" / "specs"
            os.symlink(outside, specs_link)
            escaped = run_sdd(repo, "list", "--apply", "--json")
            self.assertNotEqual(escaped.returncode, 0)
            self.assertFalse((outside / "index.md").exists())


if __name__ == "__main__":
    unittest.main()
