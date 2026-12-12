# PLAN — No leftover implementation-only tests

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-12 · **Status:** approved

## Delivery strategy

Update the shared rule and both commands in one Markdown task so workers and reviewers apply the same standard.

## Tasks

- **T006-01 — Require temporary test cleanup and align Review.**
  - **Requirements:** S006-01, S006-02, S006-03.
  - **Precondition:** Approved Plan on `feature/006-no-leftover-tests`.
  - **Scope:** Define the retention rule and update the client application guidance in Quality. Add cleanup to Code before task completion and direct Review to apply the shared rule through its existing findings process.
  - **Write paths:** `skills/sdd-lite/guidelines/quality.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/review.md`.
  - **Acceptance:** Code requires deletion of passing implementation-only tests created in the same feature before completion and records any deletions in `execution.md`. Failing and pre-existing tests are preserved. Quality keeps tests that fail when protected behavior changes and pass through behavior-preserving refactoring. Review uses that rule to report leftovers. Code and Quality prefer unit tests for business rules, reserve end-to-end tests for main paths, and cover other cases at the lowest level that proves the behavior. Affected client flows and relevant errors are checked with the application active.
  - **TDD/characterization:** Read the three instructions before and after the change. Check that they require removing a passing temporary test from the current feature, preserve a failing or pre-existing test, and keep a characterization test that protects behavior through refactoring. Preserve the existing red–green–refactor guidance.
  - **Gate:** Review the Markdown diff for all three requirements and run `python3 .autopilot/check.py`.
  - **Dependencies:** None.

## Execution waves

- **Wave 1:** T006-01.

## Verification limit

Live Docker, login, and sample-project validation is deferred until items 006 through 009 are delivered.
