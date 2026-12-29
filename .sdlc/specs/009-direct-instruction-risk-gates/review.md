# REVIEW — Instruction-driven change with risk gates


**Source:** [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-23 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** 0 open `critical`/`major`/`minor` `R-NN`, 0 open blocking `P-NN`; one advisory `P-01` (AC-02b part not verified live, authorized exception); round live runs predate the simplification; awaiting user acceptance.

## Baseline and limits

- **Re-audit (2026-12-23):** the first audit (`HEAD` f6aeed2, 59 tests) is superseded. After it the user simplified the round (spec and plan re-approved: `spec.md` `Approved commit: 0ea8842`, `plan.md` `Approved commit: b63328d`) and Code realigned T009-01, T009-04, T009-05, T009-07 and T009-09. This audit is against the current contract; evidence from the first audit is marked inherited.
- **Contract:** `sdlc check 009 --stage review` returned OK: both artifacts `approved`, no post-approval contract-body diff, neither blocked nor cancelled.
- **Branch and diff:** local branch `feature/009-direct-instruction-risk-gates`, `HEAD` 4c60357; the only working-tree change is this `review.md` (untracked). Examined `Base commit fdcf1f5..HEAD`: 28 delivery commits, 16 changed files (`sdlc evidence 009`, dry-run; its `Approved commit` shows the plan's b63328d, the spec's is 0ea8842). Since the first audit: 9 commits, 10 files (`sdlc.py`, `tests/test_sdlc.py`, `change.md`, `SKILL.md`, README, docs page, CHANGELOG and the three SDLC artifacts). Publication was not proven and was not required: Review looked only at local state, and the project context forbids pushing without a request.
- **Execution:** `Mode: direct`, `Status: PENDING`. `PENDING` is explained by `## Pending items` (AC-02b part; the user's acceptance), not by unfinished tasks. D-01 to D-09 are recorded as approved on 2026-12-23. Every task T009-01 to T009-10 has a commit in `## References`.
- **Out-of-scope check:** every changed file is in the `Write paths` of T009-01 to T009-09 (`sdlc.py`, `tests/test_sdlc.py`, `templates/execution.md`, `templates/review.md`, `guidelines/change.md`, `commands/code.md`, `commands/review.md`, `SKILL.md`, `workflow.md`, `README.md`, `docs/index.html`, `CHANGELOG.md`), plus `execution.md` and the tool-written `.sdlc/index.md`. `commands/code.md` and `commands/review.md` changed only by the reference to `change.md` and the `<ID>` wording (read in the diff). No file outside scope.
- **Convention check:** `sdlc.py` stays standard-library only and all Git calls stay in `run_git` (`subprocess` appears only there). `schema_version` unchanged. The Git subcommands now listed in `SKILL.md` limits are `rev-parse`, `status`, `show-ref`, `show`, `log`, `diff`, `add`, `commit`, `checkout -b`, `merge`, `for-each-ref`, `ls-tree`, `fetch origin`; `merge-base`, `rev-list`, `remote get-url` and `checkout -B` are gone, matching the simplified plan.
- **Tests run now (2026-12-23, Linux):** `python3 -m unittest tests/test_sdlc.py` → 55 tests, OK (was 59: the recreate, spelling and integration-deduction tests went with the simplification). `python3 tools/skill-security-gate.py` → PASSED (1 finding, `AST4`, approved).
- **Direct observation now:** in a throwaway clone of the branch (the real tree is untouched), `sdlc new change --id` dry-runs refuse `a..b`, `a.`, a 17-character ID and the used ID `009`; `-a` is refused by the argument parser; `PROJ-123` and `v1.2_a` are accepted. `sdlc round 007` reports `on origin/main, last round on feature/007-…`, with `continue` and `new: change/007-r2 from origin/main`. `check 007 --stage code --round` is OK.
- **Inherited evidence (not rerun):** live runs A1, B1, B2, C1, D2, E1, E2, F3, F4 and the AC-10 verification in an interactive session, recorded in `execution.md` `## Checks`; those that exercised rounds (A1, E1, F3) predate the simplification, so the branch question and the `recreate` warning they show are superseded by the current `change.md` section 5 (transcripts in `/home/paulo/Projetos/sdlc-lite-live-proof/runs/`, outside this repository). Review did not replay them or read the transcripts. The agent-behavior criteria therefore rest on the record; the only direct check by Review was the CLI and the text of the guidelines.
- **Not run:** the stage `review` of the new mode was not exercised against a round on a delivered item (it was exercised by E2 in the live runs).

## Verified requirements

- **AC-01 (T01, T07):** `new change` creates the record, `check --stage code` passes without approval. Agent side: B1 and B2 in `execution.md`.
- **AC-02, AC-02c (T07):** rules in `change.md`; dispatch exception stated in `SKILL.md`. Agent side: A1 and D2.
- **AC-02b (T07):** the warning before any change and the choices are covered by A1, D2 and F1 to F3. **The part about a trigger discovered during implementation was never produced live** (see `P-01`).
- **AC-03, AC-03b, AC-03c, AC-03d (T03 to T06):** AC-03c now means two cases (from the base, or continue on the latest round's branch); `round` reports `on_base`, the last-round branch and the next round, and any Git failure shows Git's own error. Covered by unit tests (55 pass), the direct `round 007` observation and A1/E1/E2. Tool side of the `Pending round:` marker and the `complete` → `open` transition is documented in the frozen table of `workflow.md`.
- **AC-04:** verified directly (see Baseline); `new --id` accepts and refuses as specified. The new part (fetch first, next `NNN` counts item folders on local and `origin` branches, an ID on another branch counts as used and the refusal names it) is covered by unit tests; Review did not exercise it against a real remote.
- **AC-05, AC-06:** covered by tests; `Relates to:` read, validated and written.
- **AC-07:** C1 (`major` for an out-of-scope file), E2 (clean `pass`) and F4 (recorded `none` contradicted by the diff) in the record; rules in `change.md` section 8.
- **AC-08:** unit tests pass; spec and bug flows unchanged in `commands/` diff.
- **AC-09:** security gate passed. README, docs page, `SKILL.md` and `workflow.md` each carry `Pending round:`, `Relates to:`, `.sdlc/changes` and `change.md`; the CLI limits (the `round` fetch without `--apply` and the added Git subcommands) are in `SKILL.md` (the `round` row and the Git/network limits, updated to the simplified round); change-mode rules sit only in `change.md` (referenced from `code.md` and `review.md`).
- **AC-10:** question rules in `change.md`; verified by the user on the agent's own screen (recorded in `## Checks`).
- **Risk triggers:** the spec declares only the public contract change and records the choice. The diff matches that declaration (no schema change, library swap, security or irreversible operation). `Alternatives` was present, as the trigger requires.

## Findings

None.

## Decision audit

- **P-01 — AC-02b part not verified live.** **Status:** open. **Source:** `execution.md` `## Pending items` and `## Acceptance criteria` (Pending). **Criterion:** AC-02b, second half (a trigger discovered during implementation gets the same warning before that part). **Impact:** the rule exists in `change.md` section 2 but no live run proved the agent follows it. A regression would show up only in use. **Classification:** non-blocking. **Correction:** none required; the user authorized this exception on 2026-12-23 and `execution.md` does not mark it verified. **Re-audit:** on the next live run that produces a mid-implementation discovery, record it.
- **D-01 to D-09:** each deviation was checked against the spec. The record says the user approved each one on 2026-12-23; Review has no independent evidence of that approval beyond `execution.md`. None conflicts with an acceptance criterion, a project convention, or a business criterion. D-01 (branch deduced from the folder name, with `BRANCH_NOT_FOUND`) and D-06 (item search on other branches) change behavior the spec left open, within AC-03c and AC-01. D-03 (round mode warnings) matches AC-03d. All consistent, none is a business or technology decision made by Code beyond what the user approved.
- **POC:** `git branch --list 'poc/*'` returned nothing; no POC code in the delivery.

## Conclusion

The delivery implements the approved contract. The first audit's `pass` stands under the simplified contract. Gates run now pass: 55 unit tests and the SkillSpector gate. The diff stays inside the approved scope and `Write paths`. The CLI behaves as specified on the cases Review checked directly. Open items: no `R-NN`, and one non-blocking `P-01` (the discovered-mid-implementation half of AC-02b is unverified, with the user's authorization on record). Limits: the agent-behavior criteria rest on recorded live runs that Review did not replay, and nothing was verified on a remote. The live runs that exercised rounds ran before the simplification and were not repeated; current round behavior rests on unit tests and the direct `round 007` observation.

`Result: pass` completes the review audit only. It does not close, merge, publish or accept the delivery. Final acceptance belongs to the user.
