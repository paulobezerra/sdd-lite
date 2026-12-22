# Code execution record — 008-stateless-project-context

**ID:** 008-stateless-project-context · **Mode:** direct · **Status:** PENDING

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in ## References and previously recorded rows in ## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T008-01 | `grep -rni "current state" skills .sdd/project-context.md` | pass | 0 | |
| T008-01 | `grep -rniE "no (general )?test runner" .sdd/*.md` (no match) | pass | 0 | |
| T008-01 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T008-02 | `python3 -m unittest tests/test_sdd.py` (new tests failed before the change for the expected reason, pass after; 24 tests) | pass | 0 | |
| T008-02 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T008-03 | `grep -rniE "suggest .*init|proceed with a warning|if the user insists" skills` (only the unrelated bug-triage wording in `spec.md` remains) | pass | 0 | |
| T008-03 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T008-04 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T008-04 | Throwaway project outside the repo with both files: `sdd new spec demo --apply` and `sdd check 001-demo --stage code` run; both files unmodified | pass | 0 | |
| T008-04 | Full agent-driven `spec → code → review` on a throwaway project | not run | n/a | |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04
- **Pending:** AC-05 (only the tool part was exercised; the agent-driven `spec → code → review` run was not executed)

## Spec deviations

- D-01 — Added a "Unit tests for `sdd.py`" command line to `.sdd/project-context.md` and updated the test-runner line in `.sdd/implementation.md`. Basis: T008-01 acceptance. Reason: both files said no test runner exists. Alternatives: none.
- D-02 — Changed one sentence in `guidelines/workflow.md` ("Re-run `init` to refresh them") and added the non-waivable `init` gate there. Basis: AC-04 and the Technical decision. Reason: the old sentence suggested `init` outside a stack, architecture, gate or convention change. Alternatives: none.

## Pending items

- AC-05: a real agent-driven `spec → code → review` on a throwaway project, confirming the two files stay untouched and `init` is never suggested, still needs to be run (Review or the user).
