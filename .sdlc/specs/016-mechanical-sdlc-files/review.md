# REVIEW — Mechanical and validated `.sdlc/` files

**Source:** [spec.md](spec.md) · **Date:** 2026-12-28 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** pass with 2 open `minor` findings (0 `critical`, 0 `major`, 0 blocking `P-NN`); awaiting user acceptance

<!-- Keep all section headings, header keys, Status values (`open | corrections pending | complete`), Result values (`pass | changes_requested | blocked`), Self-review values (`yes | no | unknown`, never inferred), Severity values (`critical | major | minor`), and structural markers (`Verdict`, `AC-XX`, `R-NN`, `P-NN`, `Risk triggers`, etc.) fixed in English; write prose in the project's configured artifact language. -->

## Baseline and limits

- **Contract:** `spec.md`, `Approved commit: e14e698`, intact (`sdlc check 016 --stage review` passes with both the installed and the delivered `sdlc.py`). No `plan.md`.
- **Branch and commits:** `feature/016-mechanical-sdlc-files` in the worktree `../sdlc-lite-016`, diff `2459696..03293e8` (`2911b26`, `5dda1c7`, `c3c2b5a`, `03293e8`). The branch holds `origin/main` (`6d9fa11`). Only the untracked `.idea/` is in the working tree and is not part of the delivery.
- **Publication:** not proven; there is no `origin/feature/016-mechanical-sdlc-files` reference.
- **Execution record:** `Mode: direct`, `Status: SUCCESS`; delivery commits and changed files match Git. No pending items. The "expected red" runs in `## Checks` were not repeated here.
- **Scope:** every changed file is inside the declared write paths; D-07 (one commit for T016-02 and T016-03, touching `docs/specs/cli-contract.md`) stays inside their union. No existing artifact of another item was modified. No `poc/…` code in the delivery.
- **Checks run in this review (2026-12-28, host):** `python3 -m unittest tests/test_sdlc.py` pass (114 tests); `python3 tools/skill-security-gate.py` pass (only the approved `AST4`); `sdlc check` on `project-context.md`, `implementation.md`, `backlog/improvements.md`, and `docs/specs/cli-contract.md` pass; command-line probes in temporary projects (skeletons, refusals, approval, evidence, round, change record, POC, PR draft, front).
- **Test retention:** the new tests protect command behavior; the table and template agreement test is required by the spec's technical decision. No earlier test was removed.
- **Limits:** no real agent ran `init` to `review` with the new instructions; `docs/index.html` was read as a diff, not rendered.

## Verified requirements

- **AC-01:** observed. `new` creates each of the seven kinds with `--apply`, with headers and date filled; tests cover the dry run.
- **AC-02:** observed. Existing target, missing item, wrong item type, and unknown kind are refused.
- **AC-03:** observed in the diff of `commands/` and `guidelines/poc.md`: each produced file starts from `new`, or `evidence` for `execution.md`.
- **AC-04:** observed. Missing headers and sections and invalid fixed values fail and name the file.
- **AC-05:** observed. Unfilled markers fail with line and marker; `<ID>` in a code span and `Vec<String>` pass; POC parts follow `Status`.
- **AC-06:** observed for the item types, with the gaps in R-01 and R-02.
- **AC-07:** observed in `README.md`, `docs/index.html`, `guidelines/workflow.md`, and the backlog template.
- **AC-08:** observed. Existing tests pass, the project files and the front pass `check`, and no existing artifact changed.
- **AC-09:** observed in tests and probes: a draft with a new finding is refused and nothing changes.
- **AC-10:** observed. Approved items and rounds get `warnings` with `ok` true; a direct check of a file without approval fails outside a round.
- **Risk triggers:** `data schema change` is declared and `Alternatives` is present; no other trigger applies to the diff (`--json` changes are additions).

## Findings

- **R-01 — An empty field passes when a label with `/` or `-` follows it.** **Severity:** minor. **Status:** open. **Evidence:** `field_value` in `skills/sdlc-lite/scripts/sdlc.py` ends a value only at a label of letters and spaces; a plan task with an empty `Acceptance` followed by `TDD/characterization`, and an open blocking point with an empty `Correction` followed by `Re-audit`, both return no finding. **Impact:** those two empty fields are accepted (edge of AC-06). **Correction:** allow `/` and `-` in the label that ends a value. **Acceptance and test:** both cases report the empty field.
- **R-02 — The `Status` of a finding or point is not validated.** **Severity:** minor. **Status:** open. **Evidence:** a review with `R-01` `Status: banana` and `P-01` `Status: pending` passes `sdlc check`. **Impact:** a misspelled open status is treated as closed, so the other required fields are not asked for. **Correction:** accept only the values in use (`open`, `resolved`, `closed`) and name them in the finding. **Acceptance and test:** an unknown value fails; the three values pass.

## Decision audit

None

## Conclusion

The delivery meets the approved spec. **Result: pass**, with the advisory findings R-01 and R-02, rated `minor` because both need an unusual file to happen and break no main path. `pass` completes the review audit only; it does not close or accept the delivery, and final acceptance belongs to the user. Nothing was committed or pushed. No PR draft was prepared: the project context saves no enabled `Feature PR drafts` preference.
