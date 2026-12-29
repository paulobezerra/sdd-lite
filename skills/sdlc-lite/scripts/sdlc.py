#!/usr/bin/env python3
"""SDLC Lite deterministic workflow CLI (Python standard library only).

Performs mechanical SDLC Lite operations with read-only dry-run by default
(--apply required for any file write, branch creation, or local commit),
strict project-root path containment, and scanner-safe Git execution.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

SCHEMA_VERSION = 1
SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = SKILL_DIR / "templates"
# Words the requirement format asks for: the skill's English file, replaced by the project's own when present.
KEYWORDS_FILE = SKILL_DIR / "keywords.properties"
PROJECT_KEYWORDS = ".sdlc/keywords.properties"
KEYWORD_KEYS = ("shall", "must", "when", "then")
DECISION_NAME_RE = re.compile(r"^\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
DECISION_SECTIONS = ("Context and Problem Statement", "Considered Options", "Decision Outcome")
MD_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:\s+(.*?))?\s*$")

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NNN_RE = re.compile(r"^\d{3}$")
FOLDER_NNN_RE = re.compile(r"^(\d{3})(?:-|$)")
ITEM_ID_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,14}[A-Za-z0-9])?$")
FRONT_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
CODE_SPAN_RE = re.compile(r"(`+).*?\1")
# A code span, kept, or an HTML comment, dropped: whichever opens first.
SPAN_OR_COMMENT_RE = re.compile(r"(?P<code>(`+).*?\2)|<!--.*?(?:-->|$)")
FRONT_HEADING_RE = re.compile(r"^\s*#{2,3}(?!#)")
ITEM_KEY_RE = re.compile(r"^\s*[-*]\s+\*\*Key:\*\*(.*)$")
ITEM_ID_LINE_RE = re.compile(r"^\s*[-*]\s+\*\*ID:\*\*(.*)$")
ORIGIN_ITEM_RE = re.compile(r"\.\./\.\./backlog/([a-z0-9][a-z0-9_-]*)\.md#([a-z0-9-]+)")
REF_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
INTEGRATION_BRANCH_RE = re.compile(r"`origin/([A-Za-z0-9._/-]+)`")
TITLE_RE = re.compile(r"^#\s+(?:(?:SPEC|BUG|PLAN)\s+[—-]\s+)?(.+?)\s*$")
FIELD_RE = re.compile(r"\*\*([A-Za-z][A-Za-z0-9 -]*):\*\*\s*([^·\n]+)")
FRONT_LINK_RE = re.compile(r"backlog/([a-z0-9][a-z0-9_-]*)\.md", re.IGNORECASE)
STATUS_SUB_RE = re.compile(r"(\*\*Status:\*\*\s*)([^·\n]+?)(\s*(?:·|$))")
SHA_RE = re.compile(r"^[0-9a-fA-F]{4,40}$")

I_ITEM_RE = re.compile(r"^\s*[-*]\s+\*\*I-(\d{2}):\*\*\s*(.*?)\s*$")
ROUND_HEADING_RE = re.compile(r"^Round (\d+)\b")
BASE_COMMIT_LINE_RE = re.compile(r"\*\*Base commit:\*\*\s*`?([0-9a-fA-F]{4,40})`?")
# Round mode: only approval-validation failures (and a missing `Branch` header) become warnings; every other error still blocks.
ROUND_WARNING_CODES = frozenset(
    {
        "MISSING_APPROVED_COMMIT",
        "INVALID_APPROVED_COMMIT",
        "UNKNOWN_APPROVED_COMMIT",
        "APPROVED_COMMIT_MISSING_ARTIFACT",
        "POST_APPROVAL_BODY_MODIFIED",
        "UPSTREAM_NOT_APPROVED",
        "UNEXPECTED_APPROVED_COMMIT",
    }
)

# The one code of a refusal that has only a message (see docs/specs/cli-contract.md in the repository).
REFUSED = "REFUSED"
REVIEW_STATUSES = ("open", "corrections pending", "complete")
REVIEW_RESULTS = ("pass", "changes_requested", "blocked")
SELF_REVIEW_VALUES = ("yes", "no", "unknown")
EXECUTION_STATUSES = ("PENDING", "SUCCESS")
POC_STATUSES = ("proposed", "authorized", "declined", "concluded")
RETURN_STAGES = frozenset({"spec", "plan", "bug", "code", "review"})
VALID_STAGES = ("spec", "plan", "bug", "code", "review")
# Optional header keys: every read and write of these headers goes through these names.
APPROVED_COMMIT_HEADER = "Approved commit"
BLOCKED_HEADER = "Blocked"
RETURN_TO_HEADER = "Return to"
RELATES_TO_HEADER = "Relates to"
ORIGIN_HEADER = "Origin"
OPTIONAL_HEADERS = (APPROVED_COMMIT_HEADER, BLOCKED_HEADER, RETURN_TO_HEADER, RELATES_TO_HEADER, ORIGIN_HEADER)
# First-line marker of a `review.md` with a round to audit: the prefix, then the round number.
PENDING_ROUND_PREFIX = "Pending round: "
# Tool paths, relative to the project root.
BACKLOG_DIR = ".sdlc/backlog"
INDEX_FILE = ".sdlc/index.md"
ARCHIVE_TAGS = "archive/"
ARCHIVE_PREVIOUS_TAGS = "archive-previous/"
FRONT_STATES = ("active", "finished")
FRONT_ACTIVE, FRONT_FINISHED = FRONT_STATES
BACKLOG_ITEM_STATES = ("no spec or bug", "in progress", "delivered", "missing")
ITEM_UNSTARTED, ITEM_IN_PROGRESS, ITEM_DELIVERED, ITEM_MISSING = BACKLOG_ITEM_STATES
# Ordered statuses of each contract artifact: the single source for allowed statuses,
# the pre-approval status, and the placeholder text of the templates.
CONTRACT_STATUS_ORDER: dict[str, tuple[str, ...]] = {
    "spec": ("proposed", "decision pending", "approved", "blocked", "cancelled"),
    "plan": ("open", "approved", "blocked", "cancelled"),
    "bug": ("open", "approved", "blocked", "cancelled"),
}
CONTRACT_STATUSES: dict[str, frozenset[str]] = {k: frozenset(v) for k, v in CONTRACT_STATUS_ORDER.items()}
PRE_APPROVAL_DEFAULT: dict[str, str] = {k: v[0] for k, v in CONTRACT_STATUS_ORDER.items()}
REQUIRED_HEADERS: dict[str, tuple[str, ...]] = {
    "spec": ("ID", "Status", "Date", "Branch"),
    "plan": ("Spec", "Date", "Status"),
    "bug": ("ID", "Status", "Date", "Branch"),
    "review": ("Source", "Date", "Status", "Result", "Self-review", "Verdict"),
    "execution": ("ID", "Mode", "Status"),
}
# Structural rules (option B of spec 016): declared here, kept in step with the templates by a test.
# Severity of their findings: see `is_advisory`.
STRUCTURE_HEADERS: dict[str, tuple[str, ...]] = {
    "poc": ("Spec", "Status", "Date"),
    "project-context": ("Updated", "Origin", "Artifact language"),
    "implementation": ("Updated", "Origin"),
}
REQUIRED_SECTIONS: dict[str, tuple[str, ...]] = {
    "spec": ("Origin", "Need", "Scope", "Acceptance criteria", "Impacts and verifications"),
    "plan": ("Delivery strategy", "Tasks", "Execution waves"),
    "bug": ("Problem", "Reproduction", "Root cause", "Fix", "Open decisions", "Tasks"),
    "review": ("Baseline and limits", "Verified requirements", "Findings", "Decision audit", "Conclusion"),
    "poc": (
        "Question and decision driver",
        "Cost-benefit analysis and go/no-go",
        "Context",
        "Hypotheses",
        "Method",
        "Measures and success criteria",
        "Budget and actual cost",
        "Environment and safety",
        "Execution log",
        "Results",
        "Learning",
        "User decision and date",
        "Consequences",
        "Spec impact",
        "Code location and runs history",
    ),
    "pr": ("Delivered changes", "Open issues and decisions before merge", "Verification"),
    "project-context": (
        "Purpose",
        "Stack and constraints",
        "Structure and boundaries",
        "Commands",
        "Conventions",
        "Authorization limits",
    ),
}
# A POC's parts that exist only once it runs or is decided, and the lines that wait for the go/no-go.
POC_RUN_SECTIONS = (
    "Execution log",
    "Results",
    "Learning",
    "User decision and date",
    "Consequences",
    "Spec impact",
    "Code location and runs history",
)
POC_ACTUAL_COST = "- **Actual cost:**"
POC_BUDGET = "- **Authorized budget:**"
POC_GO_NO_GO = "- **User go/no-go"
POC_OPEN_LINES: dict[str, tuple[str, ...]] = {
    "proposed": (POC_ACTUAL_COST, POC_BUDGET, POC_GO_NO_GO),
    "authorized": (POC_ACTUAL_COST,),
    "declined": (POC_ACTUAL_COST, POC_BUDGET),
}
TASK_FIELDS: dict[str, tuple[str, ...]] = {
    "spec": ("Criteria", "Write paths", "Acceptance", "Test", "Gate"),
    "plan": ("Criteria", "Write paths", "Acceptance", "Gate"),
    "bug": ("Acceptance", "Test", "Gate"),
}
# An open finding needs all of them; a closed one only the first two (its evidence is often relabelled).
FINDING_FIELDS = ("Severity", "Status", "Evidence", "Impact", "Correction", "Acceptance and test")
SEVERITIES = ("critical", "major", "minor")
CLASSIFICATIONS = ("blocking", "non-blocking")
PR_DRAFT_VALUES = ("enabled", "disabled", "unresolved")
# Artifact kind -> its template.
TEMPLATE_FILES = {
    kind: f"{kind}.md"
    for kind in ("spec", "plan", "bug", "review", "execution", "poc", "pr", "project-context", "implementation")
} | {"front": "backlog.md"}
TASK_ID_RE = re.compile(r"^\*\*([TB][A-Za-z0-9_.-]*-\d{2})\s+—\s+\S.*?\*\*")
CRITERION_RE = re.compile(r"^\*\*(AC-\d{2}[a-z]?)(?:\s[^*]*?)?:\*\*\s*\S")
FINDING_ID_RE = re.compile(r"^\*\*(R-\d{2})\s+—\s+\S.*?\*\*")
POINT_ID_RE = re.compile(r"^\*\*(P-\d{2})\s+—\s+\S.*?\*\*")
DECISION_ID_RE = re.compile(r"^(?:\*\*)?(D-\d{2})(?:\*\*)?\s+—\s+\S")
INSTRUCTION_ID_RE = re.compile(r"^\*\*(I-\d{2}):\*\*\s*\S")

# File name -> artifact kind, and the contract files an item folder may hold.
ARTIFACT_FILES = {
    "spec.md": "spec",
    "plan.md": "plan",
    "bug.md": "bug",
    "review.md": "review",
    "execution.md": "execution",
    "pr.md": "pr",
}
ARTIFACT_KINDS = (*ARTIFACT_FILES.values(), "poc", "project-context", "implementation")
ITEM_CONTRACT_FILES = ("spec.md", "bug.md")
FOLDER_CONTRACT_FILES = ("spec.md", "plan.md", "bug.md")
BLOCKED_STATUSES = ("blocked", "cancelled")
EXECUTION_SECTIONS = (
    "References",
    "Checks",
    "Acceptance criteria",
    "Spec deviations",
    "Pending items",
)

INDEX_HEADER = (
    "# SDLC Index\n\n"
    "<!-- Generated by sdlc.py — do not edit by hand. "
    "Read only in backlog, spec, and bug triage; never in code or review. -->\n\n"
    "| ID | Title | Status | Front | Link |\n"
    "| --- | --- | --- | --- | --- |\n"
)


@dataclass(frozen=True)
class ItemKind:
    """One kind of item: where it lives, its main file, and its branch prefix (single source)."""

    name: str
    subdir: str
    artifact: str
    branch_prefix: str


KINDS: dict[str, ItemKind] = {
    "spec": ItemKind("spec", "specs", "spec.md", "feature"),
    "bug": ItemKind("bug", "bugs", "bug.md", "fix"),
    "change": ItemKind("change", "changes", "execution.md", "change"),
}
ITEM_DIRS = tuple(kind.subdir for kind in KINDS.values())
KINDS_BY_SUBDIR = {kind.subdir: kind for kind in KINDS.values()}

# `new` kinds that add one file (no branch, no ID), each from the template of the same name.
ITEM_SKELETONS = ("plan", "review", "poc", "pr")
PROJECT_SKELETONS = ("project-context", "implementation")
SKELETON_KINDS = (*ITEM_SKELETONS, "front", *PROJECT_SKELETONS)

# Fixed texts of the templates that the tool fills in.
TEMPLATE_SHORT_TITLES = ("<short title>", "<short name>")
TEMPLATE_ID = "NNN-name"
TEMPLATE_DATE = "YYYY-MM-DD"
TEMPLATE_LANGUAGE = "<e.g. pt-BR, en>"
TEMPLATE_POC_ID = "POC-NN"
TEMPLATE_SLUG = "<slug>"
TEMPLATE_PR_TITLE = "<type: concise title of the delivered change (feature ID)>"
TEMPLATE_MODE_STATUS = "**Mode:** direct | subagent (<name>) · **Status:** PENDING | SUCCESS"
TEMPLATE_APPROVED_COMMIT = "<C1-short-sha from spec.md, plan.md, or bug.md>"
TEMPLATE_BASE_COMMIT = "<short-sha before the first Code run>"
TEMPLATE_SPEC_ORIGIN = "<Relative link to the backlog item"
TEMPLATE_BUG_ORIGIN = "**Origin:** <backlog item link>"
TEMPLATE_DROPPED_PREFIXES = ("**Approved commit:** <C1-short-sha>", "**Blocked:** <reason>", TEMPLATE_BUG_ORIGIN)


class SdlcError(Exception):
    """Deterministic validation, safety, or precondition failure."""


class FindingsError(SdlcError):
    """A refusal that carries the findings `check` reports, one error each."""

    def __init__(self, errors: list[dict[str, Any]], message: str = "Invalid backlog front.") -> None:
        super().__init__(message)
        self.errors = errors


@dataclass(frozen=True)
class ArtifactSummary:
    kind: str
    item_id: str
    title: str
    status: str
    front: str
    rel_link: str
    path: Path
    relates_to: tuple[str, ...] = ()


def resolve_root(raw_root: str | None) -> Path:
    base = Path(raw_root) if raw_root else Path.cwd()
    resolved = base.resolve()
    if not resolved.is_dir():
        raise SdlcError(f"Project root directory does not exist: {resolved}")
    return resolved


def ensure_within_root(root: Path, candidate: Path) -> Path:
    """Ensure candidate and all of its symlink targets stay strictly inside root."""
    root_resolved = root.resolve()
    full = candidate if candidate.is_absolute() else (root_resolved / candidate)

    # Walk existing parents to catch symlinks escaping the project root.
    check_path = full
    while True:
        if check_path.is_symlink():
            target_resolved = check_path.resolve()
            if not target_resolved.is_relative_to(root_resolved):
                raise SdlcError(
                    f"Path escapes project root via symlink: {candidate}"
                )
        if check_path == root_resolved or check_path.parent == check_path:
            break
        check_path = check_path.parent

    resolved = full.resolve()
    if not resolved.is_relative_to(root_resolved):
        raise SdlcError(f"Path escapes project root: {candidate}")
    return resolved


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run git with shell=False and a fixed argument list."""
    try:
        return subprocess.run(
            ["git", *args],
            cwd=str(root),
            shell=False,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        raise SdlcError(f"Failed to execute git: {exc}") from exc


def present(path: Path) -> bool:
    """Whether a path exists, counting a dangling symlink (so containment is still checked)."""
    return path.exists() or path.is_symlink()


def ensure_git_repo(root: Path) -> None:
    check = run_git(root, ["rev-parse", "--is-inside-work-tree"])
    if check.returncode != 0 or check.stdout.strip() != "true":
        raise SdlcError(f"Not a Git repository: {root}")


def git_output(proc: subprocess.CompletedProcess[str], what: str) -> str:
    """Stdout of a Git call that must succeed; otherwise Git's own error."""
    if proc.returncode != 0:
        raise SdlcError(f"Failed to {what}: {proc.stderr.strip() or proc.stdout.strip()}")
    return proc.stdout.strip()


def short_head(root: Path) -> str:
    return run_git(root, ["rev-parse", "--short", "HEAD"]).stdout.strip()


def make_payload(command: str, **fields: Any) -> dict[str, Any]:
    """Common envelope of every successful command result."""
    return {"schema_version": SCHEMA_VERSION, "ok": True, "command": command, **fields}


def parse_header_fields(text: str) -> tuple[str, dict[str, str]]:
    """Extract document title and bold key-value header fields before the first ## section."""
    title = ""
    fields: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("## "):
            break
        if not title and line.startswith("# "):
            m = TITLE_RE.match(line)
            if m:
                title = m.group(1).strip()
            continue
        for match in FIELD_RE.finditer(line):
            key = match.group(1).strip()
            val = match.group(2).strip()
            # Strip HTML comment tails if present.
            val = re.sub(r"<!--.*?-->", "", val).strip()
            if key not in fields:
                fields[key] = val
    return title, fields


def parse_relates_to(fields: dict[str, str]) -> list[str]:
    """Comma-separated item IDs of the `Relates to:` header line."""
    return [part.strip() for part in fields.get(RELATES_TO_HEADER, "").split(",") if part.strip()]


def extract_front(text: str) -> str:
    """Extract backlog front name from ## Origin if linked to backlog/<front>.md."""
    in_origin = False
    for line in text.splitlines():
        if line.startswith("## "):
            if in_origin:
                break
            if line.strip() == "## Origin":
                in_origin = True
            continue
        if in_origin:
            match = FRONT_LINK_RE.search(line)
            if match:
                return match.group(1)
    return "-"


def scan_artifacts(root: Path, kind: str) -> list[ArtifactSummary]:
    """Scan .sdlc/specs/*/spec.md or .sdlc/bugs/*/bug.md safely inside root."""
    item_kind = KINDS[kind]
    subdir_name, filename = item_kind.subdir, item_kind.artifact
    base_dir = root / ".sdlc" / subdir_name
    if not present(base_dir):
        return []
    resolved_base = ensure_within_root(root, base_dir)
    if not resolved_base.is_dir():
        return []

    items: list[ArtifactSummary] = []
    for entry in sorted(resolved_base.iterdir(), key=lambda p: p.name):
        entry_resolved = ensure_within_root(root, entry)
        if not entry_resolved.is_dir():
            continue
        artifact_path = entry_resolved / filename
        if not present(artifact_path):
            continue
        artifact_resolved = ensure_within_root(root, artifact_path)
        if not artifact_resolved.is_file():
            continue
        text = artifact_resolved.read_text(encoding="utf-8")
        title, fields = parse_header_fields(text)
        item_id = fields.get("ID", entry.name).strip() or entry.name
        status = fields.get("Status", "unknown").strip()
        front = extract_front(text) if kind == "spec" else "-"
        rel_link = f"{subdir_name}/{entry.name}/{filename}"
        items.append(
            ArtifactSummary(
                kind=kind,
                item_id=item_id,
                title=title or entry.name,
                status=status,
                front=front,
                rel_link=rel_link,
                path=artifact_resolved,
                relates_to=tuple(parse_relates_to(fields)),
            )
        )
    return items


def render_index(specs: list[ArtifactSummary]) -> str:
    rows: list[str] = []
    for spec in sorted(specs, key=lambda s: s.item_id):
        safe_title = spec.title.replace("|", "\\|")
        rows.append(
            f"| {spec.item_id} | {safe_title} | {spec.status} | {spec.front} | "
            f"[spec.md]({spec.rel_link}) |"
        )
    if rows:
        return INDEX_HEADER + "\n".join(rows) + "\n"
    return INDEX_HEADER


def sync_index(root: Path, *, apply: bool) -> tuple[Path, bool]:
    """Preview or write .sdlc/index.md from all current specs. Returns (path, changed)."""
    sdlc_dir = ensure_within_root(root, root / ".sdlc")
    index_path = ensure_within_root(root, root / INDEX_FILE)
    specs = scan_artifacts(root, "spec")
    rendered = render_index(specs)
    existing = index_path.read_text(encoding="utf-8") if index_path.is_file() else None
    changed = existing != rendered
    if apply and changed:
        sdlc_dir.mkdir(parents=True, exist_ok=True)
        index_path.write_text(rendered, encoding="utf-8")
    return index_path, changed


PROJECT_FILES = ("project-context.md", "implementation.md")


def require_project_files(root: Path) -> None:
    """Refuse to continue unless `init` has created both project knowledge files."""
    for name in PROJECT_FILES:
        path = ensure_within_root(root, root / ".sdlc" / name)
        if not path.is_file():
            raise SdlcError(f"Missing .sdlc/{name}. Run sdlc-lite init first.")


def read_project_context(root: Path) -> str:
    require_project_files(root)
    ctx_path = ensure_within_root(root, root / ".sdlc" / "project-context.md")
    return ctx_path.read_text(encoding="utf-8")


def parse_integration_branch(context_text: str) -> str:
    match = INTEGRATION_BRANCH_RE.search(context_text)
    if not match:
        raise SdlcError(
            "No integration branch (`origin/<branch>`) declared in .sdlc/project-context.md. "
            "Ask the user which branch is the base and pass it with --base <branch>."
        )
    branch = match.group(1).strip()
    if not branch or ".." in branch or branch.startswith("-"):
        raise SdlcError(f"Invalid integration branch declared in project-context.md: {branch}")
    return branch


def resolve_base_branch(context_text: str, explicit: str | None) -> str:
    """The base branch the agent passed, or the one the project context declares."""
    if explicit:
        return validate_ref_name(explicit.strip())
    return parse_integration_branch(context_text)


def validate_item_id(raw: str) -> str:
    """Validate the format of an item ID (never reformats it)."""
    if not ITEM_ID_RE.match(raw) or ".." in raw:
        raise SdlcError(
            f"Invalid ID '{raw}'. Use 1 to 16 characters of letters, digits, '_', '-' and '.', "
            "starting and ending with a letter or digit, with no '..'."
        )
    return raw


def item_dirs_in(root: Path, subdir: str) -> list[Path]:
    """Folders directly under `.sdlc/<subdir>/`, validated inside root, sorted by name."""
    base = root / ".sdlc" / subdir
    if not present(base):
        return []
    resolved_base = ensure_within_root(root, base)
    if not resolved_base.is_dir():
        return []
    entries = (ensure_within_root(root, entry) for entry in sorted(resolved_base.iterdir(), key=lambda p: p.name))
    return [entry for entry in entries if entry.is_dir()]


def list_item_folders(root: Path) -> list[Path]:
    """Folders of every item (specs, bugs, changes), validated inside root."""
    folders: list[Path] = []
    for subdir in ITEM_DIRS:
        folders.extend(item_dirs_in(root, subdir))
    return folders


def folder_matches_id(folder_name: str, item_id: str) -> bool:
    low_name, low_id = folder_name.lower(), item_id.lower()
    return low_name == low_id or low_name.startswith(low_id + "-")


def id_in_use(root: Path, item_id: str) -> bool:
    return any(folder_matches_id(f.name, item_id) for f in list_item_folders(root))


def known_refs(root: Path) -> list[tuple[str, str]]:
    """(branch name, ref) of every local and origin branch (known references only, no fetch)."""
    listing = run_git(root, ["for-each-ref", "--format=%(refname)", "refs/heads/", "refs/remotes/origin/"])
    refs: list[tuple[str, str]] = []
    for line in listing.stdout.splitlines():
        name = re.sub(r"^refs/(?:heads|remotes/origin)/", "", line.strip())
        if not name or name == "HEAD":
            continue
        try:
            ref = validate_ref_name(f"origin/{name}" if line.strip().startswith("refs/remotes/") else name)
        except SdlcError:
            continue
        refs.append((name, ref))
    return refs


def branch_item_folders(root: Path) -> list[dict[str, str]]:
    """Item folders (`.sdlc/specs|bugs|changes/<name>`) on every local and origin branch (known references only)."""
    found: dict[tuple[str, str], dict[str, str]] = {}
    for name, ref in known_refs(root):
        tree = run_git(root, ["ls-tree", "--name-only", ref, ".sdlc/specs/", ".sdlc/bugs/", ".sdlc/changes/"])
        for path in tree.stdout.splitlines() if tree.returncode == 0 else []:
            found[(name, path.strip())] = {"branch": name, "folder": path.strip()}
    return [found[key] for key in sorted(found)]


def find_item_on_branches(root: Path, item_id: str) -> list[dict[str, str]]:
    """First folder of an item ID on each local and origin branch."""
    first: dict[str, dict[str, str]] = {}
    for entry in branch_item_folders(root):
        if folder_matches_id(entry["folder"].rsplit("/", 1)[-1], item_id):
            first.setdefault(entry["branch"], entry)
    return [first[key] for key in sorted(first)]


def describe_branches(found: list[dict[str, str]]) -> str:
    return "; ".join(f"{entry['folder']} on branch '{entry['branch']}'" for entry in found)


def archived_folders(root: Path) -> dict[str, str]:
    """Archived item folder or front file -> its tag, read from `refs/tags/archive/` (the only record)."""
    found: dict[str, str] = {}
    listing = run_git(root, ["for-each-ref", "--format=%(refname)", f"refs/tags/{ARCHIVE_TAGS}"])
    for line in listing.stdout.splitlines():
        tag = line.strip().removeprefix("refs/tags/")
        kind, _, name = tag.removeprefix(ARCHIVE_TAGS).partition("/")
        if kind == "backlog":
            found[front_rel(name)] = tag
        elif kind in KINDS:
            base = f".sdlc/{KINDS[kind].subdir}/"
            tree = run_git(root, ["ls-tree", "--name-only", f"refs/tags/{tag}", base])
            folders = [path.strip() for path in tree.stdout.splitlines()]
            exact = [path for path in folders if path == base + name]
            for path in exact or [p for p in folders if folder_matches_id(p.rsplit("/", 1)[-1], name)]:
                found[path] = tag
    return found


def archived_item_tags(root: Path, item_id: str) -> list[tuple[str, str]]:
    """(folder, tag) of every archived item this ID names."""
    return [
        (folder, tag)
        for folder, tag in sorted(archived_folders(root).items())
        if not folder.startswith(BACKLOG_DIR) and folder_matches_id(folder.rsplit("/", 1)[-1], item_id)
    ]


def recovery_command(tag: str, rel: str) -> str:
    return f"git checkout refs/tags/{tag} -- {rel}"


def refuse_archived_target(root: Path, raw_target: str) -> None:
    """A target that is not on disk but was archived is refused naming the tag."""
    if ITEM_ID_RE.match(raw_target):
        found = archived_item_tags(root, raw_target)
    else:
        rel = ensure_within_root(root, Path(raw_target)).relative_to(root).as_posix()
        found = [(path, tag) for path, tag in archived_folders(root).items() if rel == path or rel.startswith(f"{path}/")]
    if found:
        details = "; ".join(f"tag {tag} (recover with: {recovery_command(tag, path)})" for path, tag in found)
        raise SdlcError(f"'{raw_target}' was archived: {details}.")


def deleted_in_history(root: Path, item_id: str) -> bool:
    """Whether an item folder of this ID ever existed in the history of the current branch."""
    subdirs = [f".sdlc/{subdir}" for subdir in ITEM_DIRS]
    log = run_git(root, ["log", "--full-history", "--relative", "--format=", "--name-only", "HEAD", "--", *subdirs])
    parts = (line.strip().split("/") for line in log.stdout.splitlines())
    return any(len(path) > 3 and folder_matches_id(path[2], item_id) for path in parts)


def collect_used_ids(root: Path) -> set[int]:
    names = [entry["folder"] for entry in branch_item_folders(root)]
    names += [folder.name for folder in list_item_folders(root)]
    names += [path for path in archived_folders(root) if not path.startswith(BACKLOG_DIR)]
    matches = (FOLDER_NNN_RE.match(name.rsplit("/", 1)[-1]) for name in names)
    return {int(match.group(1)) for match in matches if match}


def read_template(name: str) -> str:
    template_path = TEMPLATES_DIR / name
    if not template_path.is_file():
        raise SdlcError(f"Template not found: {template_path}")
    return template_path.read_text(encoding="utf-8")


def status_placeholder(artifact_kind: str) -> str:
    """The `**Status:** a | b | c` placeholder line a template carries for a contract artifact."""
    return "**Status:** " + " | ".join(CONTRACT_STATUS_ORDER[artifact_kind])


def render_new_artifact(kind: str, item_id: str, branch: str, title: str, origin: str | None = None) -> str:
    text = read_template(KINDS[kind].artifact)
    if origin:
        marker = TEMPLATE_SPEC_ORIGIN if kind == "spec" else TEMPLATE_BUG_ORIGIN
        lines = text.splitlines()
        at = next((idx for idx, line in enumerate(lines) if line.startswith(marker)), None)
        if at is None:
            raise SdlcError(f"Template {KINDS[kind].artifact} is missing its origin marker '{marker}'.")
        lines[at] = origin if kind == "spec" else f"**{ORIGIN_HEADER}:** {origin}"
        text = "\n".join(lines) + "\n"
    today = datetime.date.today().isoformat()

    for short_title in TEMPLATE_SHORT_TITLES:
        text = text.replace(short_title, title)
    text = re.sub(r"^\*\*Branch:\*\*.*$", lambda _: f"**Branch:** `{branch}`", text, count=1, flags=re.MULTILINE)
    text = text.replace(TEMPLATE_ID, item_id).replace(TEMPLATE_DATE, today)
    text = text.replace(status_placeholder(kind), f"**Status:** {PRE_APPROVAL_DEFAULT[kind]}")

    # Remove template-only Approved commit and Blocked placeholder lines.
    kept = [line for line in text.splitlines() if not line.startswith(TEMPLATE_DROPPED_PREFIXES)]
    return "\n".join(kept) + "\n"


def insert_header_line(text: str, line: str) -> str:
    """Insert one header line after **Branch:** (or after the **ID:** line when no Branch exists)."""
    lines = text.splitlines()
    for prefix in ("**Branch:**", "**ID:**"):
        for idx, existing in enumerate(lines):
            if existing.startswith("## "):
                break
            if existing.startswith(prefix):
                lines.insert(idx + 1, line)
                return "\n".join(lines) + "\n"
    raise SdlcError("Could not locate a header line to place 'Relates to'.")


def front_rel(front: str) -> str:
    return f"{BACKLOG_DIR}/{front}.md"


def front_path(root: Path, front: str) -> Path:
    return ensure_within_root(root, root / front_rel(front))


def read_front(path: Path) -> str | None:
    """A front file's text with its line endings untouched, or None when absent."""
    return path.read_bytes().decode("utf-8") if path.is_file() else None


def scan_blocks(lines: list[str]) -> tuple[set[int], list[tuple[int, str]]]:
    """Lines that start inside a code fence or HTML comment, and the (line index, kind) of one never closed."""
    inside: set[int] = set()
    fence: str | None = None
    comment = False
    opened = 0
    for idx, line in enumerate(lines):
        if fence:
            inside.add(idx)
            other = FENCE_RE.match(line)
            if other and other.group(1).startswith(fence) and not other.group(2).strip():
                fence = None
            continue
        if comment:
            inside.add(idx)
            if "-->" not in line:
                continue
            comment, line = False, line.split("-->", 1)[1]
        else:
            mark = FENCE_RE.match(line)
            # Backticks after a backtick fence make it inline code, not a fence.
            if mark and not (mark.group(1).startswith("`") and "`" in mark.group(2)):
                fence, opened = mark.group(1), idx
                continue
        bare = CODE_SPAN_RE.sub("", line)
        if bare.rfind("<!--") >= 0 and bare.find("-->", bare.rfind("<!--") + 4) < 0:
            comment, opened = True, idx
    unclosed = [(opened, "code block" if fence else "HTML comment")] if fence or comment else []
    return inside, unclosed


def front_errors(text: str) -> list[tuple[int, str]]:
    """(line, reason) of every structural problem of a front file. The prose is never judged."""
    lines = text.removeprefix("\ufeff").splitlines()
    inside, unclosed = scan_blocks(lines)
    errors = [(idx + 1, f"{kind} is never closed.") for idx, kind in unclosed]
    first = next((line for line in lines if line.strip()), "")
    if not re.match(r"#\s+\S", first):
        errors.append((1, "missing the '# <title>' heading on the first line."))
    sections: dict[str, int] = {}
    objective: list[str] = []
    names: set[str] = set()
    owners: dict[str, str] = {}
    section = name = None
    fields: set[str] = set()
    under_title = False
    for idx, line in enumerate(lines):
        number, heading = idx + 1, line.rstrip()
        if FRONT_HEADING_RE.match(line):
            under_title = False
            if idx in inside:
                errors.append((number, "'##' or '###' line inside a code block or HTML comment."))
            elif heading in ("## Objective", "## Items") and heading[3:] not in sections and "Items" not in sections:
                section = heading[3:]
                sections[section] = number
            elif heading.startswith("### ") and section == "Items":
                name, fields, under_title = heading[4:].strip(), set(), True
                if not SLUG_RE.match(name):
                    errors.append((number, f"item name '{name}' is not lowercase kebab-case."))
                if name in names:
                    errors.append((number, f"item name '{name}' is repeated."))
                names.add(name)
            else:
                errors.append(
                    (number, f"'{heading.strip()}' is neither a template section ('## Objective', '## Items') nor an item title.")
                )
            continue
        if section == "Objective":
            objective.append(line)
        key, item_id = ITEM_KEY_RE.match(line), ITEM_ID_LINE_RE.match(line)
        match = key or item_id
        if not match:
            if line.strip() or fields:
                under_title = False
            continue
        field, value = "Key" if key else "ID", match.group(1).strip()
        if not under_title:
            errors.append((number, f"'{field}' line is not directly under an item title."))
        elif not value:
            errors.append((number, f"'{field}' is empty."))
        elif not ITEM_ID_RE.match(value) or ".." in value:
            errors.append((number, f"'{field}' value '{value}' is invalid: use 1 to 16 letters, digits, '_', '-' or '.'."))
        elif field in fields:
            errors.append((number, f"item '{name}' has more than one '{field}' line."))
        elif owners.setdefault(value, name) != name:
            errors.append((number, f"'{field}' value '{value}' is already used by item '{owners[value]}'."))
        fields.add(field)
    if "Objective" not in sections:
        errors.append((1, "missing the '## Objective' section."))
    elif not strip_html_comments("\n".join(objective)).strip():
        errors.append((sections["Objective"], "'## Objective' is empty."))
    if "Items" not in sections:
        errors.append((1, "missing the '## Items' section."))
    return sorted(errors)


def front_file_errors(path: Path, rel: str) -> list[dict[str, Any]]:
    """The structural errors of one front file in the working tree, ready for a payload."""
    try:
        found = front_errors(read_front(path) or "")
    except UnicodeDecodeError as exc:
        found = [(exc.object[: exc.start].count(b"\n") + 1, "the file is not valid UTF-8.")]
    return [{"code": "FRONT_INVALID", "artifact": rel, "line": line, "message": f"line {line}: {why}"} for line, why in found]


def read_utf8(path: Path) -> tuple[str, list[tuple[int, str]]]:
    """A documentation file's text in NFC, or the line where it stops being UTF-8."""
    try:
        return unicodedata.normalize("NFC", path.read_bytes().decode("utf-8-sig")), []
    except UnicodeDecodeError as exc:
        return "", [(exc.object[: exc.start].count(b"\n") + 1, "the file is not valid UTF-8.")]


def read_keywords(path: Path) -> tuple[dict[str, str], list[tuple[int, str]]]:
    """The `key=word` pairs of a keyword file; a missing or empty key is an error naming it."""
    text, errors = read_utf8(path)
    if errors:
        return {}, errors
    words: dict[str, str] = {}
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator:
            errors.append((number, f"'{line}' is not a 'key=word' line."))
        else:
            words[key.strip()] = value.strip()
    errors += [(1, f"key '{key}' is missing or empty.") for key in KEYWORD_KEYS if not words.get(key)]
    return words, errors


def visible_lines(text: str) -> tuple[list[str], list[tuple[int, str]]]:
    """The lines with code blocks and HTML comments blanked, and an error for one never closed."""
    lines = text.splitlines()
    inside, unclosed = scan_blocks(lines)
    visible: list[str] = []
    for idx, line in enumerate(lines):
        fence = FENCE_RE.match(line)
        if idx in inside or (fence and not (fence.group(1).startswith("`") and "`" in fence.group(2))):
            visible.append("")
        else:
            visible.append(SPAN_OR_COMMENT_RE.sub(lambda m: m["code"] or "", line))
    return visible, [(idx + 1, f"{kind} is never closed.") for idx, kind in unclosed]


def md_headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """(line index, level, title) of every heading among already visible lines."""
    found = ((idx, MD_HEADING_RE.match(line)) for idx, line in enumerate(lines))
    return [(idx, len(m.group(1)), m.group(2) or "") for idx, m in found if m]


def block_end(headings: list[tuple[int, int, str]], start: int, level: int, total: int) -> int:
    """Where the block opened by a heading ends: the next heading of the same or a higher level."""
    return next((idx for idx, other, _ in headings if idx > start and other <= level), total)


def required_sections(
    lines: list[str], headings: list[tuple[int, int, str]], names: tuple[str, ...]
) -> tuple[dict[str, tuple[int, int]], list[tuple[int, str]]]:
    """The span of each required `## ` section, and the errors for a missing title or a missing or repeated section."""
    errors: list[tuple[int, str]] = []
    if not any(level == 1 and title for _, level, title in headings):
        errors.append((1, "missing the '# <title>' heading."))
    spans: dict[str, tuple[int, int]] = {}
    for idx, level, title in headings:
        if level == 2 and title in names:
            if title in spans:
                errors.append((idx + 1, f"the '## {title}' section is repeated."))
            else:
                spans[title] = (idx, block_end(headings, idx, level, len(lines)))
    errors += [(1, f"missing the '## {name}' section.") for name in names if name not in spans]
    return spans, errors


def has_text(lines: list[str], span: tuple[int, int]) -> bool:
    """Whether a section holds anything besides blank lines and headings."""
    return any(line.strip() and not MD_HEADING_RE.match(line) for line in lines[span[0] + 1 : span[1]])


def capability_errors(text: str, words: dict[str, str]) -> list[tuple[int, str]]:
    """(line, reason) of every structural problem of a capability file. The prose is never judged."""
    lines, errors = visible_lines(text)
    headings = md_headings(lines)
    spans, missing = required_sections(lines, headings, ("Purpose", "Requirements"))
    errors += missing
    if "Purpose" in spans and not has_text(lines, spans["Purpose"]):
        errors.append((spans["Purpose"][0] + 1, "'## Purpose' is empty."))
    if "Requirements" not in spans:
        return sorted(errors)

    def says(word: str, body: list[str]) -> bool:
        pattern = rf"(?<!\w){re.escape(word)}(?!\w)"
        return any(re.search(pattern, line) for line in body)

    start, end = spans["Requirements"]
    requirements = [
        (idx, title.removeprefix("Requirement:").strip())
        for idx, level, title in headings
        if start < idx < end and level == 3 and title.startswith("Requirement:")
    ]
    if not requirements:
        errors.append((start + 1, "'## Requirements' has no '### Requirement:'."))
    names: set[str] = set()
    for idx, name in requirements:
        number = idx + 1
        if not name:
            errors.append((number, "'### Requirement:' has no name."))
        elif name in names:
            errors.append((number, f"requirement '{name}' is repeated."))
        names.add(name)
        stop = block_end(headings, idx, 3, len(lines))
        first_sub = next((i for i, _, _ in headings if idx < i < stop), stop)
        if not any(says(words[key], lines[idx + 1 : first_sub]) for key in ("shall", "must")):
            errors.append((number, f"requirement '{name}' has no {words['shall']} or {words['must']} in its text."))
        scenarios = [
            lines[i + 1 : block_end(headings, i, level, len(lines))]
            for i, level, title in headings
            if idx < i < stop and level == 4 and title.startswith("Scenario:")
        ]
        if not scenarios:
            errors.append((number, f"requirement '{name}' has no '#### Scenario:'."))
        elif not any(says(words["when"], body) and says(words["then"], body) for body in scenarios):
            errors.append((number, f"requirement '{name}' has no scenario with {words['when']} and {words['then']}."))
    return sorted(errors)


def decision_errors(name: str, text: str) -> list[tuple[int, str]]:
    """(line, reason) of every structural problem of a decision (MADR) file."""
    lines, errors = visible_lines(text)
    if not DECISION_NAME_RE.match(name):
        errors.append((1, f"file name '{name}' is not NNNN-<kebab-title>.md."))
    spans, missing = required_sections(lines, md_headings(lines), DECISION_SECTIONS)
    errors += missing
    errors += [(span[0] + 1, f"'## {title}' is empty.") for title, span in spans.items() if not has_text(lines, span)]
    return sorted(errors)


def line_errors(code: str, rel: str, found: list[tuple[int, str]]) -> list[dict[str, Any]]:
    return [{"code": code, "artifact": rel, "line": line, "message": f"line {line}: {why}"} for line, why in found]


def doc_file_errors(root: Path, path: Path) -> list[dict[str, Any]]:
    """Structural errors of a file under docs/specs/ or docs/decisions/."""
    rel = path.relative_to(root).as_posix()
    text, broken = read_utf8(path)
    if path.parent.name == "decisions":
        return line_errors("DECISION_INVALID", rel, broken or decision_errors(path.name, text))
    keywords = root / PROJECT_KEYWORDS
    if present(keywords):
        keywords, source = ensure_within_root(root, keywords), PROJECT_KEYWORDS
    else:
        keywords, source = KEYWORDS_FILE, KEYWORDS_FILE.name
    if not keywords.is_file():
        raise SdlcError(f"Keyword file is missing or not a file: {source}")
    words, bad_words = read_keywords(keywords)
    if bad_words:
        return line_errors("KEYWORDS_INVALID", source, bad_words)
    return line_errors("CAPABILITY_INVALID", rel, broken or capability_errors(text, words))


def require_valid_fronts(root: Path, fronts: list[str]) -> None:
    """Refuse, before any side effect, when one of these fronts exists here and is invalid."""
    errors: list[dict[str, Any]] = []
    for front in fronts:
        path = front_path(root, front)
        if path.is_file():
            errors += front_file_errors(path, front_rel(front))
    if errors:
        raise FindingsError(errors)


def front_items(text: str) -> list[dict[str, Any]]:
    """Items of a front: each `### <name>` block after `## Items` (all of them without that heading).

    `Key` and `ID` are read only from the field lines directly under the heading; the rest is free text.
    """
    lines = text.splitlines()
    headings = [(idx, line.rstrip()) for idx, line in enumerate(lines) if re.match(r"#{1,3}\s", line)]
    start = next((idx for idx, line in headings if line == "## Items"), -1)
    items: list[dict[str, Any]] = []
    for position, (idx, heading) in enumerate(headings):
        if idx <= start or not heading.startswith("### "):
            continue
        end = headings[position + 1][0] if position + 1 < len(headings) else len(lines)
        item: dict[str, Any] = {"name": heading[4:].strip(), "line": idx, "key": None, "key_line": None, "id": None, "id_line": None}
        for at in range(idx + 1, end):
            if not lines[at].strip():
                if item["key"] or item["id"]:
                    break
                continue
            key, item_id = ITEM_KEY_RE.match(lines[at]), ITEM_ID_LINE_RE.match(lines[at])
            match = key or item_id
            if not match:
                break
            field, value = "key" if key else "id", match.group(1).strip()
            if value and not item[field]:
                item[field], item[f"{field}_line"] = value, at
        items.append(item)
    return items


def find_front_item(text: str, name: str) -> dict[str, Any] | None:
    return next((item for item in front_items(text) if item["name"] == name), None)


def add_item_id(text: str, item: dict[str, Any], item_id: str) -> str:
    """Insert the one `ID` line (after `Key`, else after the heading); every other byte stays."""
    lines = text.splitlines(keepends=True)
    at = item["line"] if item["key_line"] is None else item["key_line"]
    eol = "\r\n" if "\r\n" in text else "\n"
    if not lines[at].endswith(("\n", "\r")):
        lines[at] += eol
    lines.insert(at + 1, f"- **ID:** {item_id}{eol}")
    return "".join(lines)


def front_versions(root: Path, front: str, base_branch: str) -> tuple[str | None, str | None, str | None]:
    """A front as (working tree, origin/<base>, the one the new branch will carry)."""
    rel = front_rel(front)
    worktree = read_front(front_path(root, front))
    base = git_file_at(root, f"origin/{base_branch}", rel)
    # Uncommitted edits travel to the new branch; a clean file is replaced by the base version.
    dirty = git_output(run_git(root, ["status", "--porcelain", "--", rel]), f"check git status for {rel}")
    return worktree, base, worktree if dirty else base


def known_fronts(root: Path, base_branch: str) -> list[str]:
    """Names of the fronts in the working tree or on origin/<base>."""
    tree = run_git(root, ["ls-tree", "--name-only", f"origin/{base_branch}", f"{BACKLOG_DIR}/"])
    paths = [Path(line.strip()) for line in tree.stdout.splitlines()] if tree.returncode == 0 else []
    backlog_dir = root / BACKLOG_DIR
    if present(backlog_dir):
        paths += backlog_dir.glob("*.md")
    return sorted({p.stem for p in paths if p.suffix == ".md" and FRONT_NAME_RE.match(p.stem)})


def find_item_by_key(root: Path, key: str, base_branch: str) -> tuple[str, str]:
    """(front, item name) of the one item with this `Key`."""
    carried: list[tuple[str, str]] = []
    local: list[tuple[str, str]] = []
    fronts = known_fronts(root, base_branch)
    for front in fronts:
        worktree, _, effective = front_versions(root, front, base_branch)
        for text, found in ((effective, carried), (worktree, local)):
            found += [(front, item["name"]) for item in front_items(text or "") if item["key"] == key]
    # A Key that only this copy has still names its item, so the refusal says it is not on the base branch.
    matches = list(dict.fromkeys(carried or local))
    if not matches:
        require_valid_fronts(root, fronts)  # a misplaced Key line must not read as an unknown Key
        raise SdlcError(f"No backlog item has Key '{key}'. An item can also be given as <front>/<item>.")
    require_valid_fronts(root, [front for front, _ in matches])
    if len(matches) > 1:
        where = ", ".join(f"{front}/{name}" for front, name in matches)
        raise SdlcError(f"Key '{key}' is in more than one item: {where}. Make the Keys unique first.")
    return matches[0]


def resolve_backlog_item(root: Path, raw: str, base_branch: str) -> dict[str, Any]:
    """The item named by its `Key` or by `<front>/<item>`; refuses before any side effect."""
    ref = raw.strip()
    by_key = "/" not in ref and bool(ITEM_ID_RE.match(ref))
    front, name = find_item_by_key(root, ref, base_branch) if by_key else ref.partition("/")[::2]
    if not FRONT_NAME_RE.match(front) or not SLUG_RE.match(name):
        raise SdlcError(f"--from-backlog takes an item's Key, or <front>/<item> in lowercase kebab-case, not '{raw}'.")
    rel = front_rel(front)
    worktree, base, effective = front_versions(root, front, base_branch)
    if effective is None and worktree is None:
        raise SdlcError(f"Unknown front '{front}': no {rel}.")
    item = find_front_item(effective, name) if effective is not None else None
    base_item = find_front_item(base, name) if base is not None else None
    local_item = find_front_item(worktree, name) if worktree is not None else None
    if not (item or base_item or local_item):
        raise SdlcError(f"Unknown item '{name}' in {rel}.")
    for found in (local_item, base_item):
        if found and found["id"]:
            raise SdlcError(f"Item '{front}/{name}' already has an ID: {found['id']}.")
    for _, ref in known_refs(root):
        text = git_file_at(root, ref, rel)
        recorded = [entry["id"] for entry in front_items(text or "") if entry["name"] == name and entry["id"]]
        if recorded:
            raise SdlcError(f"Item '{front}/{name}' already has an ID on branch '{ref}': {recorded[0]}.")
    if not (item and base_item):
        raise SdlcError(f"Item '{name}' is not in the front file on origin/{base_branch}; put the front there first.")
    taken = {value for entry in front_items(effective) for value in (entry["key"], entry["id"]) if value}
    return {"front": front, "name": name, "key": item["key"], "taken": taken}


def write_item_id(root: Path, front: str, name: str, item_id: str) -> None:
    path = front_path(root, front)
    text = read_front(path)
    item = find_front_item(text, name) if text is not None else None
    if text is None or item is None:
        raise SdlcError(f"Item '{name}' could not be located in {front_rel(front)}; its ID line was not written.")
    path.write_bytes(add_item_id(text, item, item_id).encode("utf-8"))


def review_passed(root: Path, ref: str, folder: str) -> bool:
    review = git_file_at(root, ref, f"{folder}/review.md")
    return review is not None and parse_header_fields(review)[1].get("Result") == "pass"


def item_state(
    root: Path, base_branch: str, name: str, ids: list[str], folders: set[str], archived: dict[str, str]
) -> tuple[str | None, str]:
    """(ID, state) of an item: `folders` are every item folder known in the working tree or on a branch.

    An archived item that is not on disk is also read from its tag.
    """
    if not ids:
        return None, ITEM_UNSTARTED
    in_progress = None
    for item_id in ids:
        for subdir in (KINDS["spec"].subdir, KINDS["bug"].subdir):
            folder = f".sdlc/{subdir}/{item_id}-{name}"
            if folder not in folders and folder not in archived:
                continue
            if review_passed(root, f"origin/{base_branch}", folder):
                return item_id, ITEM_DELIVERED
            if folder in archived and not (root / folder).is_dir() and review_passed(root, f"refs/tags/{archived[folder]}", folder):
                return item_id, ITEM_DELIVERED
            in_progress = in_progress or item_id
    return (in_progress, ITEM_IN_PROGRESS) if in_progress else (ids[0], ITEM_MISSING)


def front_views(root: Path, base_branch: str, names: list[str]) -> list[list[dict[str, Any]]]:
    """The items of each of these fronts with their ID and state."""
    folders = {entry["folder"] for entry in branch_item_folders(root)}
    folders.update(folder.relative_to(root.resolve()).as_posix() for folder in list_item_folders(root))
    refs = known_refs(root)
    archived = archived_folders(root)

    views: list[list[dict[str, Any]]] = []
    for front in names:
        rel = front_rel(front)
        recorded: dict[str, list[str]] = {}
        for _, ref in refs:
            for entry in front_items(git_file_at(root, ref, rel) or ""):
                if entry["id"]:
                    recorded.setdefault(entry["name"], []).append(entry["id"])
        items: list[dict[str, Any]] = []
        for entry in front_items(read_front(front_path(root, front)) or ""):
            own = [entry["id"]] if entry["id"] else []
            ids = list(dict.fromkeys(own + recorded.get(entry["name"], [])))
            item_id, state = item_state(root, base_branch, entry["name"], ids, folders, archived)
            items.append({"name": entry["name"], "key": entry["key"], "id": item_id, "state": state})
        views.append(items)
    return views


def cmd_backlog(args: argparse.Namespace) -> dict[str, Any]:
    """Read-only front view: no write and no fetch, known references only."""
    root = resolve_root(args.root)
    context_text = read_project_context(root)
    base_branch = resolve_base_branch(context_text, args.base)
    ensure_git_repo(root)

    if args.front is not None:
        if not FRONT_NAME_RE.match(args.front) or not front_path(root, args.front).is_file():
            raise SdlcError(f"Unknown front '{args.front}': no {front_rel(args.front)}.")
        names = [args.front]
    else:
        backlog_dir = root / BACKLOG_DIR
        names = sorted(p.stem for p in backlog_dir.glob("*.md") if FRONT_NAME_RE.match(p.stem)) if present(backlog_dir) else []
    require_valid_fronts(root, names)

    fronts: list[dict[str, Any]] = []
    warnings: list[str] = []
    for front, items in zip(names, front_views(root, base_branch, names)):
        warnings += [
            f"{front}/{item['name']}: ID {item['id']} has no spec or bug folder anywhere."
            for item in items
            if item["state"] == ITEM_MISSING
        ]
        finished = bool(items) and all(item["state"] == ITEM_DELIVERED for item in items)
        fronts.append({"front": front, "state": FRONT_FINISHED if finished else FRONT_ACTIVE, "items": items})

    if args.front is not None:
        return make_payload("backlog", warnings=warnings, **fronts[0])
    return make_payload("backlog", warnings=warnings, fronts=[{**entry, "items": len(entry["items"])} for entry in fronts])


def cmd_list(args: argparse.Namespace) -> dict[str, Any]:
    root = resolve_root(args.root)
    specs = scan_artifacts(root, "spec")
    items = list(specs)
    if args.include_bugs:
        items.extend(scan_artifacts(root, "bug"))

    if args.status:
        wanted = args.status.strip().lower()
        items = [item for item in items if item.status.lower() == wanted]

    index_path, changed = sync_index(root, apply=args.apply)

    return {
        "schema_version": SCHEMA_VERSION,
        "ok": True,
        "command": "list",
        "applied": bool(args.apply),
        "changed": changed,
        "index_path": str(index_path.relative_to(root)),
        "items": [
            {
                "kind": item.kind,
                "id": item.item_id,
                "title": item.title,
                "status": item.status,
                "front": item.front,
                "link": item.rel_link,
                "relates_to": list(item.relates_to),
            }
            for item in items
        ],
    }


def allocate_item_id(root: Path, explicit_id: str | None, taken: set[str] = frozenset()) -> str:
    """The explicit ID (validated, never reformatted) or the next free `NNN` not in `taken`."""
    used_ids = collect_used_ids(root)
    if explicit_id is None:
        used_ids |= {int(value) for value in taken if NNN_RE.match(value)}
        return f"{max(used_ids, default=0) + 1:03d}"
    raw_id = validate_item_id(explicit_id.strip())
    if id_in_use(root, raw_id):
        raise SdlcError(f"ID '{raw_id}' is already in use.")
    archived = archived_item_tags(root, raw_id)
    if archived:
        raise SdlcError(f"ID '{raw_id}' is already in use: archived under tag {archived[0][1]}.")
    elsewhere = find_item_on_branches(root, raw_id)
    if elsewhere:
        raise SdlcError(
            f"ID '{raw_id}' already exists on another branch: {describe_branches(elsewhere)}. "
            "Show this to the user and ask whether to continue on that branch "
            "(check it out; then it is a round, not a new item)."
        )
    if NNN_RE.match(raw_id) and int(raw_id) in used_ids:
        raise SdlcError(f"ID '{raw_id}' is already in use.")
    return raw_id


def parse_related_ids(root: Path, raw: str | None) -> list[str]:
    related_ids = [part.strip() for part in raw.split(",") if part.strip()] if raw else []
    for related in related_ids:
        validate_item_id(related)
        if not id_in_use(root, related) and not archived_item_tags(root, related):
            raise SdlcError(f"'Relates to' ID '{related}' matches no item folder.")
    return related_ids


def scaffold_item(kind: str, folder: Path, artifact: Path, item_id: str, branch: str, title: str, relates: list[str], custom_branch: bool, root: Path, origin: str | None = None) -> None:
    """Write the item's first file; a branch name off the default pattern is recorded in its header."""
    folder.mkdir(parents=True, exist_ok=False)
    if kind == "change":
        content = render_new_execution(item_id, change=True, base_commit=short_head(root))
        if custom_branch:
            content = insert_header_line(content, f"**Branch:** `{branch}`")
    else:
        content = render_new_artifact(kind, item_id, branch, title, origin)
    if relates:
        content = insert_header_line(content, f"**{RELATES_TO_HEADER}:** {', '.join(relates)}")
    artifact.write_text(content, encoding="utf-8")


def item_title(folder: Path) -> str:
    """Title of the item's spec or bug, else its folder name."""
    for name in ITEM_CONTRACT_FILES:
        if (folder / name).is_file():
            title = parse_header_fields((folder / name).read_text(encoding="utf-8"))[0]
            if title:
                return title
    return folder.name


def artifact_language(root: Path) -> str | None:
    path = ensure_within_root(root, root / ".sdlc" / "project-context.md")
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    match = re.search(r"\*\*Artifact language:\*\*[ \t]*([^·\n]+)", text)
    value = match.group(1).strip() if match else ""
    return value if value and not value.startswith("<") else None


def skeleton_item_folder(root: Path, kind: str, raw: str) -> Path:
    """The existing item folder a skeleton goes into."""
    folder, flow_kind = infer_workflow_folder(root, resolve_target_path(root, raw))
    if folder.parent.name not in ITEM_DIRS or folder.parent.parent != root / ".sdlc":
        raise SdlcError(f"'{raw}' is not an item folder under .sdlc/specs, .sdlc/bugs, or .sdlc/changes.")
    if kind != "review" and (flow_kind != "feature" or not (folder / "spec.md").is_file()):
        raise SdlcError(f"'new {kind}' needs a spec folder with spec.md, not {folder.relative_to(root).as_posix()}.")
    return folder


def render_review(folder: Path, title: str) -> str:
    links = [f"[{name}]({name})" for name in (*FOLDER_CONTRACT_FILES, "execution.md") if (folder / name).is_file()]
    if folder.parent.name != KINDS["change"].subdir:
        links = [link for link in links if not link.startswith("[execution.md]")]
    text = read_template("review.md")
    text = re.sub(r"(?m)^\*\*Source:\*\* <.*>(?= · \*\*Date:)", lambda _: f"**Source:** {' · '.join(links)}", text)
    text = text.replace("**Status:** " + " | ".join(REVIEW_STATUSES), f"**Status:** {REVIEW_STATUSES[0]}")
    text = text.replace("<feature name>", title)
    # Only a change record starts with a round history; a round on another item adds it when it happens.
    return text if folder.parent.name == KINDS["change"].subdir else drop_section(text, "Round history")


def render_skeleton(root: Path, kind: str, name: str, slug: str, title: str | None) -> tuple[Path, str, str]:
    """(path, content, id) of the file `new <kind>` adds; refuses an unknown target."""
    if kind in PROJECT_SKELETONS:
        return root / ".sdlc" / f"{kind}.md", read_template(f"{kind}.md"), kind

    if kind == "front":
        require_project_files(root)
        if not FRONT_NAME_RE.match(name):
            raise SdlcError(f"Invalid front name '{name}'. Use lowercase letters, digits, '-' and '_'.")
        text = read_template("backlog.md").replace("<front>", title or name)
        language = artifact_language(root)
        if language:
            text = text.replace(TEMPLATE_LANGUAGE, language)
        return root / front_rel(name), text, name

    require_project_files(root)
    folder = skeleton_item_folder(root, kind, name)
    title = title or item_title(folder)
    if kind == "plan":
        text = drop_section(read_template("plan.md"), "Status history").replace("<short title>", title)
        text = text.replace(status_placeholder("plan"), f"**Status:** {PRE_APPROVAL_DEFAULT['plan']}")
        text = "\n".join(line for line in text.splitlines() if not line.startswith(TEMPLATE_DROPPED_PREFIXES)) + "\n"
        return folder / "plan.md", text, folder.name
    if kind == "review":
        return folder / "review.md", render_review(folder, title), folder.name
    if kind == "pr":
        text = read_template("pr.md").replace(TEMPLATE_PR_TITLE, f"feat: {title} ({folder.name})")
        return folder / "pr.md", text, folder.name

    if not SLUG_RE.match(slug):
        raise SdlcError("'new poc' needs a lowercase kebab-case slug after the item.")
    pocs = ensure_within_root(root, folder / "pocs")
    numbers = [0]
    for entry in pocs.glob("POC-*.md") if pocs.is_dir() else []:
        match = re.match(r"POC-(\d+)-(.+)\.md$", entry.name)
        if match:
            numbers.append(int(match.group(1)))
            if match.group(2) == slug:
                raise SdlcError(f"Target path already exists: {entry.relative_to(root).as_posix()}")
    poc_id = f"POC-{max(numbers) + 1:02d}"
    number = FOLDER_NNN_RE.match(folder.name)
    text = read_template("poc.md").replace(
        "poc/NNN-POC-NN-slug", f"poc/{number.group(1) if number else folder.name}-{poc_id}-{slug}"
    )
    text = text.replace(TEMPLATE_POC_ID, poc_id).replace(TEMPLATE_ID, folder.name).replace(TEMPLATE_SLUG, slug)
    text = text.replace("**Status:** " + " | ".join(POC_STATUSES), f"**Status:** {POC_STATUSES[0]}")
    return pocs / f"{poc_id}-{slug}.md", text, poc_id


def cmd_new_skeleton(args: argparse.Namespace) -> dict[str, Any]:
    root = resolve_root(args.root)
    kind = args.kind
    name = args.slug.strip() if args.slug else ""
    slug = args.extra.strip() if args.extra else ""
    if any((args.id, args.from_backlog, args.relates_to, args.base, args.branch_name)):
        raise SdlcError(f"'new {kind}' takes only its target (and --title): it allocates no ID and creates no branch.")
    if kind in PROJECT_SKELETONS:
        if name or slug:
            raise SdlcError(f"'new {kind}' takes no target.")
    elif not name:
        raise SdlcError(f"'new {kind}' needs {'a front name' if kind == 'front' else 'the item'}.")
    if slug and kind != "poc":
        raise SdlcError(f"Unexpected argument '{slug}' for 'new {kind}'.")

    title = args.title.strip() if args.title else None
    path, content, item_id = render_skeleton(root, kind, name, slug, title)
    path = ensure_within_root(root, path)
    rel = path.relative_to(root).as_posix()
    if present(path):
        raise SdlcError(f"Target path already exists: {rel}")
    if args.apply:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as handle:
            handle.write(content.replace(TEMPLATE_DATE, datetime.date.today().isoformat()))
    return make_payload("new", applied=bool(args.apply), kind=kind, id=item_id, artifact=rel)


def cmd_new(args: argparse.Namespace) -> dict[str, Any]:
    if args.kind in SKELETON_KINDS:
        return cmd_new_skeleton(args)
    root = resolve_root(args.root)
    require_project_files(root)
    kind = args.kind
    if args.extra is not None:
        raise SdlcError(f"Unexpected argument '{args.extra}' for 'new {kind}'.")
    item_kind = KINDS[kind]
    slug = args.slug.strip() if args.slug else ""
    from_backlog = args.from_backlog
    if from_backlog is not None and (kind == "change" or slug or args.id is not None):
        raise SdlcError("--from-backlog is only for 'new spec|bug' and takes neither a slug nor --id.")
    if not slug and kind != "change" and from_backlog is None:
        raise SdlcError(f"A slug is required for 'new {kind}'.")
    if slug and not SLUG_RE.match(slug):
        raise SdlcError(
            f"Invalid slug '{slug}'. Use lowercase letters, digits, and single hyphens only."
        )

    context_text = read_project_context(root)
    base_branch = resolve_base_branch(context_text, args.base)
    ensure_git_repo(root)
    if from_backlog is not None:
        front_name = from_backlog.strip().partition("/")[0]
        if FRONT_NAME_RE.match(front_name):
            require_valid_fronts(root, [front_name])

    if args.apply:
        git_output(run_git(root, ["fetch", "origin"]), "refresh origin")

    backlog_item = resolve_backlog_item(root, from_backlog, base_branch) if from_backlog is not None else None
    explicit_id, origin = args.id, None
    if backlog_item:
        slug, explicit_id = backlog_item["name"], backlog_item["key"]
        front = backlog_item["front"]
        origin = f"[{front}/{slug}](../../backlog/{front}.md#{slug})"

    base_id = allocate_item_id(root, explicit_id, backlog_item["taken"] if backlog_item else set())
    item_id = f"{base_id}-{slug}" if slug else base_id
    default_branch = f"{item_kind.branch_prefix}/{item_id}"
    branch = validate_ref_name(args.branch_name.strip()) if args.branch_name else default_branch

    folder = ensure_within_root(root, root / ".sdlc" / item_kind.subdir / item_id)
    artifact = ensure_within_root(root, folder / item_kind.artifact)
    if folder.exists() or artifact.exists():
        raise SdlcError(f"Target path already exists: {folder.relative_to(root)}")
    if run_git(root, ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"]).returncode == 0:
        raise SdlcError(f"Branch already exists: {branch}")

    relates = parse_related_ids(root, args.relates_to)
    title = args.title.strip() if args.title else (slug or base_id).replace("-", " ").capitalize()
    index_updated = False
    if origin:
        render_new_artifact(kind, item_id, branch, title, origin)  # a broken template stops here, before any change

    if args.apply:
        if run_git(root, ["show-ref", "--verify", "--quiet", f"refs/remotes/origin/{base_branch}"]).returncode != 0:
            raise SdlcError(f"Integration branch not found after fetch: origin/{base_branch}")
        # Local changes of the user travel with the checkout; when Git refuses, its own error is shown.
        checkout = run_git(root, ["checkout", "-b", branch, f"origin/{base_branch}"])
        if checkout.returncode != 0:
            raise SdlcError(
                f"Git refused to create branch '{branch}': {checkout.stderr.strip() or checkout.stdout.strip()}"
            )
        scaffold_item(kind, folder, artifact, item_id, branch, title, relates, branch != default_branch, root, origin)
        if backlog_item:
            write_item_id(root, backlog_item["front"], backlog_item["name"], base_id)
        if kind == "spec":
            _, index_updated = sync_index(root, apply=True)

    return make_payload(
        "new",
        applied=bool(args.apply),
        kind=kind,
        id=item_id,
        branch=branch,
        base_branch=f"origin/{base_branch}",
        folder=str(folder.relative_to(root)),
        artifact=str(artifact.relative_to(root)),
        index_updated=index_updated,
        **(
            {"front_file": front_rel(backlog_item["front"]), "front_item": f"{backlog_item['front']}/{slug}"}
            if backlog_item
            else {}
        ),
    )


def heading_marks(lines: list[str]) -> list[tuple[int, str]]:
    """(line index, heading) of every `## ` heading outside fenced code blocks: the one section scanner."""
    marks: list[tuple[int, str]] = []
    in_fence = False
    for idx, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("## "):
            marks.append((idx, line[3:].strip()))
    return marks


def section_spans(lines: list[str]) -> list[tuple[str, int, int]]:
    """(heading, heading line index, end index exclusive) of every section, in file order."""
    marks = heading_marks(lines)
    ends = [idx for idx, _ in marks[1:]] + [len(lines)]
    return [(heading, start, end) for (start, heading), end in zip(marks, ends)]


def find_section(lines: list[str], heading: str) -> tuple[int, int] | None:
    """Span (heading line index, end exclusive) of the first section with this heading."""
    for name, start, end in section_spans(lines):
        if name == heading:
            return start, end
    return None


def extract_sections(text: str) -> tuple[list[str], list[tuple[str, list[str]]]]:
    """Split markdown into header lines (before first ##) and (heading, body_lines) sections.

    Code-fence aware so ## headings inside fenced code blocks are ignored.
    """
    lines = text.splitlines()
    spans = section_spans(lines)
    header_end = spans[0][1] if spans else len(lines)
    return lines[:header_end], [(name, lines[start + 1 : end]) for name, start, end in spans]


def get_section_lines(text: str, heading: str) -> list[str] | None:
    lines = text.splitlines()
    span = find_section(lines, heading)
    return None if span is None else lines[span[0] + 1 : span[1]]


def has_section(text: str, heading: str) -> bool:
    return get_section_lines(text, heading) is not None


def round_entries(text: str) -> list[tuple[int, list[str]]]:
    """Round entries (`## Round N — date`) of an execution.md, in file order."""
    _, sections = extract_sections(text)
    found: list[tuple[int, list[str]]] = []
    for name, body in sections:
        match = ROUND_HEADING_RE.match(name)
        if match:
            found.append((int(match.group(1)), body))
    return found


def filled_instruction_items(lines: list[str]) -> int:
    """Count I-NN items that carry real text (not empty, not a <placeholder>)."""
    count = 0
    for line in lines:
        match = I_ITEM_RE.match(line)
        if match and match.group(2) and not match.group(2).startswith("<"):
            count += 1
    return count


def strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def bug_open_decisions_is_none(text: str) -> bool:
    body = get_section_lines(text, "Open decisions")
    if body is None:
        return False
    cleaned = strip_html_comments("\n".join(body)).strip()
    if not cleaned:
        return False
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    if len(lines) != 1:
        return False
    normalized = lines[0].lstrip("-* ").rstrip(".").strip().strip("`").strip().lower()
    return normalized == "none"


def normalize_contract_for_diff(text: str) -> str:
    """Normalize an artifact so only approval, Blocked, and ## Status history metadata are ignored."""
    header_lines, sections = extract_sections(text)

    norm_header: list[str] = []
    for line in header_lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(f"**{APPROVED_COMMIT_HEADER}:**") or stripped.startswith(f"**{BLOCKED_HEADER}:**"):
            continue
        norm_line = STATUS_SUB_RE.sub(r"\1<STATUS>\3", line)
        norm_header.append(norm_line.rstrip())

    norm_body: list[str] = []
    for name, body in sections:
        if name == "Status history":
            continue
        norm_body.append(f"## {name}")
        norm_body.extend(ln.rstrip() for ln in body)

    while norm_body and norm_body[-1] == "":
        norm_body.pop()

    return "\n".join(norm_header) + "\n\n" + "\n".join(norm_body)


def detect_artifact_kind(path: Path) -> str:
    kind = ARTIFACT_FILES.get(path.name)
    if path.parent.name == "pocs" and re.match(r"POC-\d+-.+\.md$", path.name):
        kind = "poc"
    elif path.parent.name == ".sdlc" and path.name in PROJECT_FILES:
        kind = path.stem
    if not kind:
        raise SdlcError(f"Unsupported artifact file: {path.name}")
    return kind


def resolve_target_path(root: Path, raw_target: str) -> Path:
    """Resolve a file path, workflow folder path, or item ID strictly inside root."""
    candidate = Path(raw_target)
    if candidate.is_absolute() or "/" in raw_target or "\\" in raw_target or ".." in candidate.parts or raw_target.endswith(".md"):
        resolved = ensure_within_root(root, candidate)
        if not resolved.exists():
            refuse_archived_target(root, raw_target)
            raise SdlcError(f"Target does not exist: {raw_target}")
        return resolved

    # Try exact or ID-prefix match under .sdlc/specs/, .sdlc/bugs/, and .sdlc/changes/
    matches: list[Path] = []
    for subdir in ITEM_DIRS:
        base = root / ".sdlc" / subdir
        if not present(base):
            continue
        resolved_base = ensure_within_root(root, base)
        if not resolved_base.is_dir():
            continue
        exact = resolved_base / raw_target
        if present(exact):
            matches.append(ensure_within_root(root, exact))
            continue
        if ITEM_ID_RE.match(raw_target):
            for entry in sorted(resolved_base.iterdir(), key=lambda p: p.name):
                if entry.name.startswith(f"{raw_target}-"):
                    matches.append(ensure_within_root(root, entry))

    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        rels = ", ".join(str(m.relative_to(root)) for m in matches)
        raise SdlcError(
            f"Ambiguous target '{raw_target}': matches {rels}. Ask the user which item it is and pass that folder path."
        )

    # Fall back to relative path inside root
    resolved = ensure_within_root(root, candidate)
    if not resolved.exists():
        refuse_archived_target(root, raw_target)
        raise SdlcError(f"Target not found: {raw_target}")
    return resolved


def resolve_contract_file(root: Path, raw_target: str) -> tuple[Path, str]:
    """Resolve target to a contract file (spec.md, plan.md, or bug.md) inside root."""
    resolved = resolve_target_path(root, raw_target)
    holder = resolved if resolved.is_dir() else resolved.parent
    if holder.parent.name == KINDS["change"].subdir:
        raise SdlcError("'sdlc state' does not apply to a change record (nothing to approve).")
    if resolved.is_dir():
        for fname in ITEM_CONTRACT_FILES:
            cand = resolved / fname
            if present(cand):
                file_path = ensure_within_root(root, cand)
                return file_path, detect_artifact_kind(file_path)
        raise SdlcError(f"No spec.md or bug.md found in directory: {resolved.relative_to(root)}")

    kind = detect_artifact_kind(resolved)
    if kind not in CONTRACT_STATUSES:
        raise SdlcError(f"'sdlc state' only supports spec.md, plan.md, and bug.md (got {resolved.name}).")
    return resolved, kind


def check_post_approval_integrity(
    root: Path, artifact_path: Path, approved_commit: str, current_text: str
) -> tuple[bool, str | None, str | None]:
    """Verify Approved commit exists and contract body matches C1 outside allowed metadata.

    Returns (ok, error_code, error_message).
    """
    if not approved_commit or approved_commit.startswith("<") or not SHA_RE.match(approved_commit):
        return False, "INVALID_APPROVED_COMMIT", f"Invalid Approved commit value: '{approved_commit}'."

    verify = run_git(root, ["rev-parse", "--verify", f"{approved_commit}^{{commit}}"])
    if verify.returncode != 0:
        return False, "UNKNOWN_APPROVED_COMMIT", f"Approved commit '{approved_commit}' not found in Git."

    rel_posix = artifact_path.relative_to(root).as_posix()
    show = run_git(root, ["show", f"{approved_commit}:{rel_posix}"])
    if show.returncode != 0:
        return (
            False,
            "APPROVED_COMMIT_MISSING_ARTIFACT",
            f"Artifact '{rel_posix}' not found at Approved commit '{approved_commit}'.",
        )

    if normalize_contract_for_diff(show.stdout) != normalize_contract_for_diff(current_text):
        return (
            False,
            "POST_APPROVAL_BODY_MODIFIED",
            f"Contract body differs from Approved commit '{approved_commit}' outside approval/Blocked/Status history metadata.",
        )

    return True, None, None


def validate_artifact_file(root: Path, artifact_path: Path) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Validate a single SDLC artifact file read-only. Returns (summary_dict, errors)."""
    rel_posix = artifact_path.relative_to(root).as_posix()
    kind = detect_artifact_kind(artifact_path)
    text = artifact_path.read_text(encoding="utf-8")
    _, fields = parse_header_fields(text)
    errors: list[dict[str, str]] = []

    def add_err(code: str, message: str) -> None:
        errors.append({"code": code, "artifact": rel_posix, "message": message})

    for req_key in REQUIRED_HEADERS.get(kind, ()):
        val = fields.get(req_key, "").strip()
        if not val:
            add_err("MISSING_HEADER", f"Missing required header '{req_key}'.")

    relates_to = parse_relates_to(fields)
    for related in relates_to:
        valid = bool(ITEM_ID_RE.match(related)) and ".." not in related
        if valid and (id_in_use(root, related) or archived_item_tags(root, related)):
            continue
        if valid and deleted_in_history(root, related):
            add_err("DELETED_RELATED_ID", f"'Relates to' lists '{related}', deleted without being archived.")
        else:
            add_err("UNKNOWN_RELATED_ID", f"'Relates to' lists '{related}', which matches no item folder.")

    status = fields.get("Status", "").strip()
    approved_commit = fields.get(APPROVED_COMMIT_HEADER, "").strip() or None
    blocked_reason = fields.get(BLOCKED_HEADER, "").strip() or None
    return_to = fields.get(RETURN_TO_HEADER, "").strip() or None
    readiness_blockers: list[dict[str, str]] = []

    if kind in CONTRACT_STATUSES:
        if status and status not in CONTRACT_STATUSES[kind]:
            allowed = ", ".join(sorted(CONTRACT_STATUSES[kind]))
            add_err("INVALID_STATUS", f"Invalid Status '{status}' for {kind}. Allowed: {allowed}.")

        if kind == "spec" and has_section(text, "Open items"):
            readiness_blockers.append(
                {
                    "code": "OPEN_ITEMS_PRESENT",
                    "artifact": rel_posix,
                    "message": "spec.md still contains '## Open items' and cannot be approved.",
                }
            )
        if kind == "bug" and not bug_open_decisions_is_none(text):
            readiness_blockers.append(
                {
                    "code": "OPEN_DECISIONS_PRESENT",
                    "artifact": rel_posix,
                    "message": "bug.md must have '## Open decisions' set to 'None' before approval.",
                }
            )

        if status == "approved":
            for blk in readiness_blockers:
                errors.append(blk)
            if not approved_commit:
                add_err("MISSING_APPROVED_COMMIT", "Approved artifact is missing 'Approved commit' header.")
            else:
                ok_diff, err_code, err_msg = check_post_approval_integrity(
                    root, artifact_path, approved_commit, text
                )
                if not ok_diff and err_code and err_msg:
                    add_err(err_code, err_msg)
        elif status in ("proposed", "decision pending", "open"):
            if approved_commit:
                add_err(
                    "UNEXPECTED_APPROVED_COMMIT",
                    f"Pre-approval artifact (Status: {status}) must not have 'Approved commit'.",
                )

        if status == "blocked":
            if not blocked_reason or blocked_reason.startswith("<"):
                add_err("MISSING_BLOCKED_REASON", "Blocked artifact is missing a valid 'Blocked' reason header.")
            if not return_to or return_to not in RETURN_STAGES:
                add_err(
                    "INVALID_RETURN_STAGE",
                    f"Blocked artifact must have 'Return to' in {sorted(RETURN_STAGES)} (got '{return_to or ''}').",
                )
            hist_lines = get_section_lines(text, "Status history")
            if hist_lines is None or not any("— blocked:" in ln for ln in hist_lines):
                add_err(
                    "MISSING_STATUS_HISTORY",
                    "Blocked artifact must record the block in '## Status history'.",
                )
        else:
            if blocked_reason or return_to:
                add_err(
                    "STALE_BLOCKED_HEADER",
                    f"Non-blocked artifact (Status: {status}) must not contain 'Blocked'/'Return to' header.",
                )

        if status == "cancelled":
            if approved_commit:
                add_err(
                    "UNEXPECTED_APPROVED_COMMIT",
                    "Cancelled artifact must not retain 'Approved commit' header.",
                )
            hist_lines = get_section_lines(text, "Status history")
            if hist_lines is None or not any("— cancelled:" in ln for ln in hist_lines):
                add_err(
                    "MISSING_STATUS_HISTORY",
                    "Cancelled artifact must record the cancellation reason in '## Status history'.",
                )

    elif kind == "review":
        if status and status not in REVIEW_STATUSES:
            add_err("INVALID_STATUS", f"Invalid Status '{status}' for review.md.")
        result_val = fields.get("Result", "").strip()
        if result_val and result_val not in REVIEW_RESULTS:
            add_err("INVALID_RESULT", f"Invalid Result '{result_val}' for review.md.")
        self_rev = fields.get("Self-review", "").strip()
        if self_rev and self_rev not in SELF_REVIEW_VALUES:
            add_err("INVALID_SELF_REVIEW", f"Invalid Self-review '{self_rev}' for review.md.")

    elif kind == "execution":
        if status and status not in EXECUTION_STATUSES:
            add_err("INVALID_STATUS", f"Invalid Status '{status}' for execution.md.")
        for sec in EXECUTION_SECTIONS:
            if not has_section(text, sec):
                add_err("MISSING_SECTION", f"execution.md is missing required section '## {sec}'.")

    summary = {
        "kind": kind,
        "path": rel_posix,
        "status": status or None,
        "approved_commit": approved_commit,
        "blocked": blocked_reason,
        "return_to": return_to,
        "ready_for_approval": len(readiness_blockers) == 0,
        "readiness_blockers": readiness_blockers,
        "relates_to": relates_to,
    }
    return summary, errors


def marker_spans(line: str) -> list[str]:
    """The template markers of one line: `<...>` outside code, or a code span that is exactly one."""
    spans = [(m.start(), m.end(), m.group(0)) for m in CODE_SPAN_RE.finditer(line)]

    def closing(text: str, at: int) -> int:
        depth = 0
        for idx in range(at, len(text)):
            depth += {"<": 1, ">": -1}.get(text[idx], 0)
            if depth == 0:
                return idx
        return -1

    found = [
        whole for _, _, whole in spans
        if (body := whole.strip("`")).startswith("<") and closing(body, 0) == len(body) - 1
    ]
    at = 0
    while (at := line.find("<", at)) >= 0:
        inside = next((end for start, end, _ in spans if start < at < end), None)
        if inside is not None:
            at = inside
            continue
        end = closing(line, at)
        if end > at + 1 and not line[at + 1].isspace() and line[at + 1] not in "!=":
            found.append(line[at : end + 1])
            at = end
        at += 1
    return found


def template_markers(kind: str) -> set[str]:
    lines, _ = visible_lines(read_template(TEMPLATE_FILES[kind]))
    return {marker for line in lines for marker in marker_spans(line)}


def line_has_marker(line: str, marker: str) -> bool:
    """The marker in the same form as in its template; one quoted inside a longer code span does not count."""
    spans = [(m.start(), m.end(), m.group(0)) for m in CODE_SPAN_RE.finditer(line)]
    if marker.startswith("`"):
        return any(whole == marker for _, _, whole in spans)
    at = line.find(marker)
    while at >= 0:
        if not any(start < at < end for start, end, _ in spans):
            return True
        at = line.find(marker, at + 1)
    return False


def marker_findings(kind: str, lines: list[str], status: str) -> list[tuple[int, str, str]]:
    markers = sorted(template_markers(kind), key=len, reverse=True)
    found: list[tuple[int, str, str]] = []
    section = ""
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            section = line[3:].strip()
        if kind == "poc" and status != "concluded":
            if section in POC_RUN_SECTIONS or line.startswith(POC_OPEN_LINES.get(status, ())):
                continue
        hits: list[str] = []
        for marker in markers:  # a marker inside a longer one is reported once
            if line_has_marker(line, marker) and not any(marker in other for other in hits):
                hits.append(marker)
        found += [(number, "TEMPLATE_MARKER", f"template marker left unfilled: {marker}") for marker in hits]
    return found


def list_items(lines: list[str], span: tuple[int, int]) -> list[tuple[int, str, str]]:
    """(line number, first line, whole block) of each top-level bullet of a section."""
    start, end = span
    starts = [idx for idx in range(start + 1, end) if re.match(r"[-*]\s", lines[idx])]
    items: list[tuple[int, str, str]] = []
    for idx in starts:
        stop = next((i for i in range(idx + 1, end) if re.match(r"[-*]\s|#", lines[i])), end)
        items.append((idx + 1, lines[idx][2:].strip(), "\n".join(lines[idx:stop])))
    return items


def field_value(block: str, name: str) -> str:
    """Text after `**name:**` (or `name:`), up to the next field; empty when absent."""
    match = re.search(rf"\*\*{re.escape(name)}:\*\*\s*((?:(?!\*\*[A-Z][A-Za-z ]*:\*\*).)*)", block, re.DOTALL)
    return match.group(1).strip(" \n-·") if match else ""


def first_word(value: str) -> str:
    match = re.match(r"`?([A-Za-z-]+)", value)
    return match.group(1).lower() if match else ""


def missing_fields(name: str, block: str, fields: tuple[str, ...]) -> list[str]:
    return [f"{name} is missing '**{field}:**' or it is empty." for field in fields if not field_value(block, field)]


def item_findings(kind: str, lines: list[str]) -> list[tuple[int, str, str]]:
    """Format of the items the agent writes; the prose of a well-formed one is never judged."""
    found: list[tuple[int, str]] = []
    seen: set[str] = set()
    marks = heading_marks(lines)
    ends = [idx for idx, _ in marks[1:]] + [len(lines)]
    sections = [(name, (start, end)) for (start, name), end in zip(marks, ends)]

    def identify(number: int, first: str, pattern: re.Pattern[str], expected: str) -> str | None:
        match = pattern.match(first)
        if not match:
            found.append((number, f"'{first[:40]}' is not {expected}."))
            return None
        item = match.group(1)
        if item in seen:
            found.append((number, f"{item} is repeated."))
        seen.add(item)
        return item

    def looks_like(first: str, prefix: str) -> bool:
        return bool(re.match(rf"(?:\*\*)?(?:{prefix})-?\d", first))

    for name, span in sections:
        items = [item for item in list_items(lines, span) if item[1].rstrip(".").lower() != "none"]
        if kind == "spec" and name == "Acceptance criteria":
            if not items:
                found.append((span[0] + 1, "'## Acceptance criteria' has no '- **AC-NN:** ...' item."))
            for number, first, _ in items:
                identify(number, first, CRITERION_RE, "a criterion '- **AC-NN:** <text>'")
        elif kind in TASK_FIELDS and name == "Tasks":
            if kind != "spec" and not items:
                found.append((span[0] + 1, "'## Tasks' has no task."))
            prefix = "B<ID>-XX" if kind == "bug" else "T<ID>-XX"
            for number, first, block in items:
                task = identify(number, first, TASK_ID_RE, f"a task '- **{prefix} — <outcome>.**'")
                if task:
                    found += [(number, why) for why in missing_fields(task, block, TASK_FIELDS[kind])]
        elif kind == "review" and name == "Findings":
            for number, first, block in items:
                if not looks_like(first, "R"):
                    continue
                finding = identify(number, first, FINDING_ID_RE, "a finding '- **R-NN — <title>.**'")
                if not finding:
                    continue
                is_open = first_word(field_value(block, "Status")) in ("open", "")
                found += [(number, why) for why in missing_fields(finding, block, FINDING_FIELDS if is_open else FINDING_FIELDS[:2])]
                severity = field_value(block, "Severity")
                if severity and first_word(severity) not in SEVERITIES:
                    found.append((number, f"{finding} has an invalid 'Severity': use {', '.join(SEVERITIES)}."))
        elif kind == "review" and name == "Decision audit":
            for number, first, block in items:
                if not looks_like(first, "P"):
                    continue
                point = identify(number, first, POINT_ID_RE, "a point '- **P-NN — <title>.**'")
                if not point:
                    continue
                required = ["Status"]
                classification = field_value(block, "Classification")
                if first_word(field_value(block, "Status")) in ("open", ""):
                    required += ["Source", "Criterion", "Classification"]
                    if first_word(classification) == "blocking":
                        required.append("Correction")
                found += [(number, why) for why in missing_fields(point, block, tuple(required))]
                if classification and first_word(classification) not in CLASSIFICATIONS:
                    found.append((number, f"{point} has an invalid 'Classification': use {' or '.join(CLASSIFICATIONS)}."))
        elif kind == "execution" and name == "Spec deviations":
            for number, first, block in items:
                if not re.match(r"(?:\*\*)?D-?\d", first):
                    continue
                decision = identify(number, first, DECISION_ID_RE, "a decision '- D-NN — <decision>.'")
                if decision:
                    found += [
                        (number, f"{decision} is missing '{field}:'.")
                        for field in ("Basis", "Reason", "Alternatives")
                        if not re.search(rf"\b{field}:(?:\*\*)?\s*\S", block)
                    ]
        elif kind == "execution" and (name == "Instruction" or ROUND_HEADING_RE.match(name)):
            seen.clear()  # each round numbers its own instructions
            for number, first, block in items:
                if not looks_like(first, "I"):
                    continue
                instruction = identify(number, first, INSTRUCTION_ID_RE, "an instruction '- **I-NN:** <text>'")
                if instruction:
                    found += [
                        (number, f"{instruction} is missing '· {field}: ...'.")
                        for field in ("Expected", "Check")
                        if not re.search(rf"\b{field}:\s*\S", block)
                    ]
            if not any(line.startswith("**Risk triggers:**") for line in lines[span[0] : span[1]]):
                found.append((span[0] + 1, f"'## {name}' is missing its '**Risk triggers:**' line."))
    return [(number, "ITEM_INVALID", why) for number, why in found]


def structure_findings(kind: str, text: str, lines: list[str]) -> list[tuple[int, str, str]]:
    """Missing headers and sections, and invalid fixed values."""
    found: list[tuple[int, str]] = []
    title, fields = parse_header_fields(text)
    if not title:
        found.append((1, "missing the '# <title>' heading."))
    for header in STRUCTURE_HEADERS.get(kind, ()):
        if not fields.get(header):
            found.append((1, f"missing the '**{header}:**' header."))
    present_sections = [name for _, name in heading_marks(lines)]
    for section in REQUIRED_SECTIONS.get(kind, ()):
        if not any(name == section or name.startswith(f"{section} (") for name in present_sections):
            found.append((1, f"missing the '## {section}' section."))
    for header in ("Date", "Updated"):
        value = fields.get(header)
        if value and not value.startswith("<") and not re.match(r"\d{4}-\d{2}-\d{2}", value):
            found.append((1, f"'{header}' is '{value}': use YYYY-MM-DD."))
    if kind == "poc" and fields.get("Status") and fields["Status"] not in POC_STATUSES:
        found.append((1, f"invalid Status '{fields['Status']}': use {', '.join(POC_STATUSES)}."))
    mode = fields.get("Mode", "")
    if kind == "execution" and mode and not re.match(r"(?:direct|subagent \(.+\))$", mode):
        found.append((1, f"invalid Mode '{mode}': use 'direct' or 'subagent (<name>)'."))
    if kind == "project-context":
        for line in lines:
            match = re.match(r"[-*] \*\*Feature PR drafts:\*\*\s*(.*?)\.?\s*$", line)
            if match and not match.group(1).startswith("<") and match.group(1) not in PR_DRAFT_VALUES:
                found.append((1, f"invalid 'Feature PR drafts' value: use {', '.join(PR_DRAFT_VALUES)}."))
    return [(number, "STRUCTURE_INVALID", why) for number, why in found]


def rule_findings(root: Path, path: Path, kind: str) -> list[dict[str, Any]]:
    """Every structural, marker, and item finding of one artifact (a front only has markers to add)."""
    rel = path.relative_to(root).as_posix()
    text = path.read_text(encoding="utf-8")
    lines, _ = visible_lines(text)
    found = marker_findings(kind, lines, parse_header_fields(text)[1].get("Status", ""))
    if kind != "front":
        found += structure_findings(kind, text, lines) + item_findings(kind, lines)
    return [
        {"code": code, "artifact": rel, "line": line, "message": f"line {line}: {why}"}
        for line, code, why in sorted(found)
    ]


def poc_files(root: Path, folder: Path) -> list[Path]:
    pocs = folder / "pocs"
    if not present(pocs) or not ensure_within_root(root, pocs).is_dir():
        return []
    return [ensure_within_root(root, path) for path in sorted(pocs.glob("POC-*.md"))]


def has_been_approved(path: Path) -> bool:
    """Whether a contract file left its pre-approval states."""
    if not path.is_file():
        return False
    _, fields = parse_header_fields(path.read_text(encoding="utf-8"))
    status = fields.get("Status", "")
    return status in ("approved", "cancelled") or (status == "blocked" and bool(fields.get(APPROVED_COMMIT_HEADER)))


def is_advisory(path: Path, kind: str, folder: Path, flow_kind: str, target: Path, round_mode: bool) -> bool:
    """Whether a format finding is reported as a warning: delivered contracts and rounds."""
    if round_mode:
        return True
    if kind in CONTRACT_STATUSES:
        return has_been_approved(path)
    # A file without a status contract of its own stays an error when it is the target.
    if flow_kind == "change" or path == target:
        return False
    return has_been_approved(folder / KINDS["bug" if flow_kind == "bug" else "spec"].artifact)


def in_round(folder: Path) -> bool:
    execution, review = folder / "execution.md", folder / "review.md"
    if execution.is_file() and round_entries(execution.read_text(encoding="utf-8")):
        return True
    lines = review.read_text(encoding="utf-8").splitlines() if review.is_file() else []
    return bool(lines and PENDING_ROUND_RE.match(lines[0]))


def infer_workflow_folder(root: Path, resolved: Path) -> tuple[Path, str]:
    """Determine (workflow_folder, flow_kind ['feature' | 'bug' | 'change']) from a file or folder."""
    folder = resolved if resolved.is_dir() else resolved.parent
    folder = ensure_within_root(root, folder)
    if folder.parent.name == KINDS["change"].subdir:
        return folder, "change"
    if (folder / KINDS["bug"].artifact).exists() or folder.parent.name == KINDS["bug"].subdir:
        return folder, "bug"
    return folder, "feature"


def stage_artifact_names(stage: str, flow_kind: str, folder: Path) -> list[str]:
    """Files of the item folder a stage validates besides the target itself."""
    if flow_kind == "change":
        return ["execution.md"]
    names = ["spec.md" if flow_kind == "feature" else "bug.md"]
    if flow_kind == "feature" and stage in ("plan", "code", "review") and (folder / "plan.md").exists():
        names.append("plan.md")
    if stage == "review" and (folder / "execution.md").exists():
        names.append("execution.md")
    return names


def collect_check_artifacts(
    root: Path, resolved: Path, folder: Path, flow_kind: str, stage: str | None
) -> list[Path]:
    """The artifact files `check` validates: the target, plus the stage's own files of its folder."""
    execution_file = folder / "execution.md"
    paths: list[Path] = []
    if resolved.is_file():
        paths.append(resolved)
    elif flow_kind == "change":
        if not execution_file.is_file():
            raise SdlcError(f"No execution.md found in change record: {resolved.relative_to(root)}")
        paths.append(ensure_within_root(root, execution_file))
    else:
        paths.extend(ensure_within_root(root, resolved / name) for name in FOLDER_CONTRACT_FILES if present(resolved / name))
        if not paths:
            raise SdlcError(f"No SDLC contract artifacts found in: {resolved.relative_to(root)}")

    if stage is not None:
        for name in stage_artifact_names(stage, flow_kind, folder):
            if present(folder / name):
                candidate = ensure_within_root(root, folder / name)
                if candidate not in paths:
                    paths.append(candidate)
    return paths


def stage_errors(stage: str, flow_kind: str, by_kind: dict[str, dict[str, Any]], target_rel: str) -> list[dict[str, str]]:
    """Stage preconditions on the artifacts already validated (the one place that knows them)."""
    errors: list[dict[str, str]] = []

    def fail(code: str, artifact: str, message: str) -> None:
        errors.append({"code": code, "artifact": artifact, "message": message})

    def missing(message: str) -> None:
        fail("STAGE_PRECONDITION_FAILED", target_rel, message)

    def inactive(key: str) -> None:
        status = by_kind[key]["status"]
        if status in BLOCKED_STATUSES:
            fail("STAGE_PRECONDITION_FAILED", by_kind[key]["path"], f"Cannot proceed in stage '{stage}' while {key}.md is '{status}'.")

    def approved(key: str) -> None:
        status = by_kind[key]["status"]
        if status != "approved":
            fail("UPSTREAM_NOT_APPROVED", by_kind[key]["path"], f"Stage '{stage}' requires {key}.md Status 'approved' (found '{status}').")

    if flow_kind == "change":
        if stage not in ("code", "review"):
            missing(f"Stage '{stage}' does not apply to a change record (use 'code' or 'review').")
    elif stage in ("spec", "bug"):
        wanted, key = ("feature", "spec") if stage == "spec" else ("bug", "bug")
        if flow_kind != wanted or key not in by_kind:
            missing(f"Stage '{stage}' requires a {wanted} folder with {key}.md.")
        else:
            inactive(key)
    elif stage == "plan":
        if flow_kind != "feature" or "spec" not in by_kind:
            missing("Stage 'plan' requires an approved spec.md.")
        else:
            approved("spec")
            if "plan" in by_kind:
                inactive("plan")
    else:
        key = "spec" if flow_kind == "feature" else "bug"
        if key not in by_kind:
            missing(f"Stage '{stage}' requires an approved {key}.md.")
        else:
            approved(key)
        if flow_kind == "feature" and "plan" in by_kind:
            approved("plan")
    return errors


def instruction_errors(flow_kind: str, execution_text: str, rounds: list[tuple[int, list[str]]], exec_rel: str) -> list[dict[str, str]]:
    """A change record or the latest round needs at least one filled I-NN item."""
    if flow_kind == "change":
        lines: list[str] | None = get_section_lines(execution_text, "Instruction") or []
    else:
        lines = rounds[-1][1] if rounds else None
    if lines is None or filled_instruction_items(lines) > 0:
        return []
    return [
        {
            "code": "INSTRUCTION_MISSING",
            "artifact": exec_rel,
            "message": "The instruction is missing or empty: record at least one filled '- **I-NN:**' item.",
        }
    ]


def is_round_warning(err: dict[str, str]) -> bool:
    """In round mode, approval failures (and a missing `Branch` header) only warn."""
    return err["code"] in ROUND_WARNING_CODES or (err["code"] == "MISSING_HEADER" and "'Branch'" in err["message"])


def cmd_check(args: argparse.Namespace) -> dict[str, Any]:
    root = resolve_root(args.root)
    require_project_files(root)
    resolved = resolve_target_path(root, args.target)
    stage = args.stage
    is_front = resolved.parent == root / BACKLOG_DIR
    is_doc = resolved.parent in (root / "docs" / "specs", root / "docs" / "decisions")
    is_project = resolved.parent == root / ".sdlc" and resolved.name in PROJECT_FILES
    if (is_front or is_doc or is_project) and resolved.suffix == ".md":
        if stage is not None or args.round:
            raise SdlcError("--stage and --round do not apply to a project file, a backlog front, or a documentation file.")
        rel = resolved.relative_to(root).as_posix()
        artifacts: list[dict[str, Any]] = []
        if is_front:
            errors = front_file_errors(resolved, rel)
            if not errors:
                errors = rule_findings(root, resolved, "front")
        elif is_doc:
            errors = doc_file_errors(root, resolved)
        else:
            summary, errors = validate_artifact_file(root, resolved)
            artifacts.append(summary)
            errors = errors + rule_findings(root, resolved, summary["kind"])
        return make_payload(
            "check", ok=not errors, target=rel, stage=None, round=False, artifacts=artifacts, errors=errors, warnings=[]
        )

    folder, flow_kind = infer_workflow_folder(root, resolved)
    execution_file = folder / "execution.md"
    execution_text = execution_file.read_text(encoding="utf-8") if execution_file.is_file() else ""
    rounds = round_entries(execution_text) if flow_kind != "change" else []
    round_mode = flow_kind != "change" and (bool(getattr(args, "round", False)) or bool(rounds))

    summaries: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    by_kind: dict[str, dict[str, Any]] = {}
    advisory: list[dict[str, Any]] = []
    paths = collect_check_artifacts(root, resolved, folder, flow_kind, stage)
    if folder / "spec.md" in paths:
        paths += [path for path in poc_files(root, folder) if path not in paths]
    for path in paths:
        summary, art_errors = validate_artifact_file(root, path)
        summaries.append(summary)
        by_kind[summary["kind"]] = summary
        errors.extend(art_errors)
        rules = rule_findings(root, path, summary["kind"])
        if is_advisory(path, summary["kind"], folder, flow_kind, resolved, round_mode):
            advisory.extend(rules)
        else:
            errors.extend(rules)

    target_rel = resolved.relative_to(root).as_posix()
    if round_mode:  # blocked and cancelled items still block the round
        for key in ("spec", "plan", "bug"):
            if key in by_kind and by_kind[key]["status"] in BLOCKED_STATUSES:
                errors.append(
                    {
                        "code": "STAGE_PRECONDITION_FAILED",
                        "artifact": by_kind[key]["path"],
                        "message": f"Cannot start a round while {key}.md is '{by_kind[key]['status']}'.",
                    }
                )
    if stage is not None:
        errors.extend(stage_errors(stage, flow_kind, by_kind, target_rel))
    if stage in ("code", "review") and execution_text:
        errors.extend(instruction_errors(flow_kind, execution_text, rounds, execution_file.relative_to(root).as_posix()))

    warnings = [e for e in errors if e["code"] == "DELETED_RELATED_ID" or (round_mode and is_round_warning(e))]
    errors = [e for e in errors if e not in warnings]
    warnings += advisory
    return make_payload(
        "check",
        ok=not errors,
        target=target_rel,
        stage=stage,
        round=round_mode,
        artifacts=summaries,
        errors=errors,
        warnings=warnings,
    )


def update_artifact_header(
    text: str,
    *,
    new_status: str,
    approved_commit: str | None = None,
    keep_approved_commit: bool = False,
    blocked_line: str | None = None,
) -> str:
    """Update only Status, Approved commit, and Blocked header lines before the first ## heading."""
    lines = text.splitlines()
    marks = heading_marks(lines)
    first_section_idx = marks[0][0] if marks else len(lines)

    header = lines[:first_section_idx]
    body = lines[first_section_idx:]

    existing_approved_line: str | None = None
    cleaned_header: list[str] = []
    status_updated = False
    for line in header:
        stripped = line.strip()
        if stripped.startswith(f"**{APPROVED_COMMIT_HEADER}:**"):
            existing_approved_line = line
            continue
        if stripped.startswith(f"**{BLOCKED_HEADER}:**"):
            continue
        if not status_updated and "**Status:**" in line:
            line = STATUS_SUB_RE.sub(rf"\g<1>{new_status}\g<3>", line, count=1)
            status_updated = True
        cleaned_header.append(line)

    if not status_updated:
        raise SdlcError("Could not locate '**Status:**' header line to update.")

    # Find anchor line (after **Branch:** if present, else after **Status:** line)
    insert_at = len(cleaned_header)
    for idx, line in enumerate(cleaned_header):
        if line.strip().startswith("**Branch:**"):
            insert_at = idx + 1
            break
    else:
        for idx, line in enumerate(cleaned_header):
            if "**Status:**" in line:
                insert_at = idx + 1
                break

    extra_lines: list[str] = []
    if approved_commit is not None:
        extra_lines.append(f"**{APPROVED_COMMIT_HEADER}:** {approved_commit}")
    elif keep_approved_commit and existing_approved_line is not None:
        extra_lines.append(existing_approved_line)
    if blocked_line is not None:
        extra_lines.append(blocked_line)

    new_header = cleaned_header[:insert_at] + extra_lines + cleaned_header[insert_at:]
    # Ensure exactly one blank line separating header and body when body exists
    while new_header and new_header[-1].strip() == "":
        new_header.pop()
    if body:
        new_header.append("")

    return "\n".join(new_header + body) + "\n"


def append_status_history(text: str, entry: str) -> str:
    """Append a permanent bullet entry to ## Status history (creating the section if absent)."""
    lines = text.splitlines()
    span = find_section(lines, "Status history")
    if span is None:
        trimmed = list(lines)
        while trimmed and trimmed[-1].strip() == "":
            trimmed.pop()
        trimmed.extend(["", "## Status history", "", entry])
        return "\n".join(trimmed) + "\n"

    start, insert_at = span
    while insert_at > start + 1 and lines[insert_at - 1].strip() == "":
        insert_at -= 1
    return "\n".join(lines[:insert_at] + [entry] + lines[insert_at:]) + "\n"


def last_history_kind(text: str) -> str | None:
    """Return 'blocked', 'resumed', or 'cancelled' from the last bullet in ## Status history."""
    hist = get_section_lines(text, "Status history")
    if not hist:
        return None
    for line in reversed(hist):
        s = line.strip()
        if "— resumed:**" in s:
            return "resumed"
        if "— blocked:**" in s:
            return "blocked"
        if "— cancelled:**" in s:
            return "cancelled"
    return None


@dataclass
class StateContext:
    """What every status transition needs about the contract it changes."""

    root: Path
    apply: bool
    path: Path
    rel: str
    kind: str
    text: str
    current: str
    item_id: str
    approved_commit: str | None
    blocked_reason: str | None
    return_to: str | None
    reason: str
    target_return_to: str

    def result(self, to_status: str, **fields: Any) -> dict[str, Any]:
        """Common result of a transition; `fields` override the defaults (`changed`, commits, index)."""
        base: dict[str, Any] = {
            "applied": self.apply,
            "changed": True,
            "artifact": self.rel,
            "from_status": self.current,
            "to_status": to_status,
            "approved_commit": None,
            "approval_commit": None,
            "c1_created": False,
            "index_updated": False,
        }
        return make_payload("state", **{**base, **fields})

    def unchanged(self) -> dict[str, Any]:
        return self.result(self.current, changed=False, approved_commit=self.approved_commit)

    def write(self, new_text: str) -> bool:
        """Write the contract (with `--apply`) and refresh the generated index; returns whether it changed."""
        if not self.apply:
            return False
        self.path.write_text(new_text, encoding="utf-8")
        if self.kind == "spec":
            return sync_index(self.root, apply=True)[1]
        return False


def verified_approval(ctx: StateContext) -> None:
    """An approved contract must carry an intact Approved commit."""
    if not ctx.approved_commit:
        raise SdlcError(f"{ctx.rel} has Status 'approved' but is missing 'Approved commit'.")
    ok, _, err_msg = check_post_approval_integrity(ctx.root, ctx.path, ctx.approved_commit, ctx.text)
    if not ok:
        raise SdlcError(err_msg or "Approved contract integrity check failed.")


def transition_resume(ctx: StateContext) -> dict[str, Any]:
    if ctx.current != "blocked":
        if ctx.current != "cancelled" and last_history_kind(ctx.text) == "resumed":
            return ctx.unchanged()
        raise SdlcError(f"Cannot resume {ctx.rel}: current Status is '{ctx.current}', not 'blocked'.")

    # Restore approved only while the contract body still matches its Approved commit.
    intact = bool(ctx.approved_commit) and check_post_approval_integrity(ctx.root, ctx.path, ctx.approved_commit or "", ctx.text)[0]
    to_status = "approved" if intact else PRE_APPROVAL_DEFAULT[ctx.kind]
    restored_commit = ctx.approved_commit if intact else None
    return_stage = ctx.return_to or ctx.kind
    updated = update_artifact_header(ctx.text, new_status=to_status, approved_commit=restored_commit, blocked_line=None)
    updated = append_status_history(
        updated,
        f"- **{datetime.date.today().isoformat()} — resumed:** blocker cleared; restored status {to_status}; return to {return_stage}",
    )
    return ctx.result(to_status, return_to=return_stage, approved_commit=restored_commit, index_updated=ctx.write(updated))


def transition_blocked(ctx: StateContext) -> dict[str, Any]:
    if ctx.current == "blocked":
        if ctx.reason and ctx.reason != (ctx.blocked_reason or ""):
            raise SdlcError(
                f"{ctx.rel} is already blocked with reason '{ctx.blocked_reason}'; resume before changing block metadata."
            )
        if ctx.target_return_to and ctx.target_return_to != (ctx.return_to or ""):
            raise SdlcError(
                f"{ctx.rel} is already blocked with Return to '{ctx.return_to}'; resume before changing block metadata."
            )
        return ctx.unchanged()
    if not ctx.reason:
        raise SdlcError("Transitioning to 'blocked' requires --reason <text>.")
    if ctx.target_return_to not in RETURN_STAGES:
        raise SdlcError(f"Transitioning to 'blocked' requires --return-to in {sorted(RETURN_STAGES)}.")
    was_approved = ctx.current == "approved"
    updated = update_artifact_header(
        ctx.text,
        new_status="blocked",
        keep_approved_commit=was_approved,
        blocked_line=f"**{BLOCKED_HEADER}:** {ctx.reason} · **{RETURN_TO_HEADER}:** {ctx.target_return_to}",
    )
    updated = append_status_history(
        updated,
        f"- **{datetime.date.today().isoformat()} — blocked:** {ctx.reason} · **Return to:** {ctx.target_return_to}",
    )
    return ctx.result(
        "blocked",
        reason=ctx.reason,
        return_to=ctx.target_return_to,
        approved_commit=ctx.approved_commit if was_approved else None,
        index_updated=ctx.write(updated),
    )


def transition_cancelled(ctx: StateContext) -> dict[str, Any]:
    if ctx.current == "cancelled":
        return ctx.unchanged()
    if not ctx.reason:
        raise SdlcError("Transitioning to 'cancelled' requires --reason <text>.")
    updated = update_artifact_header(ctx.text, new_status="cancelled", approved_commit=None, blocked_line=None)
    updated = append_status_history(updated, f"- **{datetime.date.today().isoformat()} — cancelled:** {ctx.reason}")
    return ctx.result("cancelled", reason=ctx.reason, index_updated=ctx.write(updated))


def transition_pre_approval(ctx: StateContext, requested: str) -> dict[str, Any]:
    """Back to `proposed` / `decision pending` (spec) or `open` (an approved bug)."""
    reverting_bug = requested == "open" and ctx.kind == "bug" and ctx.current == "approved"
    spec_move = requested in ("proposed", "decision pending") and ctx.kind == "spec" and ctx.current in ("proposed", "decision pending", "approved")
    if not (reverting_bug or spec_move):
        raise SdlcError(f"Invalid transition for {ctx.kind}: '{ctx.current}' -> '{requested}'.")
    updated = update_artifact_header(ctx.text, new_status=requested, approved_commit=None, blocked_line=None)
    return ctx.result(requested, index_updated=ctx.write(updated))


def commit_paths(root: Path, paths: list[str], message: str, what: str) -> str:
    """Stage and commit only these paths locally; returns the new short SHA."""
    git_output(run_git(root, ["add", "--", *paths]), f"stage {', '.join(paths)} for {what}")
    git_output(run_git(root, ["commit", "--only", "-m", message, "--", *paths]), f"commit {what} for {paths[0]}")
    return short_head(root)


def approval_snapshot(root: Path, paths: list[str]) -> Callable[[], None]:
    """Record HEAD and the content and staged entry of these paths; the returned call puts them back."""
    head = git_output(run_git(root, ["rev-parse", "HEAD"]), "read HEAD")
    contents: dict[str, bytes | None] = {}
    entries: dict[str, str] = {}
    for rel in paths:
        path = ensure_within_root(root, root / rel)
        contents[rel] = path.read_bytes() if path.is_file() else None
        listed = git_output(run_git(root, ["ls-files", "--stage", "--full-name", "--", rel]), f"read the staged {rel}")
        if listed:
            info, _, full_name = listed.partition("\t")
            mode, sha, stage = info.split()
            if stage != "0":
                raise SdlcError(f"{rel} has a merge conflict. Resolve it first.")
            entries[rel] = f"{mode},{sha},{full_name}"

    def restore() -> None:
        for rel, data in contents.items():
            if data is None:
                (root / rel).unlink(missing_ok=True)
            else:
                (root / rel).write_bytes(data)
        current = git_output(run_git(root, ["rev-parse", "HEAD"]), "read HEAD")
        if current != head:  # undo the C1 of this run; the old value guards against moving anything else
            git_output(run_git(root, ["update-ref", "HEAD", head, current]), "undo the C1 commit")
        for rel in paths:
            args = ["--add", "--cacheinfo", entries[rel]] if rel in entries else ["--force-remove", "--", rel]
            git_output(run_git(root, ["update-index", *args]), f"restore the staged {rel}")

    return restore


def origin_item(ctx: StateContext) -> tuple[str, str] | None:
    """(front, item) of the backlog item this spec or bug came from, read from its Origin link."""
    if ctx.kind == "spec":
        text = "\n".join(get_section_lines(ctx.text, "Origin") or [])
    elif ctx.kind == "bug":
        text = parse_header_fields(ctx.text)[1].get(ORIGIN_HEADER, "")
    else:
        return None
    match = ORIGIN_ITEM_RE.search(text)
    return (match.group(1), match.group(2)) if match else None


def pending_item_front(ctx: StateContext) -> str | None:
    """The front file to commit with C1: its only change against HEAD is this item's `ID` line."""
    origin = origin_item(ctx)
    if not origin:
        return None
    front, name = origin
    rel = front_rel(front)
    if not git_output(run_git(ctx.root, ["status", "--porcelain", "--", rel]), f"check git status for {rel}"):
        return None
    refusal = SdlcError(
        f"Cannot approve {ctx.rel}: {rel} has uncommitted changes other than the ID line of item '{name}'. "
        "Commit or undo them first."
    )
    text = read_front(front_path(ctx.root, front))
    committed = git_file_at(ctx.root, "HEAD", rel)
    item = find_front_item(text, name) if text is not None else None
    if text is None or committed is None or not item or not item["id"] or not folder_matches_id(ctx.item_id, item["id"]):
        raise refusal
    lines = text.splitlines(keepends=True)
    del lines[item["id_line"]]
    # Git output comes with universal newlines, so the comparison ignores line endings.
    if "".join(lines).splitlines() != committed.splitlines():
        raise refusal
    return rel


def transition_approved(ctx: StateContext) -> dict[str, Any]:
    allowed_from = {"proposed", "decision pending"} if ctx.kind == "spec" else {"open"}
    if ctx.current not in allowed_from:
        raise SdlcError(
            f"Cannot transition {ctx.rel} from '{ctx.current}' to 'approved'. Allowed from: {sorted(allowed_from)}."
        )
    # Readiness gates come before any write or Git commit.
    if ctx.kind == "spec" and has_section(ctx.text, "Open items"):
        raise SdlcError(f"Cannot approve {ctx.rel}: '## Open items' section is still present.")
    if ctx.kind == "bug" and not bug_open_decisions_is_none(ctx.text):
        raise SdlcError(f"Cannot approve {ctx.rel}: '## Open decisions' must be 'None'.")
    if not in_round(ctx.path.parent):
        findings = rule_findings(ctx.root, ctx.path, ctx.kind)
        if ctx.kind == "spec":
            for poc in poc_files(ctx.root, ctx.path.parent):
                findings += rule_findings(ctx.root, poc, "poc")
        if findings:
            raise FindingsError(findings, f"Cannot approve {ctx.rel}: it breaks the artifact format.")
    ensure_git_repo(ctx.root)

    # C1 is reused when the artifact is already cleanly committed.
    dirty = git_output(run_git(ctx.root, ["status", "--porcelain", "--", ctx.rel]), f"check git status for {ctx.rel}")
    tracked = run_git(ctx.root, ["log", "-n", "1", "--format=%h", "--", ctx.rel])
    existing_c1 = tracked.stdout.strip() if tracked.returncode == 0 else ""
    front = pending_item_front(ctx)
    needs_c1 = bool(dirty) or not existing_c1 or bool(front)
    if not ctx.apply:
        return ctx.result("approved", approved_commit=None if needs_c1 else existing_c1, c1_created=needs_c1)

    c1_paths = [ctx.rel, front] if front else [ctx.rel]
    restore = approval_snapshot(ctx.root, c1_paths + ([INDEX_FILE] if ctx.kind == "spec" else []))
    try:
        c1_sha = commit_paths(ctx.root, c1_paths, f"docs({ctx.item_id}): finalize {ctx.path.name}", "C1") if needs_c1 else existing_c1

        # C2: the approved header and, for a spec, the regenerated index travel in the same commit.
        ctx.path.write_text(update_artifact_header(ctx.text, new_status="approved", approved_commit=c1_sha, blocked_line=None), encoding="utf-8")
        paths = [ctx.rel]
        if ctx.kind == "spec":
            index_path, _ = sync_index(ctx.root, apply=True)
            index_rel = index_path.relative_to(ctx.root).as_posix()
            if run_git(ctx.root, ["status", "--porcelain", "--", index_rel]).stdout.strip():
                paths.append(index_rel)
        c2_sha = commit_paths(ctx.root, paths, f"docs({ctx.item_id}): approve {ctx.path.name}", "C2")
    except (SdlcError, OSError) as exc:  # a refused approval changes nothing
        restore()
        raise SdlcError(str(exc)) from exc
    return ctx.result("approved", approved_commit=c1_sha, approval_commit=c2_sha, c1_created=needs_c1, index_updated=len(paths) > 1)


def cmd_state(args: argparse.Namespace) -> dict[str, Any]:
    root = resolve_root(args.root)
    artifact_path, kind = resolve_contract_file(root, args.target)
    rel_posix = artifact_path.relative_to(root).as_posix()
    requested = args.status.strip()

    valid_targets = set(CONTRACT_STATUSES[kind]) | {"resume"}
    if requested not in valid_targets:
        raise SdlcError(f"Invalid target status '{requested}' for {kind}. Allowed: {', '.join(sorted(valid_targets))}.")

    text = artifact_path.read_text(encoding="utf-8")
    _, fields = parse_header_fields(text)
    current = fields.get("Status", "").strip()
    if current not in CONTRACT_STATUSES[kind]:
        raise SdlcError(f"Current Status '{current}' in {rel_posix} is invalid; fix headers first.")
    for req_key in REQUIRED_HEADERS[kind]:
        if not fields.get(req_key, "").strip():
            raise SdlcError(f"Missing required header '{req_key}' in {rel_posix}.")

    ctx = StateContext(
        root=root,
        apply=bool(args.apply),
        path=artifact_path,
        rel=rel_posix,
        kind=kind,
        text=text,
        current=current,
        item_id=fields.get("ID", artifact_path.parent.name).strip() or artifact_path.parent.name,
        approved_commit=fields.get(APPROVED_COMMIT_HEADER, "").strip() or None,
        blocked_reason=fields.get(BLOCKED_HEADER, "").strip() or None,
        return_to=fields.get(RETURN_TO_HEADER, "").strip() or None,
        reason=(args.reason or "").strip(),
        target_return_to=(args.return_to or "").strip(),
    )

    if requested == "resume":
        return transition_resume(ctx)
    if current == "cancelled" and requested != "cancelled":
        raise SdlcError(f"Cannot transition {rel_posix} from 'cancelled' to '{requested}'.")
    if current == requested and requested not in ("blocked", "cancelled"):
        if requested == "approved":
            verified_approval(ctx)
        return ctx.unchanged()
    if requested == "blocked":
        return transition_blocked(ctx)
    if requested == "cancelled":
        return transition_cancelled(ctx)
    if requested == "approved":
        return transition_approved(ctx)
    return transition_pre_approval(ctx, requested)


def drop_section(text: str, heading: str) -> str:
    """Remove every section with this heading (code-fence aware), keeping everything else."""
    lines = text.splitlines()
    dropped = {i for name, start, end in section_spans(lines) if name == heading for i in range(start, end)}
    return "\n".join(line for i, line in enumerate(lines) if i not in dropped) + "\n"


def render_new_execution(item_id: str, *, change: bool = False, base_commit: str | None = None) -> str:
    """Render execution.md from the template; the ## Instruction section is change-only."""
    text = read_template("execution.md").replace(TEMPLATE_ID, item_id)
    text = text.replace(TEMPLATE_MODE_STATUS, "**Mode:** direct · **Status:** PENDING")
    # The example rows give way to "None": Code and `evidence` add the real ones.
    text = re.sub(r"(?m)^(- \*\*(?:Delivery commits|Changed files):\*\*)\n  - .*$", r"\1 None", text)
    text = re.sub(r"(?m)^(- \*\*(?:Covered|Pending):\*\*) .*$", r"\1 None", text)
    text = re.sub(r"(?m)^\| <ID> \|.*\n", "", text)
    if not change:
        return drop_section(text, "Instruction")
    text = text.replace(
        f"- **Approved commit:** {TEMPLATE_APPROVED_COMMIT}",
        "- **Approved commit:** none",
    )
    if base_commit:
        text = text.replace(
            f"- **Base commit:** {TEMPLATE_BASE_COMMIT}",
            f"- **Base commit:** {base_commit}",
        )
    return text


def bullet_block(ref_lines: list[str], label: str) -> list[str]:
    """Stripped lines under the `- **<label>:**` bullet, up to the next `- **` bullet."""
    block: list[str] = []
    inside = False
    for line in ref_lines:
        stripped = line.strip()
        if stripped.startswith("- **"):
            inside = stripped.startswith(f"- **{label}:**")
            continue
        if inside:
            block.append(stripped)
    return block


def parse_existing_references(text: str) -> tuple[str | None, list[str]]:
    """Extract existing Base commit SHA and preserved Delivery commits lines from ## References."""
    ref_lines = get_section_lines(text, "References")
    if ref_lines is None:
        return None, []

    existing_base: str | None = None
    for line in ref_lines:
        stripped = line.strip()
        if stripped.startswith("- **Base commit:**"):
            val = stripped[len("- **Base commit:**") :].strip()
            if val and not val.startswith("<") and SHA_RE.match(val):
                existing_base = val

    preserved = [
        f"  {line}"
        for line in bullet_block(ref_lines, "Delivery commits")
        if line.startswith("- ")
        and "<ID>" not in line
        and "<short-sha" not in line
        and line.lower() not in ("- none", "- none.")
    ]
    return existing_base, preserved


def update_references_section(
    text: str,
    *,
    approved_commit: str,
    base_commit: str,
    delivery_lines: list[str],
    changed_files: list[str],
) -> str:
    """Replace only the body of ## References in execution.md, preserving all other sections."""
    lines = text.splitlines()
    span = find_section(lines, "References")
    if span is None:
        raise SdlcError("execution.md is missing required '## References' section.")
    ref_start, ref_end = span

    new_ref_body: list[str] = [
        "",
        f"- **Approved commit:** {approved_commit}",
        f"- **Base commit:** {base_commit}",
    ]
    if delivery_lines:
        new_ref_body.append("- **Delivery commits:**")
        new_ref_body.extend(delivery_lines)
    else:
        new_ref_body.append("- **Delivery commits:** None")

    if changed_files:
        new_ref_body.append("- **Changed files:**")
        for path_str in changed_files:
            new_ref_body.append(f"  - `{path_str}`")
    else:
        new_ref_body.append("- **Changed files:** None")

    if ref_end < len(lines):
        new_ref_body.append("")

    updated = lines[: ref_start + 1] + new_ref_body + lines[ref_end:]
    return "\n".join(updated) + "\n"


def sha_already_recorded(sha: str, recorded_shas: list[str]) -> bool:
    low = sha.lower()
    for existing in recorded_shas:
        ex_low = existing.lower()
        if low == ex_low or low.startswith(ex_low) or ex_low.startswith(low):
            return True
    return False


def parse_existing_changed_files(text: str) -> list[str]:
    block = bullet_block(get_section_lines(text, "References") or [], "Changed files")
    matches = (re.match(r"^- `([^`]+)`$", line) for line in block)
    return [m.group(1) for m in matches if m and m.group(1) != "<relative/path>"]


def locate_upstream_contract(folder: Path, flow_kind: str, root: Path) -> Path | None:
    names = ("plan.md", "spec.md") if flow_kind == "feature" else ("bug.md",)
    for fname in names:
        if present(folder / fname):
            return ensure_within_root(root, folder / fname)
    return None


def cmd_evidence(args: argparse.Namespace) -> dict[str, Any]:
    root = resolve_root(args.root)
    resolved = resolve_target_path(root, args.target)
    folder, flow_kind = infer_workflow_folder(root, resolved)

    execution_path = ensure_within_root(root, folder / "execution.md")
    if execution_path.exists() and not execution_path.is_file():
        raise SdlcError(f"Invalid execution.md path: {execution_path.relative_to(root)}")
    execution_exists = execution_path.is_file()
    existing_text = execution_path.read_text(encoding="utf-8") if execution_exists else None
    rounds = round_entries(existing_text) if existing_text is not None and flow_kind != "change" else []
    round_mode = bool(rounds)

    upstream_path = locate_upstream_contract(folder, flow_kind, root) if flow_kind != "change" else None
    approved_commit = "none"
    up_fields: dict[str, str] = {}
    if flow_kind == "change":
        if not execution_exists:
            raise SdlcError(f"No execution.md found in change record: {folder.relative_to(root)}")
    elif upstream_path is None or not upstream_path.is_file():
        raise SdlcError(
            f"No approved upstream contract (spec.md, plan.md, or bug.md) found in: {folder.relative_to(root)}"
        )
    else:
        upstream_text = upstream_path.read_text(encoding="utf-8")
        _, up_fields = parse_header_fields(upstream_text)
        up_status = up_fields.get("Status", "").strip()
        header_commit = up_fields.get(APPROVED_COMMIT_HEADER, "").strip()
        if round_mode:
            if up_status == "approved" and SHA_RE.match(header_commit):
                approved_commit = header_commit
        else:
            if up_status != "approved" or not header_commit or not SHA_RE.match(header_commit):
                raise SdlcError(
                    f"Upstream contract '{upstream_path.relative_to(root).as_posix()}' must be 'approved' "
                    f"with a valid Approved commit (found Status='{up_status}', Approved commit='{header_commit}')."
                )
            approved_commit = header_commit

    ensure_git_repo(root)

    if approved_commit != "none":
        verify_app = run_git(root, ["rev-parse", "--verify", f"{approved_commit}^{{commit}}"])
        if verify_app.returncode != 0:
            raise SdlcError(f"Approved commit '{approved_commit}' not found in Git.")

    existing_base, preserved_delivery_lines = (
        parse_existing_references(existing_text) if existing_text is not None else (None, [])
    )

    def resolve_sha(raw: str, label: str) -> str:
        if not SHA_RE.match(raw):
            raise SdlcError(f"Invalid {label} commit SHA: '{raw}'.")
        verified = run_git(root, ["rev-parse", "--short", f"{raw}^{{commit}}"])
        if verified.returncode != 0:
            raise SdlcError(f"{label} commit '{raw}' not found in Git.")
        return verified.stdout.strip()

    # Base commit of the evidence window (a round starts at its own Base commit).
    round_base: str | None = None
    if round_mode:
        match = next((BASE_COMMIT_LINE_RE.search(ln) for ln in rounds[-1][1] if BASE_COMMIT_LINE_RE.search(ln)), None)
        if match is None:
            raise SdlcError(f"Round {rounds[-1][0]} in execution.md has no '**Base commit:**' line.")
        round_base = resolve_sha(match.group(1), "Round Base")

    if args.base:
        base_commit = resolve_sha(args.base.strip(), "Base")
    elif round_base:
        base_commit = round_base
    elif existing_base:
        v_base = run_git(root, ["rev-parse", "--verify", f"{existing_base}^{{commit}}"])
        if v_base.returncode != 0:
            raise SdlcError(f"Recorded Base commit '{existing_base}' in execution.md not found in Git.")
        base_commit = existing_base
    elif upstream_path is not None:
        up_rel = upstream_path.relative_to(root).as_posix()
        up_log = run_git(root, ["log", "-n", "1", "--format=%h", "--", up_rel])
        base_commit = up_log.stdout.strip() if up_log.returncode == 0 and up_log.stdout.strip() else approved_commit
    else:
        raise SdlcError("No Base commit recorded in execution.md; pass --base <sha>.")

    # Collect delivery commits from base_commit..HEAD
    log_proc = run_git(root, ["log", "--reverse", "--format=%h%x1f%s", f"{base_commit}..HEAD"])
    if log_proc.returncode != 0:
        raise SdlcError(f"Failed to list Git delivery commits: {log_proc.stderr.strip()}")

    delivery_commits: list[dict[str, str]] = []
    for raw_line in log_proc.stdout.splitlines():
        if not raw_line.strip():
            continue
        parts = raw_line.split("\x1f", 1)
        sha = parts[0].strip()
        subject = parts[1].strip() if len(parts) > 1 else ""
        if sha:
            delivery_commits.append({"sha": sha, "subject": subject})

    # Collect changed files from base_commit..HEAD
    diff_proc = run_git(root, ["diff", "--name-only", f"{base_commit}..HEAD"])
    if diff_proc.returncode != 0:
        raise SdlcError(f"Failed to list Git changed files: {diff_proc.stderr.strip()}")
    changed_files = sorted({ln.strip() for ln in diff_proc.stdout.splitlines() if ln.strip()})
    if round_mode and existing_text is not None:
        # A round adds to the item's earlier evidence instead of replacing it.
        changed_files = sorted(set(changed_files) | set(parse_existing_changed_files(existing_text)))

    # Strictly append-preserve existing delivery commit lines and append any new Git commits
    recorded_shas: list[str] = []
    for line in preserved_delivery_lines:
        recorded_shas.extend(re.findall(r"\b[0-9a-fA-F]{7,40}\b", line))

    merged_delivery_lines = list(preserved_delivery_lines)
    for commit in delivery_commits:
        if not sha_already_recorded(commit["sha"], recorded_shas):
            merged_delivery_lines.append(f"  - {commit['sha']}: {commit['subject']}")
            recorded_shas.append(commit["sha"])

    item_id = up_fields.get("ID", folder.name).strip() or folder.name
    base_doc = existing_text if existing_text is not None else render_new_execution(item_id)
    updated_text = update_references_section(
        base_doc,
        approved_commit=approved_commit,
        base_commit=existing_base if (round_mode and existing_base) else base_commit,
        delivery_lines=merged_delivery_lines,
        changed_files=changed_files,
    )

    changed = existing_text != updated_text
    if args.apply and changed:
        execution_path.write_text(updated_text, encoding="utf-8")

    return {
        "schema_version": SCHEMA_VERSION,
        "ok": True,
        "command": "evidence",
        "applied": bool(args.apply),
        "changed": changed,
        "created": not execution_exists,
        "target": folder.relative_to(root).as_posix(),
        "execution_path": execution_path.relative_to(root).as_posix(),
        "upstream_contract": upstream_path.relative_to(root).as_posix() if upstream_path else None,
        "approved_commit": approved_commit,
        "base_commit": base_commit,
        "round": rounds[-1][0] if round_mode else None,
        "delivery_commits": delivery_commits,
        "changed_files": changed_files,
    }


def validate_ref_name(raw: str) -> str:
    """Allowlist for branch and ref names before they reach a Git argument list."""
    if not REF_NAME_RE.match(raw) or ".." in raw or raw.endswith(("/", ".lock", ".")):
        raise SdlcError(f"Unsafe branch or ref name: '{raw}'.")
    return raw


def git_commit_sha(root: Path, ref: str) -> str | None:
    proc = run_git(root, ["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"])
    sha = proc.stdout.strip()
    return sha if proc.returncode == 0 and sha else None


def git_file_at(root: Path, ref: str, rel_posix: str) -> str | None:
    proc = run_git(root, ["show", f"{ref}:{rel_posix}"])
    return proc.stdout if proc.returncode == 0 else None


def highest_round_in(text: str | None) -> int:
    if text is None:
        return 0
    entries = round_entries(text)
    return max([1] + [number for number, _ in entries])


def item_branch_name(folder: Path) -> str:
    """Branch of the item itself (round 1): the one recorded in its `Branch` header, else the usual pattern."""
    kind = KINDS_BY_SUBDIR.get(folder.parent.name, KINDS["spec"])
    header_file = folder / kind.artifact
    if header_file.is_file():
        _, fields = parse_header_fields(header_file.read_text(encoding="utf-8"))
        recorded = fields.get("Branch", "").strip().strip("`").strip()
        if recorded and not recorded.startswith("<"):
            return validate_ref_name(recorded)
    return validate_ref_name(f"{kind.branch_prefix}/{folder.name}")


def entry_round(root: Path, refs: list[str], exec_rel: str) -> int:
    """Highest `## Round` number in the item's execution.md on the given refs (1 when there is none)."""
    return max([1] + [highest_round_in(git_file_at(root, ref, exec_rel)) for ref in refs])


def round_situation(root: Path, raw_target: str, base: str | None, branch_name: str | None) -> dict[str, Any]:
    """Read-only consultation of the item's branches (only `git fetch origin` touches Git state)."""
    base_branch = resolve_base_branch(read_project_context(root), base)
    folder, _ = infer_workflow_folder(root, resolve_target_path(root, raw_target))
    if folder.parent.name not in ITEM_DIRS:
        raise SdlcError(f"'{raw_target}' is not an item folder under .sdlc/specs, .sdlc/bugs, or .sdlc/changes.")
    ref = raw_target if ITEM_ID_RE.match(raw_target) and folder_matches_id(folder.name, raw_target) else folder.name
    folder_rel = folder.relative_to(root).as_posix()

    ensure_git_repo(root)
    git_output(run_git(root, ["fetch", "origin"]), "refresh origin")
    base_ref = f"origin/{base_branch}"
    if git_commit_sha(root, f"refs/remotes/{base_ref}") is None:
        raise SdlcError(f"Integration branch not found: {base_ref}")

    # The branch holding the latest round: the highest change/<ID>-r<N> (local or origin), else the item's own branch.
    last_round, last_branch = 1, item_branch_name(folder)
    round_re = re.compile(rf"^change/{re.escape(ref)}-r(\d+)$")
    listing = run_git(
        root, ["for-each-ref", "--format=%(refname)", "refs/heads/change/", "refs/remotes/origin/change/"]
    )
    for line in listing.stdout.splitlines():
        name = re.sub(r"^refs/(?:heads|remotes/origin)/", "", line.strip())
        match = round_re.match(name)
        if match and int(match.group(1)) > last_round:
            last_round, last_branch = int(match.group(1)), name

    if branch_name:
        last_branch = validate_ref_name(branch_name.strip())

    exec_rel = f"{folder_rel}/execution.md"
    last_refs = [r for r in (last_branch, f"origin/{last_branch}") if git_file_at(root, r, exec_rel) is not None]
    new_round = entry_round(root, [base_ref], exec_rel) + 1
    return {
        "item": folder_rel,
        "id": ref,
        "base_branch": base_branch,
        "base_ref": base_ref,
        "on_base": git_file_at(root, base_ref, folder_rel) is not None,
        "last_branch": last_branch,
        "continue": {"branch": last_branch, "next_round": entry_round(root, last_refs, exec_rel) + 1},
        "new_branch": {"name": last_branch if branch_name else f"change/{ref}-r{new_round}", "start_point": base_ref, "next_round": new_round},
    }


def merge_or_abort(root: Path, ref: str) -> bool:
    """Merge `ref` into the current branch; on a conflict abort and report False (never rebases)."""
    if run_git(root, ["merge", "--no-edit", ref]).returncode == 0:
        return True
    run_git(root, ["merge", "--abort"])
    return False


def apply_continue(root: Path, situation: dict[str, Any]) -> dict[str, Any]:
    """Check out the item's last-round branch (the local one when it exists) and bring it up to date."""
    name = validate_ref_name(situation["continue"]["branch"])
    git_output(run_git(root, ["checkout", name]), f"check out '{name}'")
    sources = [validate_ref_name(situation["base_ref"])]
    if git_commit_sha(root, f"refs/remotes/origin/{name}"):
        sources.insert(0, f"origin/{name}")
    result: dict[str, Any] = {"branch": name, "action": "continue", "updated": True}
    for source in sources:
        if not merge_or_abort(root, source):
            result["updated"] = False
            result["warnings"] = [
                {"code": "MERGE_CONFLICT", "message": f"Merging {source} into '{name}' conflicts; aborted."}
            ]
            break
    return result


def apply_new(root: Path, situation: dict[str, Any]) -> dict[str, Any]:
    new = situation["new_branch"]
    if not situation["on_base"]:
        raise SdlcError(f"The item's folder is not on {new['start_point']}: use 'continue'.")
    name = validate_ref_name(new["name"])
    start_point = validate_ref_name(new["start_point"])
    git_output(run_git(root, ["checkout", "--no-track", "-b", name, start_point]), f"create branch '{name}'")
    return {"branch": name, "action": "new", "start_point": start_point, "updated": True}


PENDING_ROUND_RE = re.compile(rf"^{PENDING_ROUND_PREFIX}\d+\s*$")


def mark_pending_round(review_path: Path, number: int) -> None:
    """Put the single `Pending round: N` line at the top; a `complete` review becomes `open`."""
    lines = review_path.read_text(encoding="utf-8").splitlines()
    while lines and (PENDING_ROUND_RE.match(lines[0]) or not lines[0].strip()):
        lines.pop(0)
    in_header = True
    for idx, line in enumerate(lines):
        if line.startswith("## "):
            in_header = False
        if in_header and "**Status:** complete" in line:
            lines[idx] = STATUS_SUB_RE.sub(r"\g<1>open\g<3>", line, count=1)
            break
    review_path.write_text("\n".join([f"{PENDING_ROUND_PREFIX}{number}", ""] + lines) + "\n", encoding="utf-8")


def cmd_round(args: argparse.Namespace) -> dict[str, Any]:
    root = resolve_root(args.root)
    require_project_files(root)
    choice = args.branch
    if choice is None and args.apply:
        raise SdlcError("'--apply' needs '--branch continue|new'.")
    situation = round_situation(root, args.target, args.base, args.branch_name)
    payload = make_payload("round", applied=False, choice=choice, **situation)
    if choice is None or not args.apply:
        return payload

    # Only a merge needs a clean tree; a new branch carries the user's changes along, and Git refuses when it cannot.
    if choice == "continue" and git_output(run_git(root, ["status", "--porcelain"]), "read git status"):
        raise SdlcError("Working tree is dirty. Commit or stash changes before running 'sdlc round --branch continue --apply'.")

    result = apply_continue(root, situation) if choice == "continue" else apply_new(root, situation)
    payload["applied"] = True
    payload["updated"] = result["updated"]
    payload["pending_round"] = None
    review_path = ensure_within_root(root, root / situation["item"] / "review.md")
    if result["updated"] and review_path.is_file():
        number = situation["continue" if choice == "continue" else "new_branch"]["next_round"]
        mark_pending_round(review_path, number)
        payload["pending_round"] = number
    payload["result"] = result
    payload["warnings"] = result.get("warnings", [])
    return payload


def archive_source(root: Path, kind: str, raw: str) -> tuple[str, str]:
    """(path to remove, ID that names the tag) of one item folder or front file."""
    if kind == "backlog":
        if not FRONT_NAME_RE.match(raw) or not present(root / front_rel(raw)):
            refuse_archived_target(root, front_rel(raw) if FRONT_NAME_RE.match(raw) else raw)
            raise SdlcError(f"Unknown front '{raw}': no {front_rel(raw)}.")
        rel, item_id = front_rel(raw), raw
    else:
        validate_item_id(raw)
        item_kind = KINDS[kind]
        folders = item_dirs_in(root, item_kind.subdir)
        matches = [f for f in folders if f.name == raw] or [f for f in folders if folder_matches_id(f.name, raw)]
        if not matches:
            refuse_archived_target(root, raw)
            raise SdlcError(f"No {kind} matches ID '{raw}'.")
        if len(matches) > 1:
            names = ", ".join(f.name for f in matches)
            raise SdlcError(f"ID '{raw}' matches more than one {kind} folder: {names}.")
        rel = f".sdlc/{item_kind.subdir}/{matches[0].name}"
        numbered = FOLDER_NNN_RE.match(raw)
        item_id = numbered.group(1) if numbered else raw
    path = root / rel
    if path.is_symlink() or ensure_within_root(root, path) != path:
        raise SdlcError(f"{rel} is a symlink or is reached through one; it is not archived.")
    return rel, item_id


def undelivered_reason(root: Path, base_branch: str, kind: str, rel: str) -> str | None:
    """Why the backlog rule does not count this item, or every item of this front, as delivered."""
    if kind != "backlog":
        if review_passed(root, f"origin/{base_branch}", rel):
            return None
        return f"{rel} is not delivered: no review.md with 'Result: pass' on origin/{base_branch}."
    front = Path(rel).stem
    require_valid_fronts(root, [front])
    items = front_views(root, base_branch, [front])[0]
    pending = [item["name"] for item in items if item["state"] != ITEM_DELIVERED]
    if items and not pending:
        return None
    detail = ", ".join(pending) if pending else "it has no items"
    return f"Front '{front}' is not delivered: {detail}."


def without_row(text: str, link: str) -> str:
    return "".join(line for line in text.splitlines(keepends=True) if link not in line)


def cmd_archive(args: argparse.Namespace) -> dict[str, Any]:
    """Tag the commit that holds an item and remove it in one local commit; nothing is pushed."""
    root = resolve_root(args.root)
    base_branch = resolve_base_branch(read_project_context(root), args.base)
    ensure_git_repo(root)
    kind = args.type
    rel, item_id = archive_source(root, kind, args.target.strip())
    tag = validate_ref_name(f"{ARCHIVE_TAGS}{kind}/{item_id}")
    if git_commit_sha(root, f"refs/tags/{tag}") is not None:
        previous = f"{ARCHIVE_PREVIOUS_TAGS}{kind}/{item_id}"
        raise SdlcError(
            f"Tag '{tag}' already exists: this ID was archived before, and the tag is its only record. "
            f"To archive again, first move the old tag out of the namespace (on origin too, if it was pushed): "
            f"git tag {previous} refs/tags/{tag} && git tag -d {tag}"
        )
    changes = ["status", "--porcelain", "--untracked-files=all", "--ignored", "--", rel]
    if git_output(run_git(root, changes), f"check git status for {rel}"):
        raise SdlcError(f"{rel} has uncommitted, untracked, or ignored files. Commit or remove them first.")
    if not git_output(run_git(root, ["ls-files", "--", rel]), f"list {rel}"):
        raise SdlcError(f"{rel} has no committed file; there is nothing to archive.")
    reason = undelivered_reason(root, base_branch, kind, rel)
    if reason and not args.undelivered:
        raise SdlcError(f"{reason} Ask the user; pass --undelivered only on their yes.")

    index_path = ensure_within_root(root, root / INDEX_FILE)
    link = f"](specs/{rel.rsplit('/', 1)[-1]}/spec.md)"
    index_text = index_path.read_bytes().decode("utf-8") if kind == "spec" and index_path.is_file() else ""
    committed = (git_file_at(root, "HEAD", f"./{INDEX_FILE}") or "") if kind == "spec" else ""
    commit: str | None = None
    if args.apply:
        head = git_output(run_git(root, ["rev-parse", "HEAD"]), "read HEAD")
        restore_index = approval_snapshot(root, [INDEX_FILE] if kind == "spec" else [])
        git_output(run_git(root, ["tag", "--no-sign", tag, head]), f"create tag {tag}")
        try:
            git_output(run_git(root, ["rm", "-r", "-q", "--", rel]), f"remove {rel}")
            paths = [rel]
            if link in committed:  # only this row: other uncommitted rows stay out of the commit
                index_path.write_text(without_row(committed, link), encoding="utf-8")
                git_output(run_git(root, ["add", "--", INDEX_FILE]), f"stage {INDEX_FILE}")
                paths.append(INDEX_FILE)
            message = f"docs({item_id}): archive {kind}"
            git_output(run_git(root, ["commit", "--only", "-m", message, "--", *paths]), f"commit the removal of {rel}")
        except (SdlcError, OSError) as exc:  # a refused archive changes nothing
            run_git(root, ["checkout", head, "--", rel])
            errors = [str(exc)]
            try:
                restore_index()
            except (SdlcError, OSError) as undo:  # e.g. a locked index; the tag must still go
                errors.append(str(undo))
            run_git(root, ["tag", "-d", tag])
            raise SdlcError("\n".join(errors)) from exc
        commit = short_head(root)
        if link in index_text:
            index_path.write_bytes(without_row(index_text, link).encode("utf-8"))

    return make_payload(
        "archive",
        applied=bool(args.apply),
        type=kind,
        id=item_id,
        tag=tag,
        path=rel,
        delivered=reason is None,
        commit=commit,
        index_updated=link in index_text or link in committed,
        push_command=f"git push origin refs/tags/{tag}",
        recovery_command=recovery_command(tag, rel),
    )


def format_errors(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    for err in payload.get("errors") or [{"code": REFUSED, "message": "Unknown error"}]:
        art = err.get("artifact", "")
        if err["code"] == REFUSED:
            prefix = "ERROR: "
        else:
            prefix = f"ERROR [{err['code']}] ({art}): " if art else f"ERROR [{err['code']}]: "
        lines.append(f"{prefix}{err['message']}")
    return "\n".join(lines)


def mode_label(payload: dict[str, Any], done: str = "applied") -> str:
    return done if payload["applied"] else "dry-run"


def format_list(payload: dict[str, Any]) -> str:
    items = payload.get("items", [])
    lines = [
        f"{item['id']} [{item['kind']}] status={item['status']} front={item['front']} — {item['title']}"
        for item in items
    ] or ["No matching items."]
    lines.append(f"index={payload['index_path']} ({mode_label(payload)}, changed={str(payload['changed']).lower()})")
    return "\n".join(lines)


def format_backlog(payload: dict[str, Any]) -> str:
    if "fronts" in payload:
        lines = [f"{f['front']} · {f['state']} · {f['items']} item(s)" for f in payload["fronts"]] or ["No fronts."]
    else:
        lines = [f"{payload['front']} · {payload['state']}"]
        lines += [f"- {i['name']} · {i['id'] or '-'} · {i['state']}" for i in payload["items"]]
    lines += [f"warning: {warning}" for warning in payload["warnings"]]
    return "\n".join(lines)


def format_new(payload: dict[str, Any]) -> str:
    if payload["kind"] in SKELETON_KINDS:
        return f"[{mode_label(payload, 'created')}] {payload['kind']} -> {payload['artifact']}"
    return (
        f"[{mode_label(payload, 'created')}] {payload['kind']} {payload['id']} -> {payload['artifact']} "
        f"(branch: {payload['branch']} from {payload['base_branch']})"
        + (f" (item: {payload['front_item']})" if "front_item" in payload else "")
    )


def format_archive(payload: dict[str, Any]) -> str:
    done = f" (commit {payload['commit']})" if payload["commit"] else ""
    return "\n".join(
        [
            f"[{mode_label(payload, 'archived')}] {payload['path']} -> tag {payload['tag']}{done}",
            f"  Nothing was pushed. The tag must be pushed: {payload['push_command']}",
            f"  Recover with: {payload['recovery_command']}",
        ]
    )


def format_check(payload: dict[str, Any]) -> str:
    stage_part = f" (stage={payload['stage']})" if payload.get("stage") else ""
    parts = [f"OK: {payload['target']}{stage_part}"]
    for art in payload.get("artifacts", []):
        parts.append(
            f"  - {art['path']} [{art['kind']}] status={art['status']} ready={str(art['ready_for_approval']).lower()}"
        )
    for warn in payload.get("warnings", []):
        parts.append(f"  WARNING [{warn['code']}] ({warn['artifact']}): {warn['message']}")
    return "\n".join(parts)


def format_state(payload: dict[str, Any]) -> str:
    if not payload["changed"]:
        return f"[{mode_label(payload)}] {payload['artifact']}: unchanged ({payload['to_status']})"
    extra = ""
    if payload.get("approved_commit") and payload.get("approval_commit"):
        extra = f" (C1={payload['approved_commit']}, C2={payload['approval_commit']})"
    return f"[{mode_label(payload)}] {payload['artifact']}: {payload['from_status']} -> {payload['to_status']}{extra}"


def format_round(payload: dict[str, Any]) -> str:
    if payload.get("applied"):
        result = payload["result"]
        lines = [f"[applied] {result['action']} -> {result['branch']} (updated={str(result['updated']).lower()})"]
        if payload.get("pending_round"):
            lines.append(f"  {PENDING_ROUND_PREFIX}{payload['pending_round']} written in review.md")
        lines.extend(f"  WARNING [{w['code']}]: {w['message']}" for w in payload.get("warnings", []))
        return "\n".join(lines)
    new = payload["new_branch"]
    return "\n".join(
        [
            f"{payload['item']}: {'on' if payload['on_base'] else 'not on'} {payload['base_ref']}, "
            f"last round on {payload['last_branch']}",
            f"  continue: {payload['continue']['branch']} (round {payload['continue']['next_round']})",
            f"  new: {new['name']} from {new['start_point']}" + ("" if payload["on_base"] else " (not available)"),
        ]
    )


def format_evidence(payload: dict[str, Any]) -> str:
    lines = [
        f"[{mode_label(payload)}] {payload['execution_path']} (changed={str(payload['changed']).lower()})",
        f"  Approved commit: {payload['approved_commit']}",
        f"  Base commit: {payload['base_commit']}",
    ]
    commits = payload.get("delivery_commits", [])
    if commits:
        lines.append(f"  Delivery commits ({len(commits)}):")
        lines.extend(f"    - {c['sha']}: {c['subject']}" for c in commits)
    else:
        lines.append("  Delivery commits: None")
    files = payload.get("changed_files", [])
    lines.append(f"  Changed files ({len(files)}): {', '.join(files)}" if files else "  Changed files: None")
    return "\n".join(lines)


FORMATTERS = {
    "list": format_list,
    "backlog": format_backlog,
    "new": format_new,
    "check": format_check,
    "state": format_state,
    "round": format_round,
    "evidence": format_evidence,
    "archive": format_archive,
}


def format_text(payload: dict[str, Any]) -> str:
    if not payload.get("ok"):
        return format_errors(payload)
    formatter = FORMATTERS.get(payload.get("command", ""))
    return formatter(payload) if formatter else json.dumps(payload, indent=2)


def add_common_flags(parser: argparse.ArgumentParser, *, mutating: bool = False) -> None:
    parser.add_argument(
        "--root",
        default=None,
        help="Project root directory (default: current working directory).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit structured JSON output (schema_version: 1).",
    )
    if mutating:
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Apply changes (omit for read-only dry-run preview).",
        )


def add_branch_flags(parser: argparse.ArgumentParser, *, what: str) -> None:
    parser.add_argument(
        "--base",
        default=None,
        help="Base branch (without 'origin/'); default: the one declared in .sdlc/project-context.md.",
    )
    parser.add_argument(
        "--branch-name",
        dest="branch_name",
        default=None,
        help=f"Name of the branch {what}; default: the usual pattern.",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sdlc",
        description="SDLC Lite deterministic workflow CLI (read-only by default; pass --apply to mutate).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List specs (and optionally bugs) and sync .sdlc/index.md.")
    p_list.add_argument("--status", default=None, help="Filter items by Status.")
    p_list.add_argument(
        "--include-bugs",
        action="store_true",
        help="Include .sdlc/bugs/ items in the listing output (index.md still lists specs only).",
    )
    add_common_flags(p_list, mutating=True)

    p_backlog = sub.add_parser("backlog", help="Read-only view of the backlog fronts, or of one front's items.")
    p_backlog.add_argument("front", nargs="?", default=None, help="Front name (.sdlc/backlog/<front>.md).")
    p_backlog.add_argument("--base", default=None, help="Base branch, when project-context.md does not declare one.")
    add_common_flags(p_backlog, mutating=False)

    p_new = sub.add_parser("new", help="Scaffold a spec/bug/change (next ID and branch), or any other .sdlc/ file.")
    p_new.add_argument("kind", choices=[*KINDS, *SKELETON_KINDS], help="Artifact type to create.")
    p_new.add_argument(
        "slug",
        nargs="?",
        default=None,
        help=(
            "spec/bug/change: lowercase kebab-case slug (optional for a change record); "
            "plan/review/poc/pr: the item's ID or folder; front: the front name."
        ),
    )
    p_new.add_argument("extra", nargs="?", default=None, help="poc only: the POC's kebab-case slug.")
    p_new.add_argument(
        "--id",
        default=None,
        help="Explicit ID: 1 to 16 characters of letters, digits, '_', '-' and '.' (e.g. 008 or PROJ-123).",
    )
    p_new.add_argument("--title", default=None, help="Short human-readable title.")
    p_new.add_argument(
        "--from-backlog",
        dest="from_backlog",
        default=None,
        help="Create a spec or bug from a backlog item: its Key or <front>/<item>.",
    )
    p_new.add_argument(
        "--relates-to",
        dest="relates_to",
        default=None,
        help="Comma-separated IDs of related items, written as the 'Relates to:' header.",
    )
    add_branch_flags(p_new, what="to create")
    add_common_flags(p_new, mutating=True)

    p_check = sub.add_parser(
        "check",
        help="Read-only validation of frozen artifact contracts, post-approval diffs, and stage preconditions.",
    )
    p_check.add_argument("target", help="Artifact file path, workflow folder path, or item ID.")
    p_check.add_argument(
        "--stage",
        choices=list(VALID_STAGES),
        default=None,
        help="Validate preconditions for a specific SDLC stage.",
    )
    p_check.add_argument(
        "--round",
        action="store_true",
        help="Treat the target as a round on a delivered item: approval failures become warnings.",
    )
    add_common_flags(p_check, mutating=False)

    p_state = sub.add_parser(
        "state",
        help="Validate and preview/apply frozen Status transitions (including C1 -> C2 approval commits).",
    )
    p_state.add_argument("target", help="Contract file path (spec.md, plan.md, bug.md), folder, or item ID.")
    p_state.add_argument(
        "status",
        help="Target status: proposed, decision pending, open, approved, blocked, resume, or cancelled.",
    )
    p_state.add_argument("--reason", default=None, help="Reason required for 'blocked' or 'cancelled'.")
    p_state.add_argument(
        "--return-to",
        dest="return_to",
        default=None,
        help="Return stage required for 'blocked' (spec|plan|bug|code|review).",
    )
    add_common_flags(p_state, mutating=True)

    p_evidence = sub.add_parser(
        "evidence",
        help="Collect Git references and changed files into execution.md ## References.",
    )
    p_evidence.add_argument(
        "target",
        help="Workflow folder path, artifact file inside it, or item ID.",
    )
    p_evidence.add_argument(
        "--base",
        default=None,
        help="Optional explicit base commit SHA (defaults to recorded Base commit or upstream approval commit).",
    )
    add_common_flags(p_evidence, mutating=True)

    p_round = sub.add_parser(
        "round",
        help="Report the branch situation of a delivered item for a new round (fetches origin references only).",
    )
    p_round.add_argument("target", help="Item ID or folder path (spec, bug, or change record).")
    p_round.add_argument(
        "--branch",
        choices=["continue", "new"],
        default=None,
        help="The user's choice: continue on the item's last-round branch, or create change/<ID>-r<N>.",
    )
    add_branch_flags(p_round, what="to continue on or to create (off the usual pattern)")
    add_common_flags(p_round, mutating=True)

    p_archive = sub.add_parser(
        "archive",
        help="Tag an item or a backlog front and remove it from the working tree in one local commit.",
    )
    p_archive.add_argument("type", choices=["backlog", *KINDS], help="What to archive.")
    p_archive.add_argument("target", help="Item ID, or the front name for a backlog.")
    p_archive.add_argument(
        "--undelivered",
        action="store_true",
        help="Archive an item or front that is not delivered; pass it only after the user's yes.",
    )
    p_archive.add_argument("--base", default=None, help="Base branch, when project-context.md does not declare one.")
    add_common_flags(p_archive, mutating=True)

    return parser


COMMANDS = {
    "list": cmd_list,
    "backlog": cmd_backlog,
    "new": cmd_new,
    "check": cmd_check,
    "state": cmd_state,
    "evidence": cmd_evidence,
    "round": cmd_round,
    "archive": cmd_archive,
}


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    as_json = bool(getattr(args, "json", False))
    command = getattr(args, "command", "unknown")

    try:
        payload = COMMANDS[command](args)
    except SdlcError as exc:
        err_payload = {
            "schema_version": SCHEMA_VERSION,
            "ok": False,
            "command": command,
            "errors": exc.errors if isinstance(exc, FindingsError) else [{"code": REFUSED, "message": str(exc)}],
        }
        if as_json:
            print(json.dumps(err_payload, indent=2))
        else:
            print(format_text(err_payload), file=sys.stderr)
        return 1

    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        if payload.get("ok"):
            print(format_text(payload))
        else:
            print(format_text(payload), file=sys.stderr)
    return 0 if payload.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
