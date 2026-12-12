# SPEC — No leftover implementation-only tests

**ID:** 006-no-leftover-tests · **Status:** approved · **Date:** 2026-12-12

## Baseline and decision

Code already requires red–green–refactor and characterization before refactoring. The shared client guidance calls for end-to-end checks across affected flows and errors. Review already audits the diff and reports findings. [Code](../../../skills/sdd-lite/commands/code.md), [Quality](../../../skills/sdd-lite/guidelines/quality.md), [Review](../../../skills/sdd-lite/commands/review.md)

Use one retention rule in `quality.md` and apply it in the existing Code and Review steps. Code uses its current execution record, and Review uses its current findings process. The decision stays with the worker and reviewer because it depends on what behavior a test protects and how it responds to refactoring. Existing TDD steps and quality gates still apply.

## Requirements and acceptance

- **S006-01 — Retention and cleanup.** Keep tests that fail when the protected behavior changes and continue to pass through behavior-preserving refactoring. Before completing the task, delete implementation-only tests that are passing and were created in this feature. Never delete failing or pre-existing tests as part of cleanup. Record any deletions in the task's existing `execution.md` entry. Inspect Code and Quality for the mandatory cleanup, both deletion guards, and the record before completion.
- **S006-02 — Test level.** Prefer unit tests for business rules. Check affected client flows and relevant errors with the application active. Keep end-to-end tests for main paths and cover other cases at the lowest level that proves the behavior. Read Code and the client application row in Quality together to confirm they give consistent instructions.
- **S006-03 — Review.** Report leftover implementation-only tests against the retention rule in `quality.md` through the existing findings process. Read Review with Quality to confirm that a reviewer can apply the rule without consulting Code and can recognize behavior-protecting characterization tests.

## Verification and limits

Review the Markdown diff against the requirements and run the existing `python3 .autopilot/check.py` gate for links and command coverage. The prior Docker, login, and sample-project runs are recorded in the backlog, with reference files under `.autopilot/`. Live validation is deferred until items 006 through 009 are delivered. [What was already tried](../../backlog.md#what-was-already-tried-2026-12-12)

## Open product questions

None.

## Credentials, permissions, and access

None.

## Proofs of concept

None.
