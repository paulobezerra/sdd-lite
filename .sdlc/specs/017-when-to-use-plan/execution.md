# Code execution record — 017-when-to-use-plan

**ID:** 017-when-to-use-plan · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** b343df3
- **Base commit:** ec7507e
- **Delivery commits:**
  - dc63c74: docs(T017-01): use plan only on request or for parallel subagents
- **Changed files:**
  - `README.md`
  - `docs/index.html`
  - `docs/specs/planning.md`
  - `docs/specs/specification.md`
  - `docs/specs/task-execution.md`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/commands/code.md`
  - `skills/sdlc-lite/commands/plan.md`
  - `skills/sdlc-lite/commands/review.md`
  - `skills/sdlc-lite/commands/spec.md`
  - `skills/sdlc-lite/guidelines/workflow.md`
  - `skills/sdlc-lite/templates/plan.md`
  - `skills/sdlc-lite/templates/review.md`
  - `skills/sdlc-lite/templates/spec.md`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T017-01 | Search `dependenc\|wave\|multi-task\|plan.md` before the change (expected to list statements of the old criterion) | fail | 0 | Old criterion stated in the skill, `README.md`, and `docs/` |
| T017-01 | Same search after the change (AC-08); remaining hits are about ordering, waves, or upstream deficiencies | pass | 0 |  |
| T017-01 | Manual walk-through of AC-01 to AC-07 against the `spec`, `plan`, `code`, and `review` procedures (not an executed agent run) | pass | n/a |  |
| T017-01 | `sdlc.py check` on `docs/specs/{planning,specification,task-execution}.md` | pass | 0 |  |
| T017-01 | `python3 tools/skill-security-gate.py` | pass | 0 |  |
| T017-01 | Relative link check of changed Markdown (templates skipped), `git diff --check`, diff review | pass | 0 |  |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08
- **Pending:** None

## Spec deviations

- None
<!-- Or concrete deviations from the approved contract, including implementation-level decisions:
- D-NN — <decision>. Basis: <requirement/task>. Reason: <why>. Alternatives: <considered, or none>. -->

## Pending items

- None
<!-- Or remaining open tasks, blockers, or upstream deficiencies naming the target upstream stage (spec or bug), or upstream-routed P-NN items. -->
