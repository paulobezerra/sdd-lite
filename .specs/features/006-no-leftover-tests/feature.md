# FEATURE — No leftover implementation-only tests

**ID:** 006-no-leftover-tests · **Status:** proposed · **Date:** 2026-12-12

**Branch:** `feature/006-no-leftover-tests`

## Business need

Temporary tests help SDD Lite users develop features with TDD. When those tests stay after the task without protecting behavior, they slow the quality gate and add maintenance work.

## Desired outcome

Each task ends with its temporary tests cleaned up and useful regression coverage retained. A retained test fails when the behavior it protects changes and continues to pass through behavior-preserving refactoring.

## Boundaries and context

- Keep TDD. Cleanup applies only to passing implementation-only tests created in the same feature. Preserve failing and pre-existing tests.
- Prefer unit tests for business rules and reserve end-to-end tests for main paths.
- Reuse the existing execution record and review findings process. [Backlog item 006-no-leftover-tests](../../backlog.md#006-no-leftover-tests--ready)

## Success signals

- At task completion, eligible temporary tests have been removed and the execution record lists any deletions.
- Review reports leftover implementation-only tests using the same retention rule.
