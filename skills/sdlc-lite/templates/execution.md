# Code execution record — NNN-name

**ID:** NNN-name · **Mode:** direct | subagent (<name>) · **Status:** PENDING | SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## Instruction

<!-- Change records and rounds only. One "- **I-NN:**" item per line; an unfilled item fails `sdlc check`. -->

<!-- Round entry on a delivered item, appended at the end of this file under a level-2 heading "Round N — YYYY-MM-DD", then the I-NN items, "**Risk triggers:**", "**Base commit:**", the branch, and notes (rules in guidelines/change.md). -->

- **I-01:** <verbatim instruction> · Expected: <observable result> · Check: <command or manual check>

**Risk triggers:** none | <trigger> — user chose to proceed | <trigger> — skipped, see Pending items

## References

- **Approved commit:** <C1-short-sha from spec.md, plan.md, or bug.md>
- **Base commit:** <short-sha before the first Code run>
- **Delivery commits:**
  - <ID>: <short-sha | wip <short-sha> | none> (<SUCCESS | PENDING>)
- **Changed files:**
  - `<relative/path>` | None

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| <ID> | `<command or manual check>` | pass \| fail \| not run | <int or n/a> | <short summary on fail only; leave blank on pass> |

## Acceptance criteria

- **Covered:** AC-XX, … | None
- **Pending:** AC-XX, … | None

## Spec deviations

- None
<!-- Or concrete deviations from the approved contract, including implementation-level decisions:
- D-NN — <decision>. Basis: <requirement/task>. Reason: <why>. Alternatives: <considered, or none>. -->

## Pending items

- None
<!-- Or remaining open tasks, blockers, or upstream deficiencies naming the target upstream stage (spec or bug), or upstream-routed P-NN items. -->
