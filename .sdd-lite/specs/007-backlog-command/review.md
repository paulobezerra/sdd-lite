# REVIEW — Turn an intention into a feature backlog

**Source:** [Feature](feature.md) · [Spec](spec.md) · [Plan](plan.md) · **Date:** 2026-12-12 · **Status:** complete

## Baseline and limits

First audit on `feature/007-backlog-command` at `5c67c13`, with a clean starting tree. The delivery diff from `27f224a` includes `eac2cb6` and `841965b`, which match the six implementation paths in [T007-01's execution record](execution.md). The local origin advertised `main` at the base and no matching feature branch. No POC branches were present. The existing .autopilot files and the [recorded prototype results](../../backlog.md#what-was-already-tried-2026-12-12) are prior evidence. Live Docker, login, and sample-project checks are scheduled after items 006–009.

In this container on 2026-12-12, `python3 .autopilot/check.py` passed (15 files, 8 commands). `git diff --check origin/main...HEAD` and `git diff --check` passed. No separate test suite is defined. The following are manual walkthrough results.

Re-audit at `58256ed` checked the four correction commits and their [execution entries](execution.md). The documentation gate again passed (15 files, 8 commands). The branch diff and workspace whitespace checks passed. The local origin still advertised no matching feature branch.

## Verified requirements

All requirements map to T007-01. The first audit found gaps in its procedure review. After one correction round, manual walkthroughs verified the following instructions.

- **S007-01:** Prompt, short intention, and Markdown intake are defined. Invalid input and a source matching either planned write target stop before writing.
- **S007-02:** Pending headings and need and outcome fields match Feature intake. Items follow delivery order, choices and proposals have separate fields, and Open keeps technical questions for `refine`.
- **S007-03:** Existing text and statuses survive. On this backlog the insert point is before “What was already tried” and the first free ID is `001` after checking backlog headings and feature folders. The procedure covers ID exhaustion, in-project targets, and recreation at a missing saved custom path.
- **S007-04:** A saved decline stops writes and a failed backlog write prevents a preference update. Successful writes update context only when a backlog value needs recording and preserve the PR draft preference. A failed context write reports the saved path and IDs.
- **S007-05:** The skill routes `backlog`. The procedure, README, and site agree on the input syntax and preference behavior. The shared workflow aligns the command’s write boundary with Init’s preference rules.

## Findings

- **R-01 — Markdown source can be a write target.** **Status:** resolved. **Before correction:** `skills/sdd-lite/commands/backlog.md` sections 1, 2, and 4 check only the backlog target for a collision. **Impact:** A valid project context used as Markdown input can be changed by the preference update. A backlog path targeting project context also mixes two artifacts. **Correction:** In the command, resolve planned write targets before the first write and reject a source that identifies either planned target, including aliases. Reject a backlog target that identifies project context. **Acceptance and test:** Walk through project context as the source with an unresolved preference, the backlog as the source through a symlink, and a backlog path targeting project context. Each stops before a write. **Re-audit:** `67d12e0` validates each planned target and rejects file aliases before a write. The three collision walkthroughs stop and a separate Markdown source remains valid.
- **R-02 — Saved path and preference writes are inconsistent.** **Status:** resolved. **Before correction:** `skills/sdd-lite/commands/backlog.md` sections 2 and 4 use an active path only for an unresolved preference and direct a context save on every success. **Impact:** A saved custom path whose file is absent can be replaced with the default, and a write to an already-enabled backlog can report a needless context-write failure. **Correction:** Use and validate the saved effective path even when the file is missing. Update the context only when its backlog preference or path needs recording. Keep `skills/sdd-lite/guidelines/workflow.md` aligned if needed. **Acceptance and test:** Walk through an unresolved preference with a valid missing custom target, an invalid saved target, and an enabled preference with its effective path already recorded. The first creates the custom backlog and persists the preference, the second stops, and the third writes only the backlog. **Re-audit:** `36f8c1f` retains a missing custom target, rejects out-of-project and non-file targets, and skips a redundant context write. A failed context write reports the saved path and IDs.
- **R-03 — Technical open points can be dropped.** **Status:** resolved. **Before correction:** `skills/sdd-lite/commands/backlog.md` section 1 sends technical points to `refine` without saying to record them. `skills/sdd-lite/templates/backlog.md` describes the Open field as unresolved product questions. **Impact:** A technical question in the input can disappear before refinement. **Correction:** Have the procedure and template record unresolved technical points in Open for `refine`. **Acceptance and test:** Walk through a prompt with one open product question and one open technical question. Both appear in Open, with the technical question left for `refine`. **Re-audit:** `65a3756` makes the procedure and template retain both questions in Open in the mixed-prompt walkthrough.
- **R-04 — Site omits backlog syntax.** **Status:** resolved. **Before correction:** The backlog row in `docs/index.html` describes inputs but shows only the command name. **Impact:** A site reader cannot see how to pass a Markdown path or intention to the command. **Correction:** Add the two invocation forms to the existing row. **Acceptance and test:** Compare the rendered syntax and preference behavior with README and the command procedure. **Re-audit:** `740266f` shows both invocation forms in the site row. The decoded syntax and preference behavior match the README and procedure.

## Decision audit

D-01 (Markdown source), D-02 (lowest free ID), D-03 (backlog write before preference), and D-04 (minimal context and artifact language when context is absent) fit the approved scope. D-05 (file identity and resolved target checks) implements S007-01 and S007-04. D-06 (conditional context write) preserves the saved path and existing preferences under S007-03 and S007-04. No upstream deficiency, skipped or capped task review, or POC-branch reuse was found. No decision-audit points.

## Conclusion

The documentation gate and manual re-audit passed. All four findings are resolved and no blocking decision points remain. Live validation remains scheduled after items 006–009.
