# Code execution record — 011-doc-command

**ID:** 011-doc-command · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** a14f243
- **Base commit:** f1d6926
- **Delivery commits:**
  - 1886ae9: feat(T011-01): add doc command for living documentation
  - 0c7c182: docs(T011-01): record execution
  - 44f2c58: fix(R-01): make the first doc run cover every observable behavior
  - d97dfda: fix(R-02): keep text after a comment marker in inline code
  - 4485836: fix(R-03): refuse a repeated required section
- **Changed files:**
  - `.sdlc/specs/011-doc-command/execution.md`
  - `CHANGELOG.md`
  - `README.md`
  - `docs/index.html`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/agents/openai.yaml`
  - `skills/sdlc-lite/commands/doc.md`
  - `skills/sdlc-lite/guidelines/workflow.md`
  - `skills/sdlc-lite/keywords.properties`
  - `skills/sdlc-lite/scripts/sdlc.py`
  - `skills/sdlc-lite/templates/capability.md`
  - `skills/sdlc-lite/templates/decision.md`
  - `tests/test_sdlc.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T011-01 | `python3 -m unittest tests/test_sdlc.py` with the new tests, before the change | fail | 1 | Expected red: `check` did not accept files under `docs/` (2 failures, 29 errors) |
| T011-01 | `python3 -m unittest tests/test_sdlc.py` (93 tests) | pass | 0 | |
| T011-01 | `python3 tools/skill-security-gate.py`, first run | fail | n/a | `EA2` on `commands/doc.md`: "without asking for confirmation" (D-01) |
| T011-01 | `python3 tools/skill-security-gate.py` (only the approved `AST4`) | pass | 0 | |
| T011-01 | `git diff --check` | pass | 0 | |
| T011-01 | Live `doc` twice on a throwaway Portuguese project (`claude -p`, Haiku): keyword file created, four capabilities pass `check`, second run changes nothing and keeps the keyword file (AC-12, AC-04) | pass | 0 | |
| T011-01 | Live on a throwaway copy of this repository: `doc 007` and `doc security gate`; behavior changed after delivery is described as it is now; no spec content copied; only `docs/` files written, nothing committed (AC-01, AC-02, AC-03, AC-06, AC-07) | pass | 0 | |
| T011-01 | Live: stale requirement and manual text injected, then `doc 007` (stale one corrected, manual text kept, no duplicate) (AC-04) | pass | 0 | |
| T011-01 | Live: unknown ID, unknown area, ambiguous ID, item whose behavior is not in the code: reason given, nothing written (AC-05) | pass | 0 | |
| T011-01 | Live: `doc` on the whole copy with an orphan capability file: files created and updated, undocumented parts listed, orphan reported and kept (AC-09) | pass | 0 | |
| T011-01 | Live: `doc 007` repeated with no behavior change, first wording of `doc.md` | fail | 0 | Two files edited, one of them rewording a correct sentence (AC-04; D-04) |
| T011-01 | Live: whole-project `doc`, first wording of `doc.md` | fail | 0 | A scanner exception was recorded as a hard-to-reverse decision (AC-06; D-04) |
| T011-01 | Live rerun after D-04: `doc 007` writes nothing; whole-project `doc` adds one missing requirement, rewords nothing, and records no decision | pass | 0 | |
| R-01 | Live: `doc` twice on a 30-line throwaway Portuguese CLI (Haiku), 2 trials with the previous wording | pass | 0 | |
| R-01 | Same, 3 trials, first wording of the fix: no file added; one second run added a requirement for `add ""` (AC-04) | fail | 0 | 1 of 3 second runs edited a file with no code change |
| R-01 | Same, 5 trials, second wording: no file added; one second run added a requirement for an unhandled traceback (AC-04) | fail | 0 | 1 of 5 second runs edited a file with no code change |
| R-01 | Same, 5 trials, final wording: second run writes nothing in all 5 (AC-04) | pass | 0 | |
| R-02 | New test in `tests/test_sdlc.py`, before the change | fail | 1 | Expected red: a line with `<!--` in inline code was refused |
| R-02 | `python3 -m unittest tests/test_sdlc.py` (94 tests) | pass | 0 | |
| R-03 | New test in `tests/test_sdlc.py`, before the change | fail | 1 | Expected red: a repeated section passed `check` |
| R-03 | `python3 -m unittest tests/test_sdlc.py` (95 tests) | pass | 0 | |
| R-01, R-02, R-03 | `python3 tools/skill-security-gate.py` (only the approved `AST4`) | pass | 0 | |
| R-01, R-02, R-03 | `git diff --check` | pass | 0 | |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12
- **Pending:** None

## Spec deviations

- D-01 — `doc.md` says the no-argument request "already covers all" capabilities instead of "without asking for confirmation". Basis: AC-09, AC-08. Reason: the security gate flagged the phrase (`EA2`); the behavior is unchanged and the command still writes documentation files only. Alternatives: a user-approved scanner exception.
- D-02 — `sdlc check` matches the keywords case-sensitively, as whole words, after Unicode NFC; a requirement needs at least one scenario holding both WHEN and THEN words; decision file names are ASCII; the capability file name is not checked. Basis: AC-10, AC-11. Reason: AC-10 and AC-11 list the refusals, and only the decision file name is among them. Alternatives: require every scenario to be complete; check capability names.
- D-03 — `.sdlc/keywords.properties` replaces the skill's file as a whole, with no per-key fallback. Basis: AC-12. Reason: a missing key must be an error, never a silent pass. Alternatives: none.
- D-04 — After the live runs, `doc.md` limits edits of an existing file to contradicted, removed, or missing behavior, and states that coding conventions and scanner exceptions are reversible. Basis: AC-04, AC-06. Reason: the two failed rows in Checks. Alternatives: none.
- D-05 — Beyond the text of R-01's correction, `doc.md` also says that an input or edge case a true requirement already governs is not a missing behavior, and that an unhandled crash gets no requirement and is only reported. Basis: AC-04, R-01. Reason: the two failed R-01 rows in Checks. Alternatives: none.

## Pending items

- None

Limits of the live evidence: one run per scenario with one model (Haiku), in headless mode, so questions to the user were seen as final answers, not as an interactive question. On a large codebase, a later whole-project run may still add a requirement for behavior an earlier run left out; after D-04, the reruns reworded nothing.

Limits of the R-01 evidence: one small project and one model (Haiku), headless; the previous wording did not fail in the 2 trials run here, so the red evidence for the added-file symptom is the one in `review.md`. R-02 and R-03 are `minor` and were corrected at the user's request.
