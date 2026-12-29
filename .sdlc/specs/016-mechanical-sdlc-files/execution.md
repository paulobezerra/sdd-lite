# Code execution record — 016-mechanical-sdlc-files

**ID:** 016-mechanical-sdlc-files · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** e14e698
- **Base commit:** 2459696
- **Delivery commits:**
  - 2911b26: feat(T016-01): create every .sdlc skeleton with the tool
  - 5dda1c7: feat(T016-02, T016-03): check structure, template markers, and item formats
  - c3c2b5a: docs(T016-04): create and check .sdlc files with the tool
- **Changed files:**
  - `README.md`
  - `docs/index.html`
  - `docs/specs/cli-contract.md`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/commands/backlog.md`
  - `skills/sdlc-lite/commands/bug.md`
  - `skills/sdlc-lite/commands/code.md`
  - `skills/sdlc-lite/commands/init.md`
  - `skills/sdlc-lite/commands/plan.md`
  - `skills/sdlc-lite/commands/review.md`
  - `skills/sdlc-lite/commands/spec.md`
  - `skills/sdlc-lite/guidelines/poc.md`
  - `skills/sdlc-lite/guidelines/workflow.md`
  - `skills/sdlc-lite/scripts/sdlc.py`
  - `tests/test_sdlc.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T016-01 | `python3 -m unittest tests/test_sdlc.py` (new skeleton tests, before the change) | fail | 1 | Expected red: 20 failures |
| T016-01 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 |  |
| T016-01 | `python3 tools/skill-security-gate.py` | pass | 0 |  |
| T016-02, T016-03 | `python3 -m unittest tests/test_sdlc.py` (new rule and item tests run afterwards against `sdlc.py` at 2911b26) | fail | 1 | Expected red: 7 of 10 fail; the other 3 are preservation cases |
| T016-02, T016-03 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 |  |
| T016-02, T016-03 | `python3 tools/skill-security-gate.py` (first run) | fail | 1 | `EA2` on a comment; reworded before the commit |
| T016-02, T016-03 | `python3 tools/skill-security-gate.py` | pass | 0 |  |
| T016-02, T016-03 | `sdlc check` on project files, front, and specs 007 to 016 | fail | 1 | Records of 007, 009, 010, and 011 deviate from the formats (mostly `D-NN` fields); left untouched (D-06) |
| T016-04 | `python3 tools/skill-security-gate.py` (first run) | fail | 1 | `commands/init.md` only partially analyzed; sentence reworded |
| T016-04 | `python3 tools/skill-security-gate.py` | pass | 0 |  |
| T016-04 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 |  |
| T016-04 | `sdlc check docs/specs/cli-contract.md` | pass | 0 |  |
| T016-04 | `sdlc check` on `project-context.md`, `implementation.md`, and `backlog/improvements.md` | pass | 0 |  |
| T016-04 | Command-line smoke run in an empty folder (`new project-context`, `implementation`, `front`, refusals, `check`) | pass | 0 |  |
| T016-04 | Manual consistency review of the edited instructions and documentation (no link added or changed) | pass | n/a |  |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10
- **Pending:** None

## Spec deviations

- D-01 — A template marker is a `<...>` placeholder; `NNN`, `YYYY-MM-DD`, and `AC-XX` are filled by the tool or caught by the value and item checks. Basis: AC-05. Reason: those strings are legitimate prose. Alternatives: treat them as markers.
- D-02 — A `declined` POC may also leave `Authorized budget` open. Basis: AC-05. Reason: no budget is authorized for a declined POC. Alternatives: require it.
- D-03 — A closed finding needs only `Severity` and `Status`, and bullets without an `R`, `P`, `D`, or `I` identifier are prose. Basis: AC-06. Reason: existing reviews relabel the evidence of closed findings and add notes to the decision audit. Alternatives: require `Evidence` and refuse other bullets.
- D-04 — Required structure: `implementation.md` has no required section and the backlog front no required header. Basis: AC-04, AC-08. Reason: the template says to drop sections that do not apply, and this repository's front has no header. Alternatives: require them.
- D-05 — The `execution.md` skeleton now carries `None` instead of example rows. Basis: AC-05, AC-10. Reason: a fresh change record would otherwise fail on rows that only `code` fills. Alternatives: exempt them from the marker check.
- D-06 — Records of delivered items that do not follow the formats were not rewritten. Basis: spec Scope (no migration). Reason: they warn through their item and fail only when checked directly. Alternatives: none.
- D-07 — T016-02 and T016-03 share one commit, which also adds the new artifact kinds to `docs/specs/cli-contract.md` (a T016-04 path). Basis: T016-02 gate. Reason: both change one function, and the contract test compares the kinds with `sdlc.py`. Alternatives: split the hunks by hand.
- D-08 — Existing test fixtures were extended to follow the new format; no test was removed. Basis: AC-09. Reason: minimal drafts are now refused. Alternatives: none.
- D-09 — No template file changed, although T016-01 and T016-04 list them. Basis: Technical decision. Reason: nothing needed to change. Alternatives: annotate templates.

## Pending items

- None
