# Code execution record — 008-stateless-project-context

**ID:** 008-stateless-project-context · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in ## References and previously recorded rows in ## Checks intact (append-only), and update ## Acceptance criteria, ## Spec deviations, and ## Pending items in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** 495e253
- **Base commit:** f58cccf
- **Delivery commits:**
  - 3bd3f1c: docs(T008-01): remove current state from project context
  - 9070a2a: feat(T008-02): refuse new and check without project files
  - 03fd986: docs(T008-03): point commands at the tool refusal
  - fdaa1ad: docs(T008-04): align README, docs and changelog
  - 0c1ec39: docs(T008-01..04): record execution
  - 1864567: docs(R-01,R-02): record execution
  - 387f078: fix(R-03): state the init gate exception in the README
- **Changed files:**
  - `.sdd/implementation.md`
  - `.sdd/project-context.md`
  - `.sdd/specs/008-stateless-project-context/execution.md`
  - `CHANGELOG.md`
  - `README.md`
  - `docs/index.html`
  - `skills/sdd-lite/SKILL.md`
  - `skills/sdd-lite/commands/bug.md`
  - `skills/sdd-lite/commands/code.md`
  - `skills/sdd-lite/commands/init.md`
  - `skills/sdd-lite/commands/plan.md`
  - `skills/sdd-lite/commands/review.md`
  - `skills/sdd-lite/commands/spec.md`
  - `skills/sdd-lite/guidelines/workflow.md`
  - `skills/sdd-lite/scripts/sdd.py`
  - `skills/sdd-lite/templates/project-context.md`
  - `tests/test_sdd.py`

## Checks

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
| R-01 | `python3 skills/sdd-lite/scripts/sdd.py check .sdd/specs/008-stateless-project-context --stage review` | pass | 0 | |
| R-02 | 2026-12-22, throwaway git project outside the repo with both files copied in: `sdd new spec demo --apply`, spec written and `sdd state ... approved --apply`, `sdd check --stage code`, red then green test, task commit, `sdd evidence --apply`, `sdd check --stage review`. `sha256sum -c` shows `project-context.md` and `implementation.md` unchanged; no output suggests `init` | pass | 0 | |
| R-03 | `grep -n "init\` gate, which is not waivable" README.md` (read-through of the Never blocks you line) | pass | 0 | |
| R-04 | `sdd.py evidence <target> --apply` after removing the stale `267b7b6` line; `git merge-base --is-ancestor` holds for every listed commit | pass | 0 | |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05
- **Pending:** None

## Spec deviations

- D-03 — AC-05 was run as a tool-driven `spec → code → review` on a throwaway project (the session agent wrote the spec and the code by hand); it is not a separate agent session. Basis: R-02. Reason: no second agent was available. Alternatives: ask the user to accept the limit; the user can re-run it in a fresh agent session.
- D-01 — Added a "Unit tests for `sdd.py`" command line to `.sdd/project-context.md` and updated the test-runner line in `.sdd/implementation.md`. Basis: T008-01 acceptance. Reason: both files said no test runner exists. Alternatives: none.
- D-02 — Changed one sentence in `guidelines/workflow.md` ("Re-run `init` to refresh them") and added the non-waivable `init` gate there. Basis: AC-04 and the Technical decision. Reason: the old sentence suggested `init` outside a stack, architecture, gate or convention change. Alternatives: none.

## Pending items

- None. R-03 and R-04 (minor, advisory) are corrected; `review.md` still lists them as open until Review re-audits.
