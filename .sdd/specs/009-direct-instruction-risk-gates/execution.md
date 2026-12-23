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
| T009-10 | Live interactive agent run of the question screen, the risk warning, "open the spec now", and the `review` judgement of a planted out-of-scope change | not run | n/a | |
| T009-10 | `python3 -m unittest tests/test_sdd.py` (final, 57 tests, after D-01 and D-03) and `python3 tools/skill-security-gate.py` (final) | pass | 0 | |

## Acceptance criteria

- **Covered:** AC-03 (tool side: marker, `complete → open` only from `complete`), AC-03c, AC-03d (tool side: `warnings`, `blocked` and `cancelled` still block), AC-04, AC-05, AC-06, AC-08, AC-09
- **Pending:** AC-01, AC-02, AC-02b, AC-02c, AC-03b, AC-07, AC-10 (tool paths run in the throwaway repository and the instruction text follows the Spec, but the agent behavior was not run live)

## Spec deviations

- D-01 — The item's own branch (round 1) is derived as `<prefix>/<folder name>` (`feature/`, `fix/`, `change/`), the name `sdd new` gives it, and is not read from the `Branch:` header. Basis: T009-04, AC-03c. Reason: reading the header made SkillSpector report `TT2` (file data reaching `run_git`). Alternatives: an approved exception, validating the name (not accepted by the scanner). Approved by the user on 2026-12-23, on the condition that `sdd round` warns clearly when the deduced branch does not exist: it now reports `BRANCH_NOT_FOUND` whenever the branch exists neither locally nor on origin (also when the item is integrated), and `change.md` tells the agent to say so in the branch question.
- D-02 — In a round branch name `change/<ID>-r<N>`, `<ID>` is the ID the user passed when it prefixes the folder name, otherwise the whole folder name. Basis: AC-03c. Reason: a folder holds `<ID>-<slug>` and the ID cannot be split from the slug otherwise. Alternatives: a new `--id` flag.
- D-03 — Round mode is selected by `sdd check --round` or by any `## Round N` entry in `execution.md`. Only approval-validation failures become warnings (`MISSING_APPROVED_COMMIT`, `INVALID_APPROVED_COMMIT`, `UNKNOWN_APPROVED_COMMIT`, `APPROVED_COMMIT_MISSING_ARTIFACT`, `POST_APPROVAL_BODY_MODIFIED`, `UPSTREAM_NOT_APPROVED`, `UNEXPECTED_APPROVED_COMMIT`); every other code stays an error. Approved by the user on 2026-12-23 in this narrowed form. Candidates not included, pending the user's decision: `MISSING_HEADER` (format only, for example a missing `Branch`) and `OPEN_DECISIONS_PRESENT` (for example `None` between backticks): they would let a round start on an item with a format problem, which the criterion path of `change.md` section 6 already fixes.
- D-04 — For a round, `evidence` keeps the item's original `Base commit` in `## References`, appends the round's commits (`Base commit..HEAD` of its entry) and keeps earlier `Changed files` (union). Basis: AC-06. Reason: append-preserving evidence. Alternatives: replace the section.
- D-05 — `sdd new --relates-to` refuses an ID that matches no item folder, before any side effect. Basis: AC-05. Reason: `check` would report it as an error anyway. Alternatives: write it unvalidated.
- D-06 — `sdd round` resolves the item from the working tree, so an item whose folder exists only on an unmerged branch needs that branch checked out first (the error says so). Basis: AC-03c. Reason: no folder, no item. Alternatives: search other branches.
- D-07 — The `## Instruction` section of `templates/execution.md` is dropped when `sdd evidence` creates the record of a spec or bug. Basis: AC-08. Reason: spec and bug records stay as before. Alternatives: keep the placeholder.
- D-08 — In the criterion change path, format-only refusals are fixed before `sdd state … proposed|open`. Basis: AC-03b, AC-03d. Reason: the throwaway run showed `state` validates required headers (for example `Branch`) before any transition. Alternatives: fix after the revert (fails).
- D-09 — `change.md` also hosts the review rules (section 8) and `templates/review.md` gained an optional `## Round history` section for the round entry. Basis: T009-08. Reason: one conditional file for the mode. Alternatives: none.

## Pending items

- AC-01, AC-02, AC-02b, AC-02c, AC-03b, AC-07, AC-10: a live interactive run in a throwaway repository is still needed (the risk warning with its three choices, the batched question screen, "open the spec now" stopping at the spec, the criterion question, and the `review` finding for a planted out-of-scope change). It needs the user's answers, so it cannot run unattended. No upstream deficiency: `change.md` and the tool paths are in place.
- The uncommitted `.sdd/index.md` row for 009 predates this run and was left untouched.
