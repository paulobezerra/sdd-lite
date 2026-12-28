# SDD Lite · Code

Implement the tasks of a spec or bug. Scope: `all`, or one task ID. When no item is named, look in `.sdd/specs/` and `.sdd/bugs/` for the one whose `execution.md` is missing or not `SUCCESS`; ask only if there is more than one. Read `.sdd/project-context.md`, `.sdd/implementation.md`, [workflow](../guidelines/workflow.md), [quality](../guidelines/quality.md), and the item's `spec.md` or `bug.md`. An instruction in free text follows [change](../guidelines/change.md) instead.

## Start

The user's request to run `code` approves the contract. When its `Status` is not `approved`, run `python3 <skill-dir>/scripts/sdd.py state <target> approved --apply`. If it is refused, report why and stop. Note the current `HEAD` as the base commit.

## Each task, in order

1. New or corrected behavior: write a failing test first, then the smallest change that makes it pass.
2. Follow `.sdd/implementation.md`, stay within the task's write paths, and run its `Test` and `Gate`. Keep tests that protect behavior.
3. Commit only the task's paths: `<type>(<task ID>): <summary>`.

A task that needs a decision or a credential you do not have stays `PENDING`; say what is missing and go on with the others.

## Final check, once, after the last task

Read the original request and the acceptance criteria again and compare them with the diff: every stated requirement, including the technology asked for, the failure cases, and security of what you touched. Fix what is missing. Start the application and try the main paths when there is one. Never report a check you did not run.

## Record, once

1. `python3 <skill-dir>/scripts/sdd.py evidence <target> --base <base commit> --apply` creates `execution.md` with the Git references.
2. With **one** write of that file, set `Mode: direct` and `Status` (`SUCCESS` or `PENDING`) and fill `## Checks` (`Task | Command | Result | Exit code | Failure summary`, `pass | fail | not run`), `## Acceptance criteria` (`Covered`, `Pending`), `## Spec deviations`, and `## Pending items`, keeping `## References` as written.
3. Commit it: `docs(<task ID>): record execution`.

Reply with the status, the commits, the checks, and what is left.
