#!/usr/bin/env python3
"""Repository-local static security gate for skills/sdlc-lite/.

Runs NVIDIA SkillSpector pinned to SKILLSPECTOR_VERSION in offline ``--no-llm``
mode via ``uvx``, compares findings against user-approved exceptions documented
in ``.sdlc/project-context.md``, and exits non-zero on any unapproved finding or
scanner failure.

Python standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

SKILLSPECTOR_VERSION = "2.14.0"
DEFAULT_TARGET = "skills/sdlc-lite/"
DEFAULT_CONTEXT = ".sdlc/project-context.md"

_EXCEPTIONS_HEADING_RE = re.compile(
    r"^(#{2,6})\s+Approved\s+SkillSpector\s+exceptions\s*$", re.IGNORECASE
)
_ANY_HEADING_RE = re.compile(r"^(#{1,6})\s+")
_SEPARATOR_CELL_RE = re.compile(r"^:?-{3,}:?$")
_PLACEHOLDER_VALUES = {"", "-", "none", "n/a", "tbd", "todo"}


@dataclass(frozen=True)
class ApprovedException:
    finding_id: str
    file_path: str
    rationale: str
    approved_by: str
    date: str


@dataclass(frozen=True)
class Finding:
    finding_id: str
    severity: str
    file_path: str
    start_line: int | None
    message: str

    @property
    def location(self) -> str:
        if self.start_line is not None:
            return f"{self.file_path}:{self.start_line}"
        return self.file_path


class GateError(Exception):
    """Raised when gate inputs, exceptions table, or scanner execution fail."""


def normalize_skill_rel_path(raw: str) -> str:
    """Normalize a skill-relative POSIX path for consistent exception matching."""
    cleaned = raw.strip().strip("`").strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    if cleaned.startswith("skills/sdlc-lite/"):
        cleaned = cleaned[len("skills/sdlc-lite/") :]
    return cleaned


def _strip_cell(cell: str) -> str:
    return cell.strip().strip("`").strip()


def _is_placeholder(value: str) -> bool:
    lowered = value.strip().lower()
    if lowered in _PLACEHOLDER_VALUES:
        return True
    return lowered.startswith("<") and lowered.endswith(">")


def _split_markdown_row(line: str) -> list[str]:
    trimmed = line.strip()
    if trimmed.startswith("|"):
        trimmed = trimmed[1:]
    if trimmed.endswith("|"):
        trimmed = trimmed[:-1]
    return [part.strip() for part in trimmed.split("|")]


def parse_approved_exceptions(context_path: Path) -> dict[tuple[str, str], ApprovedException]:
    """Parse approved SkillSpector exceptions from project-context.md.

    Expected Markdown table under heading ``Approved SkillSpector exceptions``:
    ``| Finding ID | File | Rationale | Approved by | Date |``
    Fenced code blocks in the section are ignored so format examples are not
    treated as active exceptions.
    """
    try:
        text = context_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise GateError(f"Unable to read context file '{context_path}': {exc}") from exc

    lines = text.splitlines()
    section_lines: list[tuple[int, str]] = []
    in_section = False
    section_level = 0
    in_code_fence = False

    for line_no, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_section:
                in_code_fence = not in_code_fence
            continue

        if not in_code_fence:
            heading_match = _ANY_HEADING_RE.match(line)
            if not in_section:
                exc_match = _EXCEPTIONS_HEADING_RE.match(line)
                if exc_match:
                    in_section = True
                    section_level = len(exc_match.group(1))
                    continue
            elif heading_match and len(heading_match.group(1)) <= section_level:
                break

        if in_section and not in_code_fence:
            section_lines.append((line_no, line))

    if not in_section:
        return {}

    exceptions: dict[tuple[str, str], ApprovedException] = {}
    saw_header = False

    for line_no, raw_line in section_lines:
        stripped = raw_line.strip()
        if not stripped or not stripped.startswith("|"):
            continue

        cells = _split_markdown_row(stripped)
        if len(cells) < 4:
            raise GateError(
                f"Malformed exception row at {context_path}:{line_no} "
                "(expected at least 4 columns: Finding ID | File | Rationale | Approved by)."
            )

        if all(_SEPARATOR_CELL_RE.match(cell.replace(" ", "")) for cell in cells if cell):
            continue

        lowered_headers = [_strip_cell(c).lower() for c in cells]
        if not saw_header and lowered_headers[0] in {"finding id", "id", "rule", "rule id"}:
            saw_header = True
            continue

        finding_id = _strip_cell(cells[0])
        file_path = normalize_skill_rel_path(cells[1])
        rationale = _strip_cell(cells[2])
        approved_by = _strip_cell(cells[3])
        date = _strip_cell(cells[4]) if len(cells) >= 5 else ""

        if (
            _is_placeholder(finding_id)
            or _is_placeholder(file_path)
            or _is_placeholder(rationale)
            or _is_placeholder(approved_by)
        ):
            raise GateError(
                f"Incomplete approved exception at {context_path}:{line_no}: "
                "Finding ID, File, Rationale, and Approved by are all required."
            )

        key = (finding_id, file_path)
        exceptions[key] = ApprovedException(
            finding_id=finding_id,
            file_path=file_path,
            rationale=rationale,
            approved_by=approved_by,
            date=date,
        )

    return exceptions


def run_skillspector(target: Path) -> dict:
    """Invoke pinned SkillSpector in --no-llm JSON mode and return parsed report."""
    with tempfile.TemporaryDirectory(prefix="skill-security-gate-") as tmpdir:
        report_path = Path(tmpdir) / "skillspector-report.json"
        cmd = [
            "uvx",
            "--from",
            f"skillspector=={SKILLSPECTOR_VERSION}",
            "skillspector",
            "scan",
            str(target),
            "--no-llm",
            "--format",
            "json",
            "--output",
            str(report_path),
        ]
        try:
            proc = subprocess.run(
                cmd,
                shell=False,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            raise GateError(f"Failed to execute uvx/skillspector: {exc}") from exc

        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip()
            raise GateError(
                f"SkillSpector exited with status {proc.returncode}."
                + (f"\n{detail}" if detail else "")
            )

        if not report_path.is_file():
            raise GateError(
                "SkillSpector completed without writing the expected JSON report."
            )

        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise GateError(f"Failed to parse SkillSpector JSON report: {exc}") from exc

    if not isinstance(report, dict) or report.get("execution_successful") is not True:
        raise GateError(
            "SkillSpector report indicates unsuccessful execution or unexpected schema."
        )

    return report


def extract_findings(report: dict) -> list[Finding]:
    """Extract normalized findings from a SkillSpector 2.14.0 JSON report."""
    raw_issues = report.get("issues")
    if not isinstance(raw_issues, list):
        raise GateError("SkillSpector JSON report is missing the 'issues' list.")

    findings: list[Finding] = []
    for item in raw_issues:
        if not isinstance(item, dict):
            raise GateError("Encountered non-object entry in SkillSpector 'issues'.")

        finding_id = str(item.get("id") or "UNKNOWN").strip()
        severity = str(item.get("severity") or "UNKNOWN").strip()
        loc = item.get("location") if isinstance(item.get("location"), dict) else {}
        file_path = normalize_skill_rel_path(str(loc.get("file") or "<unknown>"))
        raw_line = loc.get("start_line")
        start_line = raw_line if isinstance(raw_line, int) else None
        message = str(
            item.get("explanation")
            or item.get("pattern")
            or item.get("finding")
            or "No description provided"
        ).strip()

        findings.append(
            Finding(
                finding_id=finding_id,
                severity=severity,
                file_path=file_path,
                start_line=start_line,
                message=message,
            )
        )

    return findings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            f"Run pinned SkillSpector {SKILLSPECTOR_VERSION} (--no-llm) against a skill "
            "directory and fail on any finding not approved in project-context.md."
        )
    )
    parser.add_argument(
        "--target",
        default=DEFAULT_TARGET,
        help=f"Path to the skill directory to scan (default: {DEFAULT_TARGET}).",
    )
    parser.add_argument(
        "--context",
        default=DEFAULT_CONTEXT,
        help=f"Path to project-context.md with approved exceptions (default: {DEFAULT_CONTEXT}).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    target = Path(args.target)
    context = Path(args.context)

    if not target.is_dir():
        print(
            f"[skill-security-gate] ERROR: Target directory not found: {target}",
            file=sys.stderr,
        )
        return 1

    if not context.is_file():
        print(
            f"[skill-security-gate] ERROR: Context file not found: {context}",
            file=sys.stderr,
        )
        return 1

    try:
        approved_map = parse_approved_exceptions(context)
        report = run_skillspector(target)
        findings = extract_findings(report)
    except GateError as exc:
        print(f"[skill-security-gate] ERROR: {exc}", file=sys.stderr)
        return 1

    approved_findings: list[tuple[Finding, ApprovedException]] = []
    unapproved_findings: list[Finding] = []

    for finding in findings:
        exc = approved_map.get((finding.finding_id, finding.file_path))
        if exc is not None:
            approved_findings.append((finding, exc))
        else:
            unapproved_findings.append(finding)

    print(
        f"[skill-security-gate] SkillSpector {SKILLSPECTOR_VERSION} (--no-llm) "
        f"scanned '{target}': {len(findings)} finding(s) "
        f"({len(approved_findings)} approved, {len(unapproved_findings)} unapproved)."
    )

    for finding, exc in approved_findings:
        approval_meta = f"approved by {exc.approved_by}"
        if exc.date:
            approval_meta += f" on {exc.date}"
        print(
            f"  [APPROVED] {finding.finding_id} ({finding.severity}) {finding.location} "
            f"— {exc.rationale} ({approval_meta})"
        )

    if unapproved_findings:
        for finding in unapproved_findings:
            print(
                f"  [UNAPPROVED] {finding.finding_id} ({finding.severity}) "
                f"{finding.location} — {finding.message}",
                file=sys.stderr,
            )
        print(
            "[skill-security-gate] FAILED: unapproved security findings detected. "
            f"Fix them or record a user-approved exception in '{context}'.",
            file=sys.stderr,
        )
        return 1

    print("[skill-security-gate] PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
