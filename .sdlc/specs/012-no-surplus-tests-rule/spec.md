# SPEC — No surplus tests rule

**ID:** 012-no-surplus-tests-rule · **Status:** approved · **Date:** 2026-12-26
**Branch:** `feature/012-no-surplus-tests-rule`
**Approved commit:** 23c7d12

<!-- Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, Risk triggers, Open items, Status history, TNNN-XX, etc.) fixed in English; write prose in the project's configured artifact language. Fixed sections (5) are always included. Optional sections (7) are included ONLY when populated; never render empty headings or "None" placeholders. -->

## Origin

[improvements/no-surplus-tests-rule](../../backlog/improvements.md#no-surplus-tests-rule)

## Need

People who develop with SDLC Lite pay for tests that only helped build a change. `code` requires a red test first and characterization before refactoring (`commands/code.md`, section 4), but nothing says to remove the ones that protect no behavior, and `review` does not report them. They stay in the suite, slow every later gate, and add maintenance. Feature 006 of the `v1-autopilot` tag (commit `503591a`) solved this and was not carried into the current skill.

Desired outcome: each delivery keeps only tests that protect behavior, at the cheapest level that proves it.

## Scope

- **Included:** the retention, cleanup, and test-level rule of feature 006 in `commands/code.md` and `commands/review.md`, applied to every delivery those commands handle (spec tasks, bug tasks, corrections, change records, and rounds).
- **Out of scope:** `guidelines/quality.md`, including its "Client application" row (it is also read by `plan` and `bug`); other commands, guidelines, and templates; `scripts/sdlc.py`; README and documentation page; cleaning up tests of already delivered items.
- **Constraints and baseline:** skill instructions only (Markdown). Red test first, characterization, the existing gates, and the ban on weakening, skipping, or excluding tests stay as they are. The 006 rule lived partly in `quality.md`; the backlog item's acceptance restricts it to `code` and `review`.

## Acceptance criteria

- **AC-01:** given a task in `code`, when the agent follows `commands/code.md`, then before completing it deletes the passing implementation-only tests added by the current delivery, as shown by its diff, and records each deleted test as a `D-NN` decision in `## Spec deviations` of `execution.md`, without changing the format of that file.
- **AC-02:** given a failing test, a test that existed before the delivery, or a test that fails when the protected behavior changes and passes through behavior-preserving refactoring (characterization tests included), when the cleanup runs, then the test is kept; the rule says this cleanup is not a way to weaken or skip a gate.
- **AC-03:** given a fix for a reproducible bug, when `code` completes it, then a regression test stays whenever the behavior can be tested automatically, and `review` never reports that test as a leftover; when it cannot, the manual or environment check already specified in `bug.md` applies.
- **AC-04:** given the tests that stay in the suite, when the agent follows `code` or `review`, then both prefer unit tests for business rules, keep end-to-end tests for main paths, and cover other cases at the lowest level that proves the behavior; the end-to-end check with the application active required by `quality.md` still applies but does not require a permanent test for each flow or error, so `review` does not report as missing a test for a case that `code` covered at a lower level.
- **AC-05:** given a delivery, when the agent follows `commands/review.md`, then a leftover implementation-only test is a `minor` finding; for the cleanup record, `review` only checks that each test listed as deleted no longer exists (one created and deleted before a commit does not appear in the diff), and a record that does not match is `minor`; improperly deleting a test that existed before the delivery is `major`, because it weakens the suite; `review` can apply the rule without reading `code.md`.
- **AC-06:** given the delivered change, when the skill files are inspected, then the rule appears only in `commands/code.md` and `commands/review.md`.

## Impacts and verifications

- **Risk triggers:** none
- **Affected files, consumers, and contracts:** `skills/sdlc-lite/commands/code.md`, `skills/sdlc-lite/commands/review.md`; agents running `code` and `review` in any project. No artifact format, header, or CLI change.
- **Applicable verification gate:** read both commands together against AC-01 to AC-06; `python3 tools/skill-security-gate.py`; `git diff --check`.

## Technical decision

- **Decision (2026-12-26):** bring both parts of feature 006 (cleanup and test level); a leftover test is a `minor` finding; the rule is written in the two command files, not in `quality.md`.
- **Rationale and accepted tradeoffs:** `quality.md` is shared with `plan` and `bug`, so writing there would break the backlog acceptance; the price is the retention criterion stated twice. `minor` avoids a `review → code` round for a test that breaks nothing; a leftover may remain.

## Tasks

- **T012-01 — `code` removes surplus tests and `review` reports them.**
  - **Criteria:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06
  - **Write paths:** `skills/sdlc-lite/commands/code.md`, `skills/sdlc-lite/commands/review.md`
  - **Acceptance:** given the two commands, when an agent follows them, then temporary tests of the delivery are removed and recorded, protected ones (bug regression tests included) are kept, and `review` reports leftovers as `minor`.
  - **Test:** documentation-only: before the change, a search for the rule in both files finds nothing; after it, each criterion maps to a sentence in them and the search finds nothing elsewhere in the skill.
  - **Gate:** `python3 tools/skill-security-gate.py`; `git diff --check`
