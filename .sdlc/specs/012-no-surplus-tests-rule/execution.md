# Code execution record — 012-no-surplus-tests-rule

**ID:** 012-no-surplus-tests-rule · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** 23c7d12
- **Base commit:** 7a44f65
- **Delivery commits:**
  - 311cfb2: feat(T012-01): remove surplus tests in code and report them in review
- **Changed files:**
  - `skills/sdlc-lite/commands/code.md`
  - `skills/sdlc-lite/commands/review.md`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T012-01 | `grep -rniE "implementation-only\|surplus\|leftover" skills/` before the change (red: the rule is absent) | pass | 0 |  |
| T012-01 | Read both commands against AC-01 to AC-06 | pass | n/a |  |
| T012-01 | `grep` for the rule in `skills/` after the change (only `code.md` and `review.md`) | pass | 0 |  |
| T012-01 | `git diff --check` | pass | 0 |  |
| T012-01 | `python3 tools/skill-security-gate.py` (system Python 3.14) | fail | 1 | environment: `yara-python` build failed, no C compiler |
| T012-01 | `UV_PYTHON=3.12 python3 tools/skill-security-gate.py` | pass | 0 |  |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06
- **Pending:** None

## Spec deviations

- D-01 — Ran the security gate with `UV_PYTHON=3.12`. Basis: T012-01 gate. Reason: the pinned scanner's `yara-python` dependency does not build under the system Python 3.14 without a C compiler; scanner version and gate script are unchanged. Alternatives: installing a compiler, not done.

## Pending items

- None
