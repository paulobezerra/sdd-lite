# REVIEW — Doc command

**Source:** [spec.md](spec.md) · **Date:** 2026-12-26 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** R-01 (`critical`), R-02 and R-03 (`minor`) closed, no open finding, no `P-NN`; awaiting user acceptance

## Baseline and limits

- **Contract:** `spec.md`, `Approved commit: a14f243`; `sdlc check --stage review` passed. No `plan.md`.
- **Delivery:** branch `feature/011-doc-command`, `f1d6926..3638920`; before this file was written, `review.md` was the only untracked file. `Mode: direct`, `Status: SUCCESS`. Publication was not checked and is not claimed.
- **Scope:** the changed files are the declared `Write paths` plus `execution.md`. The corrections touched only `commands/doc.md`, `scripts/sdlc.py`, `tests/test_sdlc.py`, and `execution.md`. Nothing out of scope.
- **Run now (2026-12-26, Linux):** `python3 -m unittest tests/test_sdlc.py` (95 tests, pass); `python3 tools/skill-security-gate.py` (pass, only the approved `AST4`); `git diff --check f1d6926..HEAD` (pass); live `doc` twice in each of 3 copies of a throwaway Portuguese CLI (one `todo.py`), Haiku, headless, using a copy of this repository's skill.
- **Inherited, not rerun:** from the first audit, unknown ID and unlocatable area; from `execution.md`, `doc <id>`, `doc <area>` on an existing area, ambiguous ID, item whose behavior is not in the code, manual-text preservation, decision records, orphan report.

## Verified requirements

All criteria belong to T011-01.

- **AC-01, AC-02, AC-03:** `doc.md` sections 1 and 2 require content from the current code and forbid copying items. Live evidence inherited.
- **AC-04:** met for the repeated run: in 3 of 3 trials the second whole-project run added, changed, and removed no file. Manual-text preservation inherited.
- **AC-05:** unknown ID and unlocatable area from the first audit; the other two cases inherited from `execution.md`.
- **AC-06:** run now: no decision record for the JSON storage, which has no recorded reason. Writing one from a recorded decision is inherited.
- **AC-07:** run now: only `docs/` and `.sdlc/keywords.properties` appeared.
- **AC-08:** met. Both gates pass; `doc` is listed as recorded in the first audit, in files the corrections did not touch.
- **AC-09:** run now: the first run covered `add`, `done`, `list`, storage, invalid position, and usage errors in all 3 trials, and reported crashes as undocumented defects. Orphan report inherited.
- **AC-10, AC-11:** met, including the R-02 and R-03 cases, by the new tests.
- **AC-12:** run now: the keyword file was created in Portuguese, the capability files passed `check`, and the second run left it unchanged. Missing or empty key covered by tests.
- **Risk triggers:** public contract change, declared, with `Alternatives` present.

## Findings

- **R-01 — A repeated whole-project `doc` adds a file with no code change.** **Severity:** critical. **Status:** closed (2026-12-26, `44f2c58`). **Original evidence:** three of three later runs on unchanged code added a new file for the usage error path the first run had left out. **Correction:** `commands/doc.md` requires the first run to cover every observable behavior, gives usage and error paths to the capability they serve, and excludes unhandled crashes. **Verification:** run now, 3 of 3 second runs wrote nothing.
- **R-02 — `<!--` inside inline code hides the rest of the line.** **Severity:** minor. **Status:** closed (2026-12-26, `d97dfda`). **Verification:** `test_comment_marker_in_inline_code_hides_nothing` passes, and a real comment still hides its text.
- **R-03 — A second `## Requirements` section is not checked.** **Severity:** minor. **Status:** closed (2026-12-26, `4485836`). **Verification:** `test_repeated_required_section_is_refused` passes for capability and decision files.

## Decision audit

None. D-01 to D-05 are consistent with the criteria and conventions: D-05 is instruction wording needed for AC-04, and a crash is still reported under AC-09. No POC branch content was involved.

## Conclusion

`pass`, awaiting user acceptance. The live evidence is one small project and one model: it does not show how often a repeated run stays unchanged on large codebases or with other models. No feature PR draft preference is saved, so no `pr.md` was written.
