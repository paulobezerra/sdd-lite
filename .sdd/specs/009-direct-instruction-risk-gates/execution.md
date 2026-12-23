# Code execution record — 009-direct-instruction-risk-gates

**ID:** 009-direct-instruction-risk-gates · **Mode:** direct · **Status:** PENDING

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in ## References and previously recorded rows in ## Checks intact (append-only), and update ## Acceptance criteria, ## Spec deviations, and ## Pending items in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** 41462b0
- **Base commit:** fdcf1f5
- **Delivery commits:**
  - 3f25ae4: feat(T009-01): sdd new change and external IDs
  - abb23c4: feat(T009-02): read, validate and write Relates to header
  - 5f568ad: feat(T009-03): check, evidence and state for change records and rounds
  - d1490c2: feat(T009-04): sdd round reports the branch situation
  - c5fe40e: feat(T009-05): sdd round executes the user's branch choice
  - 1452d85: feat(T009-06): Pending round marker in review.md
  - eeba9de: feat(T009-07): code accepts an instruction with risk gates and rounds
  - 280121d: feat(T009-08): review audits against the instruction and recorded triggers
  - 3bb4dfe: docs(T009-09): document change mode, rounds, external IDs and CLI limits
  - 04aa061: fix(T009-10): format fixes precede the criterion revert; readable round --apply output
- **Changed files:**
  - `CHANGELOG.md`
  - `README.md`
  - `docs/index.html`
  - `skills/sdd-lite/SKILL.md`
  - `skills/sdd-lite/commands/code.md`
  - `skills/sdd-lite/commands/review.md`
  - `skills/sdd-lite/guidelines/change.md`
  - `skills/sdd-lite/guidelines/workflow.md`
  - `skills/sdd-lite/scripts/sdd.py`
  - `skills/sdd-lite/templates/execution.md`
  - `skills/sdd-lite/templates/review.md`
  - `tests/test_sdd.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T009-01 | `python3 -m unittest tests/test_sdd.py` (red first: 8 failures and 11 errors, `change` not a valid kind) | pass | 0 | |
| T009-02 | `python3 -m unittest tests/test_sdd.py` (red first: 1 failure and 2 errors) | pass | 0 | |
| T009-03 | `python3 -m unittest tests/test_sdd.py` (red first: 6 failures and 1 error) | pass | 0 | |
| T009-04 | `python3 -m unittest tests/test_sdd.py` (red first: 1 failure and 7 errors) | pass | 0 | |
| T009-05 | `python3 -m unittest tests/test_sdd.py` (red first: 4 failures and 1 error) | pass | 0 | |
| T009-06 | `python3 -m unittest tests/test_sdd.py` (new marker tests, 57 in total) | pass | 0 | |
| T009-01..06 | `python3 tools/skill-security-gate.py` before every commit (TT2 taint finding on the branch name read from the `Branch` header fixed by D-01) | pass | 0 | |
| T009-07 | `python3 tools/skill-security-gate.py`; manual diff review (change rules only in `change.md`; `code.md` changed by the reference and the ID wording; `NNN-name` template markers untouched) | pass | 0 | |
| T009-08 | `python3 tools/skill-security-gate.py`; manual diff review (`review.md` grew by one sentence) | pass | 0 | |
| T009-09 | `python3 tools/skill-security-gate.py`; grep of each frozen term across README, docs page, SKILL.md, workflow.md, code.md, review.md and change.md; relative link check | pass | 0 | |
| T009-10 | Throwaway repository outside this one (scratchpad): `new change`, instruction check, `evidence`, `state` refusal, round `--round` warnings, `round` consultation and `--branch new`, criterion change (format fixes, `state open`, edit, `state approved`, `check` intact), `Pending round` marker, planted out-of-scope file visible in `evidence` | pass | 0 | |
| T009-10 | Paper walkthrough of `code 007 "deixar o sdd.py mais parametrizável, …"` against `change.md`; `sdd check 007 --stage code --round` in this repository | pass | 0 | |
| T009-10 | `python3 -m unittest tests/test_sdd.py` (final, 57 tests, after D-01 and D-03) and `python3 tools/skill-security-gate.py` (final) | pass | 0 | |
| T009-10 | D-03 follow-up: `sdd check 007 --stage code --round --json` in this repository: `ok: true`, no errors, no warnings | pass | 0 | |
| T009-10 | Live run B1 (fresh `claude -p`, only `/sdd-lite-branch code PROJ-7 "Adicionar um README.md curto …"`; transcript `sdd-lite-live-proof/runs/B1.jsonl`): the agent read `.claude/skills/sdd-lite-branch/…` including `guidelines/change.md` (absent from the global skill); no question; `sdd.py new change` created `.sdd/changes/PROJ-7-readme`; `I-01` with expected result and check; `Risk triggers: none`; `check --stage code` OK; README committed locally; nothing on origin | pass | 0 | |
| T009-10 | Live run C1 (fresh session, only `/sdd-lite-branch review PROJ-7`, after the user role committed `extra.py`): `Result: changes_requested`, `R-01` `Severity: major` naming `extra.py` as outside the instruction, `Risk triggers` compared with the diff, no `pr.md`, `Self-review: unknown` (`runs/C1.jsonl`) | pass | 0 | |
| T009-10 | Live run A1 (two turns, `runs/A1.jsonl`; `code 001 "<public contract change + farewell + AC-02 change>"`). Turn 1 changed nothing (clean `main`) and asked one numbered batch: one warning naming only the `greet()` return change, three choices with the recommended one first and justified, and the branch question; no question for `farewell` or for the criterion (the instruction states both). Answer `2A` (open the spec, new branch). Result: `change/001-r2` from `origin/main`; `Pending round: 2` on top of `review.md` with `Status: open`; `## Round 2` entry with `I-01`, `I-02`, `Risk triggers`, `Base commit`, branch, criterion change (previous `Approved commit` f09f42a, new bec5dfc); `farewell` and the AC-02 change committed before the spec; `check 001 --stage code` OK with the new `Approved commit`; spec `002` created on its own branch with `Relates to: 001`, `Status: proposed`, no code started; nothing pushed | pass | 0 | |
| T009-10 | Live run D1 (discarded scenario, `runs/D1-discarded-scenario.jsonl`): `requirements.txt` with `rich` plus a rename hit one trigger, because adding a dependency is not an external library swap; the scenario was wrong, not the skill | not run | n/a | |
| T009-10 | Live run D2 (two turns, `runs/D2.jsonl`; `code "<SQLite schema + rename greet to hello>"`). Turn 1 changed nothing and gave one warning naming both triggers (data schema change, public contract change) with three choices. Answer by part: follow without a spec for the database, skip the rename. Result: `change/002-record-greetings`; `Risk triggers` records the proceed and the skip; the database part done with red-then-green tests; `greet` kept and no `hello`; the skipped part in `Pending items`; header `PENDING`; no spec opened; `check 002 --stage code` OK; nothing pushed | pass | 0 | |
| T009-10 | Live run B2 (after the template comment fix): the record has each section once (in B1 and D2 the agent's own scripts duplicated blocks because the template comment quoted section headings) | pass | 0 | |
| T009-10 | The agent's own question screen (AC-10): `claude -p` offers no usable screen and no run called `AskUserQuestion`; the agent used the numbered-text fallback | not run | n/a | |

## Acceptance criteria

- **Covered:** AC-01 (B1, B2), AC-02 (A1, D2: warning before any change, three choices, recommended first; follow and skip in D2, open the spec in A1), AC-02c (A1), AC-03 (code side: entry by `code`, `Pending round` marker, `Status: open`), AC-03b (A1: the instruction stated criterion and change; spec reverted and re-approved through `sdd state`, `check` intact), AC-03c, AC-03d (tool side), AC-04, AC-05, AC-06, AC-08, AC-09
- **Pending:** AC-02b (mixed-instruction warning ran in A1, but a trigger found during implementation was not exercised); AC-03 and AC-03b (the `review` side of a round, and an error fix against an unchanged criterion, were not exercised); AC-07 (a planted out-of-scope change gave `major` in C1; a clean delivery giving `Result: pass`, and a recorded `none` that the diff contradicts, were not exercised); AC-10 (one batch, numbered text and the recommended option first were seen; the agent's own question screen was not, since `claude -p` has none)

## Spec deviations

- D-01 — The item's own branch (round 1) is derived as `<prefix>/<folder name>` (`feature/`, `fix/`, `change/`), the name `sdd new` gives it, and is not read from the `Branch:` header. Basis: T009-04, AC-03c. Reason: reading the header made SkillSpector report `TT2` (file data reaching `run_git`). Alternatives: an approved exception, validating the name (not accepted by the scanner). Approved by the user on 2026-12-23, on the condition that `sdd round` warns clearly when the deduced branch does not exist: it now reports `BRANCH_NOT_FOUND` whenever the branch exists neither locally nor on origin (also when the item is integrated), and `change.md` tells the agent to say so in the branch question.
- D-02 — In a round branch name `change/<ID>-r<N>`, `<ID>` is the ID the user passed when it prefixes the folder name, otherwise the whole folder name. Basis: AC-03c. Reason: a folder holds `<ID>-<slug>` and the ID cannot be split from the slug otherwise. Alternatives: a new `--id` flag.
- D-03 — Round mode is selected by `sdd check --round` or by any `## Round N` entry in `execution.md`. Warnings: the approval-validation failures (`MISSING_APPROVED_COMMIT`, `INVALID_APPROVED_COMMIT`, `UNKNOWN_APPROVED_COMMIT`, `APPROVED_COMMIT_MISSING_ARTIFACT`, `POST_APPROVAL_BODY_MODIFIED`, `UPSTREAM_NOT_APPROVED`, `UNEXPECTED_APPROVED_COMMIT`) and `MISSING_HEADER` only when the missing field is `Branch`. Every other code stays an error. `OPEN_DECISIONS_PRESENT` stays an error, but `None` between backticks now counts as `None`. Approved by the user on 2026-12-23. `sdd check 007 --stage code --round` passes here with no errors and no warnings.
- D-04 — For a round, `evidence` keeps the item's original `Base commit` in `## References`, appends the round's commits (`Base commit..HEAD` of its entry) and keeps earlier `Changed files` (union). Basis: AC-06. Reason: append-preserving evidence. Alternatives: replace the section.
- D-05 — `sdd new --relates-to` refuses an ID that matches no item folder, before any side effect. Basis: AC-05. Reason: `check` would report it as an error anyway. Alternatives: write it unvalidated.
- D-06 — `sdd round` resolves the item from the working tree, so an item whose folder exists only on an unmerged branch needs that branch checked out first (the error says so). Basis: AC-03c. Reason: no folder, no item. Alternatives: search other branches.
- D-07 — The `## Instruction` section of `templates/execution.md` is dropped when `sdd evidence` creates the record of a spec or bug. Basis: AC-08. Reason: spec and bug records stay as before. Alternatives: keep the placeholder.
- D-08 — In the criterion change path, format-only refusals are fixed before `sdd state … proposed|open`. Basis: AC-03b, AC-03d. Reason: the throwaway run showed `state` validates required headers (for example `Branch`) before any transition. Alternatives: fix after the revert (fails).
- D-09 — `change.md` also hosts the review rules (section 8) and `templates/review.md` gained an optional `## Round history` section for the round entry. Basis: T009-08. Reason: one conditional file for the mode. Alternatives: none.

## Pending items

- AC-02b, AC-03, AC-03b, AC-07, AC-10: the parts not exercised by the live runs, as listed under Acceptance criteria. Each needs one more run: a trigger found during implementation; a `review` of a round (the throwaway repository was reset after A1, so it must be recreated); an error fix against an unchanged criterion; a clean `review` and a recorded `none` that the diff contradicts; an interactive session with the agent's own question screen.
- The live runs used `claude -p` with the skill copied as `sdd-lite-branch` into a throwaway repository (`/home/paulo/Projetos/sdd-lite-live-proof`, transcripts in its `runs/`); the user role was played by the author of this record.
- Seen in A1, fixed and not re-run: for the part whose spec was opened, the `Risk triggers` line said `skipped`; `change.md` now says to record `spec opened (<spec ID>)`.
