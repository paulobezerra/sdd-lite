# SPEC — Turn an intention into a feature backlog

**ID:** 007-backlog-command · **Status:** proposed · **Date:** 2026-12-12

## Problem, baseline, and goal

Users write backlog entries by hand today. The [skill router](../../../skills/sdd-lite/SKILL.md) already dispatches Markdown procedures, and [Feature](../../../skills/sdd-lite/commands/feature.md) reads the existing backlog item format. Give users a command to create those entries from product intent.

## Technical decision

Add one Markdown procedure and extend the [backlog template](../../../skills/sdd-lite/templates/backlog.md). Reuse the saved backlog preference, path rules, and item format. This has low implementation impact and keeps the command usable without a runtime or Docker. Feature intake already consumes the result, so a generator script would add another implementation of the same rules.

## Requirements and verification

- **S007-01 — Intake.** Accept `$sdd-lite backlog <prompt or intention>` or `$sdd-lite backlog <path.md>`. Treat a single `.md` path argument as a source file and leave it untouched. Report empty or unreadable input, a source file that also serves as a write target, or input without an identifiable product need before writing. Review the procedure against a prompt, a short intention, and a Markdown path, including a missing file.
- **S007-02 — New items.** Add `pending` entries in delivery order using `` ### NNN-slug · `pending` `` headings. Record the need, intended outcome, user decisions, agent proposals, and open points separately. Record unresolved technical points for `refine`. Keep unconfirmed choices in proposals. Review the template and verify that Feature can resolve an added ID and read its need and outcome.
- **S007-03 — Preserve the backlog.** Read `.specs/project-context.md`. Use its saved effective path or `.specs/backlog.md` and validate that the target stays inside the project after resolving symlinks. If the backlog is missing, create it at that path from the template in the project’s artifact language. For an existing backlog, add items after the current items and before any later non-item section. Add an item section if needed. Preserve all existing text, order, IDs, and statuses. Assign each item the lowest free three-digit number (`001`–`999`) across existing backlog items and feature folders. If there are too few IDs, report it before writing. Review the write instructions against the repository backlog and a custom path.
- **S007-04 — Preference.** With valid input, persist an unresolved backlog preference as enabled and save the effective path after the backlog write succeeds. Respect a saved disabled preference and report it before writing. Preserve the PR draft preference. Report an invalid target or failed write. If the backlog write succeeded but the context write failed, report the saved items so preference recovery can reuse them. Review the success and failure paths against Init’s preference rules.
- **S007-05 — Discoverability.** Route `backlog` in `SKILL.md` and describe the same syntax and preference behavior in the README and documentation page. Align the shared workflow rule and its Init reference with this command’s permission to enable an unresolved backlog. Run `python3 .autopilot/check.py` and review the links and diff.

## Open product questions

None.

## Credentials, permissions, and access

None beyond ordinary access to the supplied file and the project files the command updates.

## Proofs of concept and validation limit

The existing [container definition](../../../.autopilot/Dockerfile), [Compose file](../../../.autopilot/compose.yml), and [prototype](../../../.autopilot/prototype/) support the workflow recorded in [What was already tried](../../backlog.md#what-was-already-tried-2026-12-12). Item 007 uses the existing Markdown workflow. The end-to-end run with Docker, logins, and the sample project is scheduled after 006–009 are delivered. This session has no Docker or user available.
