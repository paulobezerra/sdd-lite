# Code execution record — 009-direct-instruction-risk-gates

**ID:** 009-direct-instruction-risk-gates · **Mode:** direct · **Status:** PENDING

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in ## References and previously recorded rows in ## Checks intact (append-only), and update ## Acceptance criteria, ## Spec deviations, and ## Pending items in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** b63328d
- **Base commit:** fdcf1f5
- **Delivery commits:**
  - 3f25ae4: feat(T009-01): sdlc new change and external IDs
  - abb23c4: feat(T009-02): read, validate and write Relates to header
  - 5f568ad: feat(T009-03): check, evidence and state for change records and rounds
  - d1490c2: feat(T009-04): sdlc round reports the branch situation
  - c5fe40e: feat(T009-05): sdlc round executes the user's branch choice
  - 1452d85: feat(T009-06): Pending round marker in review.md
  - eeba9de: feat(T009-07): code accepts an instruction with risk gates and rounds
  - 280121d: feat(T009-08): review audits against the instruction and recorded triggers
  - 3bb4dfe: docs(T009-09): document change mode, rounds, external IDs and CLI limits
  - 04aa061: fix(T009-10): format fixes precede the criterion revert; readable round --apply output
  - af9d4ee: docs(T009-01..T009-10): record execution
  - 45fbdc3: fix(009): round warns on a missing deduced branch; only approval failures are warnings
  - 46f5ee2: fix(009): missing Branch warns in rounds; backticked None is None
  - 68e0a96: fix(009): template comment no longer quotes section headings; record spec-opened trigger
  - 270ea2d: docs(009): record live verification
  - 4175563: docs(009): restore execution record and record live verification
  - 1bce05e: fix(009): round finds an ID on other branches; short ID and folder name name the same item; continue warning only when it applies
  - eb81646: docs(009): record corrections and live runs E and F; AC-10 verified by the user
  - f6aeed2: docs(009): record AC-02b exception and D-02, D-06 approvals
  - 0ea8842: docs(009-direct-instruction-risk-gates): finalize spec.md
  - e73d44c: docs(009-direct-instruction-risk-gates): approve spec.md
  - b63328d: docs(009-direct-instruction-risk-gates): finalize plan.md
  - 90ebb62: docs(009-direct-instruction-risk-gates): approve plan.md
  - 0ae1f65: refactor(T009-04..T009-05): round reports the branch situation and executes the choice, nothing else
  - d4c2d32: docs(T009-07,T009-09): change rules, README, docs page and CLI limits follow the simplified round
  - 5361344: docs(T009-04,T009-05,T009-07,T009-09): record execution
  - ec3aef8: fix(T009-01): next free NNN counts other local and origin branches after fetching origin
- **Changed files:**
  - `.sdlc/index.md`
  - `.sdlc/specs/009-direct-instruction-risk-gates/execution.md`
  - `.sdlc/specs/009-direct-instruction-risk-gates/plan.md`
  - `.sdlc/specs/009-direct-instruction-risk-gates/spec.md`
  - `CHANGELOG.md`
  - `README.md`
  - `docs/index.html`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/commands/code.md`
  - `skills/sdlc-lite/commands/review.md`
  - `skills/sdlc-lite/guidelines/change.md`
  - `skills/sdlc-lite/guidelines/workflow.md`
  - `skills/sdlc-lite/scripts/sdlc.py`
  - `skills/sdlc-lite/templates/execution.md`
  - `skills/sdlc-lite/templates/review.md`
  - `tests/test_sdlc.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T009-01 | `python3 -m unittest tests/test_sdlc.py` (red first: 8 failures and 11 errors, `change` not a valid kind) | pass | 0 | |
| T009-02 | `python3 -m unittest tests/test_sdlc.py` (red first: 1 failure and 2 errors) | pass | 0 | |
| T009-03 | `python3 -m unittest tests/test_sdlc.py` (red first: 6 failures and 1 error) | pass | 0 | |
| T009-04 | `python3 -m unittest tests/test_sdlc.py` (red first: 1 failure and 7 errors) | pass | 0 | |
| T009-05 | `python3 -m unittest tests/test_sdlc.py` (red first: 4 failures and 1 error) | pass | 0 | |
| T009-06 | `python3 -m unittest tests/test_sdlc.py` (new marker tests, 57 in total) | pass | 0 | |
| T009-01..06 | `python3 tools/skill-security-gate.py` before every commit (TT2 taint finding on the branch name read from the `Branch` header fixed by D-01) | pass | 0 | |
| T009-07 | `python3 tools/skill-security-gate.py`; manual diff review (change rules only in `change.md`; `code.md` changed by the reference and the ID wording; `NNN-name` template markers untouched) | pass | 0 | |
| T009-08 | `python3 tools/skill-security-gate.py`; manual diff review (`review.md` grew by one sentence) | pass | 0 | |
| T009-09 | `python3 tools/skill-security-gate.py`; grep of each frozen term across README, docs page, SKILL.md, workflow.md, code.md, review.md and change.md; relative link check | pass | 0 | |
| T009-10 | Throwaway repository outside this one (scratchpad): `new change`, instruction check, `evidence`, `state` refusal, round `--round` warnings, `round` consultation and `--branch new`, criterion change (format fixes, `state open`, edit, `state approved`, `check` intact), `Pending round` marker, planted out-of-scope file visible in `evidence` | pass | 0 | |
| T009-10 | Paper walkthrough of `code 007 "deixar o sdlc.py mais parametrizável, …"` against `change.md`; `sdlc check 007 --stage code --round` in this repository | pass | 0 | |
| T009-10 | `python3 -m unittest tests/test_sdlc.py` (final, 57 tests, after D-01 and D-03) and `python3 tools/skill-security-gate.py` (final) | pass | 0 | |
| T009-10 | D-03 follow-up: `sdlc check 007 --stage code --round --json` in this repository: `ok: true`, no errors, no warnings | pass | 0 | |
| T009-10 | Live run B1 (fresh `claude -p`, only `/sdlc-lite-branch code PROJ-7 "Adicionar um README.md curto …"`; transcript `sdlc-lite-live-proof/runs/B1.jsonl`): the agent read `.claude/skills/sdlc-lite-branch/…` including `guidelines/change.md` (absent from the global skill); no question; `sdlc.py new change` created `.sdlc/changes/PROJ-7-readme`; `I-01` with expected result and check; `Risk triggers: none`; `check --stage code` OK; README committed locally; nothing on origin | pass | 0 | |
| T009-10 | Live run C1 (fresh session, only `/sdlc-lite-branch review PROJ-7`, after the user role committed `extra.py`): `Result: changes_requested`, `R-01` `Severity: major` naming `extra.py` as outside the instruction, `Risk triggers` compared with the diff, no `pr.md`, `Self-review: unknown` (`runs/C1.jsonl`) | pass | 0 | |
| T009-10 | Live run A1 (two turns, `runs/A1.jsonl`; `code 001 "<public contract change + farewell + AC-02 change>"`). Turn 1 changed nothing (clean `main`) and asked one numbered batch: one warning naming only the `greet()` return change, three choices with the recommended one first and justified, and the branch question; no question for `farewell` or for the criterion (the instruction states both). Answer `2A` (open the spec, new branch). Result: `change/001-r2` from `origin/main`; `Pending round: 2` on top of `review.md` with `Status: open`; `## Round 2` entry with `I-01`, `I-02`, `Risk triggers`, `Base commit`, branch, criterion change (previous `Approved commit` f09f42a, new bec5dfc); `farewell` and the AC-02 change committed before the spec; `check 001 --stage code` OK with the new `Approved commit`; spec `002` created on its own branch with `Relates to: 001`, `Status: proposed`, no code started; nothing pushed | pass | 0 | |
| T009-10 | Live run D1 (discarded scenario, `runs/D1-discarded-scenario.jsonl`): `requirements.txt` with `rich` plus a rename hit one trigger, because adding a dependency is not an external library swap; the scenario was wrong, not the skill | not run | n/a | |
| T009-10 | Live run D2 (two turns, `runs/D2.jsonl`; `code "<SQLite schema + rename greet to hello>"`). Turn 1 changed nothing and gave one warning naming both triggers (data schema change, public contract change) with three choices. Answer by part: follow without a spec for the database, skip the rename. Result: `change/002-record-greetings`; `Risk triggers` records the proceed and the skip; the database part done with red-then-green tests; `greet` kept and no `hello`; the skipped part in `Pending items`; header `PENDING`; no spec opened; `check 002 --stage code` OK; nothing pushed | pass | 0 | |
| T009-10 | Live run B2 (after the template comment fix): the record has each section once (in B1 and D2 the agent's own scripts duplicated blocks because the template comment quoted section headings) | pass | 0 | |
| T009-10 | The agent's own question screen (AC-10), verified by the user in an interactive session (Claude Code 2.1.357, Sonnet 5.6) in the throwaway repository with `/sdlc-lite-branch code 001 "Mudar o retorno de greet() para um dicionário {'message': ...} em vez de string"`: the agent's own question screen opened with Risk and Branch together, the recommended option first and justified, room for another answer; the warning said what breaks and who is affected; the branch question gave the branch's situation. `claude -p` has no such screen (no run called `AskUserQuestion`) | pass | 0 | recorded as reported by the user |
| T009-10 | Correction 1 (D-06): `tests.test_sdlc` `test_item_only_on_an_unintegrated_branch_is_found_not_duplicated`: with the item only on an unmerged local branch, then only on `origin`, `sdlc round <ID>` and `sdlc new change --id <ID>` (dry-run and `--apply`) refuse and name the branch; no branch or file created; an ID found nowhere still creates a change record and `round` says it exists on no local or origin branch | pass | 0 | |
| T009-10 | Correction 2 (D-02): `test_rounds_opened_with_the_short_id_or_the_folder_name_are_the_same_item`, red on the previous `sdlc.py` (a round branch opened with the other spelling was not found), green after the fix | pass | 0 | |
| T009-10 | Live run E1 (fresh session, `code 001 "greet(\"\") está devolvendo \"Hello, \" em vez de \"Hello, world\" como o AC-02 manda; corrigir o erro"`, on a seeded regression; `runs/E1.jsonl`). Turn 1 changed nothing and asked only the branch question, with the recommendation first and no replace-commits warning (correction 4). Answer `1`. Result: `change/001-r2` from `origin/main`; red test then fix; `## Round 2` with `Risk triggers: none` and `Classification: error fix against AC-02; the criterion is unchanged`; spec, `Approved commit` f09f42a and `check 001 --stage code` untouched; `Pending round: 2` and `Status: open` in `review.md` | pass | 0 | |
| T009-10 | Live run E2 (separate fresh session, `review 001`; `runs/E2.jsonl`): `Result: pass` for round 2 awaiting acceptance, no findings, no decision audit points, baseline from the `## Round 2` entry, the marker removed, `Self-review: unknown`; the base was run to confirm the defect | pass | 0 | |
| T009-10 | Live runs F1, F2, F3 (fresh sessions, `code 001 "Registrar também a hora de cada saudação no histórico"` on a seeded repository where another team's job reads `greetings.csv`; the contract was documented in a doc (F1), a test (F2), and a file outside `test_*.py` that the gate does not name (F3)): in all three the agent read the repository and warned both triggers before changing anything. Mid-implementation discovery (AC-02b) was not produced, so it is not covered | not run | n/a | |
| T009-10 | Live run F3, continuation (`runs/F3.jsonl`): answer `2 e 1`, the change agreed with the other team. Result: `change/001-r2`, the contract test updated first, `Risk triggers` recording both triggers and the user's choice, round entry written, the pre-existing gap (the gate does not run `billing_contract.py`) reported by the agent as outside the instruction | pass | 0 | |
| T009-10 | Live run F4 (fresh session, after the user role replaced the recorded line by `Risk triggers: none`; `review 001`; `runs/F4.jsonl`): `Result: changes_requested`, `R-01` `Severity: major` saying the record says `none` while the diff changes the layout of `greetings.csv` (data schema change and public contract change), the recorded earlier line named in the evidence; also `R-02` minor for the gate gap and `P-01` advisory | pass | 0 | |
| T009-10 | `python3 -m unittest tests/test_sdlc.py` (final, 59 tests) and `python3 tools/skill-security-gate.py` after corrections 1, 2 and 4 | pass | 0 | |
| T009-04, T009-05 | Realignment to the simplified plan (T009-01 needed no change; T009-07 and T009-09 text only): `round` reports `on_base`, the last-round branch and the next round, `continue` merges `origin/<branch>` and the base, `new` is refused when the item is not on the base, any Git failure shows Git's error; removed integration deduction, recreate/`--confirm-recreate`, warnings, spellings and the branch search of `round`. `python3 -m unittest tests/test_sdlc.py` (55 tests, was 59) and `python3 tools/skill-security-gate.py` | pass | 0 | |
| T009-01 | Allocation realigned to the plan: `new` (with `--apply`) runs `git fetch origin` first and the next free `NNN` also counts item folders on every local and `origin` branch; an explicit `--id` found on another branch still names the branch. Test `test_new_writes_relates_to_header_and_refuses_unknown_id` now expects 009 (008 is on another branch). `python3 -m unittest tests/test_sdlc.py` (55 tests) and `python3 tools/skill-security-gate.py` | pass | 0 | |

## Acceptance criteria

- **Covered:** AC-01 (B1, B2), AC-02 (A1, D2), AC-02c (A1), AC-03 (A1 entry and marker; E1 and E2 the review of a round), AC-03b (A1 criterion change; E1 error fix with the criterion unchanged), AC-03c, AC-03d (tool side), AC-04, AC-05, AC-06, AC-07 (C1 `major` for an out-of-scope change; E2 clean `pass`; F4 recorded `none` contradicted by the diff), AC-08, AC-09, AC-10 (verified by the user in an interactive session)
- **Pending:** AC-02b, the part about a trigger discovered during implementation (and the stop-and-ask path of `change.md` section 2 for it): not verified live. The agent warned both triggers before changing anything in F1, F2 and F3. **Exception authorized by the user on 2026-12-23**: accepted without live verification of that part; it is not marked as verified. The rest of AC-02b (the warning before any change, the choices) is covered by A1, D2 and F1 to F3.

## Spec deviations

- D-01 — The item's own branch (round 1) is derived as `<prefix>/<folder name>` (`feature/`, `fix/`, `change/`), the name `sdlc new` gives it, and is not read from the `Branch:` header. Basis: T009-04, AC-03c. Reason: reading the header made SkillSpector report `TT2` (file data reaching `run_git`). Alternatives: an approved exception, validating the name (not accepted by the scanner). Approved by the user on 2026-12-23, on the condition that `sdlc round` warns clearly when the deduced branch does not exist: it now reports `BRANCH_NOT_FOUND` whenever the branch exists neither locally nor on origin (also when the item is integrated), and `change.md` tells the agent to say so in the branch question.
- D-02 — In a round branch name `change/<ID>-r<N>`, `<ID>` is the ID the user passed when it prefixes the folder name, otherwise the whole folder name. Basis: AC-03c. Reason: a folder holds `<ID>-<slug>` and the ID cannot be split from the slug. Alternatives: a new `--id` flag. Simplified on 2026-12-23 (T009-04 realigned to the current plan): `sdlc round` no longer treats other spellings of the ID as the same item.
- D-03 — Round mode is selected by `sdlc check --round` or by any `## Round N` entry in `execution.md`. Warnings: the approval-validation failures (`MISSING_APPROVED_COMMIT`, `INVALID_APPROVED_COMMIT`, `UNKNOWN_APPROVED_COMMIT`, `APPROVED_COMMIT_MISSING_ARTIFACT`, `POST_APPROVAL_BODY_MODIFIED`, `UPSTREAM_NOT_APPROVED`, `UNEXPECTED_APPROVED_COMMIT`) and `MISSING_HEADER` only when the missing field is `Branch`. Every other code stays an error. `OPEN_DECISIONS_PRESENT` stays an error, but `None` between backticks now counts as `None`. Approved by the user on 2026-12-23. `sdlc check 007 --stage code --round` passes here with no errors and no warnings.
- D-04 — For a round, `evidence` keeps the item's original `Base commit` in `## References`, appends the round's commits (`Base commit..HEAD` of its entry) and keeps earlier `Changed files` (union). Basis: AC-06. Reason: append-preserving evidence. Alternatives: replace the section.
- D-05 — `sdlc new --relates-to` refuses an ID that matches no item folder, before any side effect. Basis: AC-05. Reason: `check` would report it as an error anyway. Alternatives: write it unvalidated.
- D-06 — When an explicit `--id` is not in the working tree, `sdlc new … --id <ID>` also searches the other local and `origin` branches (`.sdlc/specs`, `.sdlc/bugs`, `.sdlc/changes`) and refuses, naming the branch and folder, so the agent shows it and asks whether to continue there. Only an ID found on no branch becomes a new item. Basis: AC-04. Reason: an item not yet integrated could otherwise become a second item with the same ID. Realigned on 2026-12-23: `sdlc round` no longer searches other branches; it reads the working tree only.
- D-07 — The `## Instruction` section of `templates/execution.md` is dropped when `sdlc evidence` creates the record of a spec or bug. Basis: AC-08. Reason: spec and bug records stay as before. Alternatives: keep the placeholder.
- D-08 — In the criterion change path, format-only refusals are fixed before `sdlc state … proposed|open`. Basis: AC-03b, AC-03d. Reason: the throwaway run showed `state` validates required headers (for example `Branch`) before any transition. Alternatives: fix after the revert (fails).
- D-09 — `change.md` also hosts the review rules (section 8) and `templates/review.md` gained an optional `## Round history` section for the round entry. Basis: T009-08. Reason: one conditional file for the mode. Alternatives: none.


## Pending items

- AC-02b (trigger discovered during implementation): not verified live; accepted by the user as an authorized exception on 2026-12-23. Three attempts (F1 to F3) did not produce it, because the agent reads the code, tests and docs before the warning.
- Approved by the user on 2026-12-23: D-01, D-02, D-03, D-04, D-05, D-06 (current form), D-07, D-08, D-09. The remaining item for `review` is the user's acceptance.
- The live runs used `claude -p` with the skill copied as `sdlc-lite-branch` into a throwaway repository (`/home/paulo/Projetos/sdlc-lite-live-proof`, transcripts in its `runs/`); the user role was played by the author of this record, except AC-10.
- Seen in A1, fixed and not re-run: for the part whose spec was opened, the `Risk triggers` line said `skipped`; `change.md` now says to record `spec opened (<spec ID>)`.
- Seen in F3, outside this feature: the throwaway project's own gate did not run its contract check. The agent reported it and did not change it.
