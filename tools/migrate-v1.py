#!/usr/bin/env python3
"""Standalone V1-to-.sdlc migration tool for SDLC Lite repositories.

Moves tracked files under .specs/ to .sdlc/ (.specs/features/ -> .sdlc/specs/)
via ``git mv``, updates path references in living files directly at .specs/
root while leaving historical subdirectory artifacts untouched, and optionally
updates tracked UTF-8 files outside .specs/ when explicitly authorized.

Python standard library only (verified on Python 3.13).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

RE_SPECS_FEATURES_EXACT = re.compile(
    r"(?<![A-Za-z0-9_.-])\.specs/features(?![A-Za-z0-9_/-])"
)
RE_SPECS_EXACT = re.compile(r"(?<![A-Za-z0-9_.-])\.specs(?![A-Za-z0-9_/-])")


class PreconditionError(Exception):
    """Raised when a repository precondition or git invocation fails."""


@dataclass(frozen=True)
class LineChange:
    line_no: int
    old_line: str
    new_line: str


@dataclass(frozen=True)
class FileUpdate:
    rel_path: str
    new_text: str
    changes: list[LineChange]


def run_git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[bytes]:
    """Run a git command with shell=False and return raw bytes output."""
    try:
        return subprocess.run(
            ["git", *args],
            cwd=cwd,
            shell=False,
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise PreconditionError(f"Failed to execute git: {exc}") from exc


def require_git_ok(args: list[str], cwd: Path, error_prefix: str) -> bytes:
    """Run git and raise PreconditionError on non-zero exit status."""
    result = run_git(args, cwd=cwd)
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        msg = f"{error_prefix}: {detail}" if detail else error_prefix
        raise PreconditionError(msg)
    return result.stdout


def parse_nul_paths(raw: bytes) -> list[str]:
    """Decode NUL-separated POSIX paths returned by git ls-files -z."""
    if not raw:
        return []
    return sorted(
        item.decode("utf-8", errors="surrogateescape")
        for item in raw.split(b"\x00")
        if item
    )


def map_destination(src: str) -> str:
    """Map a tracked .specs/ path to its .sdlc/ destination."""
    if src.startswith(".specs/features/"):
        return ".sdlc/specs/" + src[len(".specs/features/") :]
    return ".sdlc/" + src[len(".specs/") :]


def collect_feature_folders(tracked_specs_files: list[str]) -> list[str]:
    """Return migrated feature folder names sorted longest-first."""
    folders: set[str] = set()
    prefix = ".specs/features/"
    for src in tracked_specs_files:
        if src.startswith(prefix):
            rest = src[len(prefix) :]
            if "/" in rest:
                folders.add(rest.split("/", 1)[0])
    return sorted(folders, key=lambda name: (-len(name), name))


def compile_feature_patterns(
    feature_folders: list[str],
) -> list[tuple[re.Pattern[str], str]]:
    """Compile rule-5 relative feature link patterns for living root files."""
    patterns: list[tuple[re.Pattern[str], str]] = []
    for folder in feature_folders:
        pattern = re.compile(
            rf"(?<![A-Za-z0-9_./-])(\./)?features/{re.escape(folder)}(?=/|$|[^A-Za-z0-9_.-])"
        )
        patterns.append((pattern, folder))
    return patterns


def rewrite_line(
    line: str,
    feature_patterns: list[tuple[re.Pattern[str], str]] | None = None,
) -> str:
    """Apply deterministic path substitutions to a single line body."""
    updated = line.replace(".specs/features/", ".sdlc/specs/")
    updated = RE_SPECS_FEATURES_EXACT.sub(".sdlc/specs", updated)
    updated = updated.replace(".specs/", ".sdlc/")
    updated = RE_SPECS_EXACT.sub(".sdlc", updated)
    if feature_patterns:
        for pattern, folder in feature_patterns:
            updated = pattern.sub(
                lambda m, f=folder: f"{m.group(1) or ''}specs/{f}",
                updated,
            )
    return updated


def split_line_ending(raw_line: str) -> tuple[str, str]:
    """Split a line into (body, ending) preserving CRLF or LF."""
    if raw_line.endswith("\r\n"):
        return raw_line[:-2], "\r\n"
    if raw_line.endswith("\n"):
        return raw_line[:-1], "\n"
    return raw_line, ""


def plan_file_update(
    file_path: Path,
    display_rel_path: str,
    feature_patterns: list[tuple[re.Pattern[str], str]] | None = None,
) -> FileUpdate | None:
    """Inspect a UTF-8 file and return planned line updates, or None if unchanged/non-UTF-8."""
    if file_path.is_symlink() or not file_path.is_file():
        return None
    try:
        text = file_path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None

    changes: list[LineChange] = []
    rebuilt: list[str] = []
    for line_no, raw_line in enumerate(text.splitlines(keepends=True), start=1):
        body, ending = split_line_ending(raw_line)
        new_body = rewrite_line(body, feature_patterns=feature_patterns)
        if new_body != body:
            changes.append(LineChange(line_no=line_no, old_line=body, new_line=new_body))
        rebuilt.append(new_body + ending)

    if not changes:
        return None
    return FileUpdate(
        rel_path=display_rel_path,
        new_text="".join(rebuilt),
        changes=changes,
    )


def check_preconditions(
    target_path: Path,
) -> tuple[Path, list[str], list[str], list[str]]:
    """Enforce all 5 repository preconditions and collect tracked/ignored paths."""
    if not target_path.exists() or not target_path.is_dir():
        raise PreconditionError(f"Target path is not an existing directory: {target_path}")

    toplevel_raw = require_git_ok(
        ["rev-parse", "--show-toplevel"],
        cwd=target_path,
        error_prefix=f"Target path is not inside a Git repository ({target_path})",
    )
    repo_root = Path(toplevel_raw.decode("utf-8").strip()).resolve()

    specs_dir = repo_root / ".specs"
    if not specs_dir.is_dir():
        raise PreconditionError(
            f"Source directory '.specs/' does not exist at repository root: {repo_root}"
        )

    sdlc_path = repo_root / ".sdlc"
    if os.path.lexists(sdlc_path):
        raise PreconditionError(
            f"Destination '.sdlc' already exists at repository root: {repo_root}"
        )

    status_raw = require_git_ok(
        ["status", "--porcelain"],
        cwd=repo_root,
        error_prefix="Unable to inspect Git working tree status",
    )
    if status_raw.strip():
        raise PreconditionError(
            "Git working tree is not clean (modified, staged, or untracked files present). "
            "Commit or stash all changes before running migration."
        )

    tracked_specs = parse_nul_paths(
        require_git_ok(
            ["ls-files", "-z", "--", ".specs"],
            cwd=repo_root,
            error_prefix="Unable to list tracked files under .specs/",
        )
    )
    if not tracked_specs:
        raise PreconditionError("No tracked files found under '.specs/'.")

    ignored_specs = parse_nul_paths(
        require_git_ok(
            ["ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--", ".specs"],
            cwd=repo_root,
            error_prefix="Unable to list gitignored files under .specs/",
        )
    )

    all_tracked = parse_nul_paths(
        require_git_ok(
            ["ls-files", "-z"],
            cwd=repo_root,
            error_prefix="Unable to list tracked files in repository",
        )
    )
    external_tracked = [
        rel for rel in all_tracked if rel != ".specs" and not rel.startswith(".specs/")
    ]

    return repo_root, tracked_specs, ignored_specs, external_tracked


def is_specs_root_file(src: str) -> bool:
    """Return True iff src is directly inside .specs/ (depth 1)."""
    parts = PurePosixPath(src).parts
    return len(parts) == 2 and parts[0] == ".specs"


def print_report(
    *,
    repo_arg: str,
    apply_mode: bool,
    update_external: bool,
    moves: list[tuple[str, str]],
    living_updates: list[FileUpdate],
    ignored_specs: list[str],
    external_updates: list[FileUpdate],
) -> None:
    """Print deterministic preview or execution report to stdout."""
    if not apply_mode:
        print("PREVIEW MODE (read-only; no files or Git index entries modified)")
    elif update_external:
        print("APPLY MODE (--apply --update-external; all changes staged, no commit created)")
    else:
        print("APPLY MODE (--apply; changes staged, external files untouched, no commit created)")

    print()
    move_heading = "Moved tracked files (.specs/ -> .sdlc/)" if apply_mode else "Planned moves (.specs/ -> .sdlc/)"
    print(f"{move_heading}: {len(moves)}")
    for src, dst in moves:
        print(f"  {src} -> {dst}")
    print(
        "  Note: historical files in subdirectories (such as features/ and bugs/) "
        "are moved without modifying their contents."
    )

    print()
    living_heading = (
        "Applied path updates in living files at .specs/ root"
        if apply_mode
        else "Planned path updates in living files at .specs/ root"
    )
    living_line_count = sum(len(item.changes) for item in living_updates)
    print(f"{living_heading}: {len(living_updates)} file(s), {living_line_count} line(s)")
    if living_updates:
        for item in living_updates:
            for change in item.changes:
                print(
                    f"  {item.rel_path}:{change.line_no}: "
                    f"{change.old_line} -> {change.new_line}"
                )
    else:
        print("  (none)")

    if ignored_specs:
        print()
        print(f"Gitignored files under .specs/ (left untouched): {len(ignored_specs)}")
        for rel in ignored_specs:
            print(f"  {rel}")

    print()
    external_line_count = sum(len(item.changes) for item in external_updates)
    print(
        "External .specs references (outside .specs/): "
        f"{len(external_updates)} file(s), {external_line_count} line(s)"
    )
    if external_updates:
        if apply_mode and update_external:
            print(
                "  Updated and staged because --update-external was explicitly provided:"
            )
        else:
            print(
                "  Warning: tracked files outside .specs/ still reference '.specs'. "
                "Update these references so tools, agent instructions, or ignore rules "
                "point to '.sdlc/' after migration:"
            )
        for item in external_updates:
            for change in item.changes:
                print(
                    f"  {item.rel_path}:{change.line_no}: "
                    f"{change.old_line} -> {change.new_line}"
                )
        if not (apply_mode and update_external):
            print(
                "  Note: external files were NOT modified. Pass --apply --update-external "
                "to apply and stage these external updates."
            )
    else:
        print("  (none)")

    print()
    print("Summary:")
    print(f"  Tracked .specs/ files {'moved' if apply_mode else 'to move'}: {len(moves)}")
    print(
        f"  Living root files {'updated' if apply_mode else 'to update'}: "
        f"{len(living_updates)} ({living_line_count} line(s))"
    )
    print(f"  Gitignored .specs/ files untouched: {len(ignored_specs)}")
    external_state = (
        "updated and staged"
        if (apply_mode and update_external)
        else "warned only (untouched)"
    )
    print(
        f"  External files with .specs references: "
        f"{len(external_updates)} ({external_line_count} line(s), {external_state})"
    )

    print()
    target_suffix = f" {repo_arg}" if repo_arg != "." else ""
    if not apply_mode:
        print("Next steps:")
        print(
            f"  Folder + living root files only: "
            f"python3 tools/migrate-v1.py{target_suffix} --apply"
        )
        print(
            f"  Folder + living root + external files: "
            f"python3 tools/migrate-v1.py{target_suffix} --apply --update-external"
        )
    else:
        print("Next step: review all staged changes with 'git diff --staged' before committing.")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="migrate-v1.py",
        description=(
            "Migrate an SDLC Lite V1 repository from .specs/ (with .specs/features/) "
            "to .sdlc/ (with .sdlc/specs/). Runs in read-only preview mode by default."
        ),
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=".",
        help="Path to the target Git repository (default: current directory).",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help=(
            "Execute the migration via git mv, rewrite living root files at .specs/, "
            "and stage all changes without creating a commit."
        ),
    )
    parser.add_argument(
        "--update-external",
        action="store_true",
        help=(
            "Separate explicit opt-in to also apply and stage proposed .specs updates "
            "in tracked UTF-8 files outside .specs/. Valid only together with --apply."
        ),
    )
    args = parser.parse_args(argv)
    if args.update_external and not args.apply:
        parser.error("--update-external requires --apply.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    target_path = Path(args.repo_path)

    try:
        repo_root, tracked_specs, ignored_specs, external_tracked = check_preconditions(
            target_path
        )

        moves = [(src, map_destination(src)) for src in tracked_specs]
        feature_folders = collect_feature_folders(tracked_specs)
        feature_patterns = compile_feature_patterns(feature_folders)

        living_updates: list[FileUpdate] = []
        for src, dst in moves:
            if not is_specs_root_file(src):
                continue
            update = plan_file_update(
                repo_root / src,
                display_rel_path=dst,
                feature_patterns=feature_patterns,
            )
            if update is not None:
                living_updates.append(update)

        external_updates: list[FileUpdate] = []
        for rel in external_tracked:
            update = plan_file_update(
                repo_root / rel,
                display_rel_path=rel,
                feature_patterns=None,
            )
            if update is not None:
                external_updates.append(update)

        if args.apply:
            for src, dst in moves:
                (repo_root / dst).parent.mkdir(parents=True, exist_ok=True)
                require_git_ok(
                    ["mv", "--", src, dst],
                    cwd=repo_root,
                    error_prefix=f"Failed to move '{src}' to '{dst}'",
                )

            for item in living_updates:
                (repo_root / item.rel_path).write_bytes(item.new_text.encode("utf-8"))
                require_git_ok(
                    ["add", "--", item.rel_path],
                    cwd=repo_root,
                    error_prefix=f"Failed to stage updated living file '{item.rel_path}'",
                )

            if args.update_external:
                for item in external_updates:
                    (repo_root / item.rel_path).write_bytes(
                        item.new_text.encode("utf-8")
                    )
                    require_git_ok(
                        ["add", "--", item.rel_path],
                        cwd=repo_root,
                        error_prefix=f"Failed to stage updated external file '{item.rel_path}'",
                    )

        print_report(
            repo_arg=args.repo_path,
            apply_mode=args.apply,
            update_external=args.update_external,
            moves=moves,
            living_updates=living_updates,
            ignored_specs=ignored_specs,
            external_updates=external_updates,
        )
        return 0
    except PreconditionError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
