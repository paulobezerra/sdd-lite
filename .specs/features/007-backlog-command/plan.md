# PLAN — Turn an intention into a feature backlog

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-12 · **Status:** approved

## Delivery strategy

Ship the command, its template, and its documentation in one task.

## Tasks

- **T007-01 — Add the `backlog` command.**
  - **Requirements:** S007-01 through S007-05.
  - **Precondition:** Approved Plan on `feature/007-backlog-command`.
  - **Scope:** Write the command and item fields, register the command, update the shared preference and write rules, and document usage.
  - **Write paths:** `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/templates/backlog.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** The procedure accepts all three input forms and adds ordered `pending` items with distinct user decisions and agent proposals. Existing text and statuses survive. An unresolved preference becomes enabled after a successful write. A disabled preference, invalid input, or invalid target stops the write.
  - **TDD/characterization:** Walk through the instructions with a short intention, a prompt, and a Markdown file. Check the new fields and ID against Feature intake, verify insertion before the next non-item section, and review preference and write failures against S007-03 and S007-04.
  - **Gate:** Run `python3 .autopilot/check.py` and review the Markdown and documentation diff against the Spec.
  - **Dependencies:** None.

## Execution waves

- **Wave 1:** T007-01.

## Verification limit

Live Docker, login, and sample-project validation is scheduled after items 006–009 are delivered.
