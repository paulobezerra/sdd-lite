# Code execution record — 013-extension-contract

**ID:** 013-extension-contract · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** 3a4733a
- **Base commit:** 6086c7d
- **Delivery commits:**
  - 7dce218: feat(T013-01): publish the --json contract with one error shape
  - e8fcf7c: docs(T013-01): record execution
  - eda0c0e: fix(R-01): compare contract values with the constants sdlc.py uses
  - 0b8061b: fix(R-02): leave nothing changed when an approval commit is refused
- **Changed files:**
  - `.sdlc/project-context.md`
  - `.sdlc/specs/013-extension-contract/execution.md`
  - `README.md`
  - `docs/specs/cli-contract.md`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/scripts/sdlc.py`
  - `tests/test_sdlc.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T013-01 | `python3 -B -m unittest tests/test_sdlc.py` (new tests, before the change) | fail | 1 | Expected red: string errors and no contract lines in cli-contract.md |
| T013-01 | `python3 -B -m unittest tests/test_sdlc.py` (99 tests) | pass | 0 | |
| T013-01 | `python3 tools/skill-security-gate.py` (1 approved finding, 0 unapproved) | pass | 0 | |
| T013-01 | `python3 -B skills/sdlc-lite/scripts/sdlc.py check docs/specs/cli-contract.md` | pass | 0 | |
| T013-01 | Manual link and diff review; `git diff --check` | pass | 0 | |
| R-01, P-01 | `python3 -B -m unittest tests/test_sdlc.py -k Contract` (new assertions, before the change) | fail | 1 | Expected red: the constants did not exist |
| R-01, P-01 | `python3 -B -m unittest tests/test_sdlc.py` (99 tests) | pass | 0 | |
| R-01, P-01 | Six renames in a scratch copy of `sdlc.py` against `test_frozen_values_match_sdlc`: all caught | pass | 0 | |
| R-02 | `test_refused_approval_changes_no_file`, before the change | fail | 1 | Expected red: staged and, on C2, approved files left behind |
| R-02 | `python3 -B -m unittest tests/test_sdlc.py` (100 tests) | pass | 0 | |
| R-02 | `python3 tools/skill-security-gate.py` (1 approved finding, 0 unapproved) | pass | 0 | |
| R-02 | `python3 -B skills/sdlc-lite/scripts/sdlc.py check docs/specs/cli-contract.md`; `git diff --check` | pass | 0 | |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04
- **Pending:** None

## Spec deviations

- D-01 — The `review.md` status, result, and self-review values and the `execution.md` statuses became constants in `sdlc.py`. Basis: AC-03. Reason: the test compares the contract with the definitions the tool validates against. Alternatives: repeating the values in the test.
- D-02 — The contract test compares field names and types for equality, so a new contracted-payload field must also be documented. Basis: AC-03. Reason: keeps the document from drifting. Alternatives: subset check.
- D-03 — POC statuses and the paths `sdlc.py` does not define (`pocs/`, `pr.md`) are documented in the contract without an automated comparison. Basis: AC-03 (covers what `sdlc.py` defines). Reason: there is no definition to compare against. Alternatives: none.
- D-04 — On a refused approval the `C1` commit of the same run is also undone, with `git update-ref HEAD <old> <new>`. Basis: R-02. Reason: otherwise a `C2` failure leaves a different `git status` than before. Alternatives: keep `C1` (does not meet the finding's test); `git reset`, which does not check the commit being moved.
- D-05 — `SKILL.md` now lists the Git subcommands `ls-files`, `update-index`, and `update-ref`, and the removal of an index created by a refused approval. Basis: R-02 and the rule in `project-context.md` that references to `sdlc.py` change with it. Reason: the file states what the tool may run and delete; it is outside the finding's paths. Alternatives: none.

## Pending items

- None
