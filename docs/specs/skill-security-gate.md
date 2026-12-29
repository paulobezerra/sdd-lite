# Skill security gate

## Purpose

`tools/skill-security-gate.py` and the repository's pre-commit hook keep the published skill free of unapproved static security findings.

## Requirements

### Requirement: Pinned offline scan

The gate SHALL scan `skills/sdlc-lite/` (or `--target`) with SkillSpector 2.14.0 through `uvx` without an LLM, and exit 0 only when every finding is approved.

#### Scenario: Unapproved finding

- WHEN the scan reports a finding with no approved exception
- THEN it is printed and the gate exits 1

### Requirement: Approved exceptions

Exceptions SHALL be read from the `Approved SkillSpector exceptions` table of the project context (or `--context`), matching finding ID and skill-relative file, each needing a rationale and an approver; rows in code fences are ignored.

#### Scenario: Incomplete row

- WHEN a row has no rationale or approver, or too few columns
- THEN the gate fails naming the line

### Requirement: Fail closed

The gate SHALL exit 1 when the target or context file is missing, the context cannot be read, or the scanner cannot run, exits non-zero, or gives no valid successful report.

#### Scenario: No uvx

- WHEN `uvx` cannot be executed
- THEN the gate fails with the error

### Requirement: Pre-commit hook

When activated, `.githooks/pre-commit` SHALL run the gate only if staged changes touch `skills/sdlc-lite/`.

#### Scenario: Docs only

- WHEN only `README.md` is staged
- THEN the gate is not run
