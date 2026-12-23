# Code execution record — 009-direct-instruction-risk-gates

**ID:** 009-direct-instruction-risk-gates · **Mode:** direct · **Status:** PENDING

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in ## References and previously recorded rows in ## Checks intact (append-only), and update ## Acceptance criteria, ## Spec deviations, and ## Pending items

- AC-02b, AC-03, AC-03b, AC-07, AC-10: parts not exercised by the live runs, as listed under Acceptance criteria. They need one more run each: a trigger discovered during implementation; a `review` of the round of A1 (the repository was reset afterwards, so it must be recreated); an error fix against an unchanged criterion; a clean `review` and a change whose recorded `Risk triggers` is `none` while the diff hits one; and an interactive session with the agent's own question screen. No upstream deficiency.
- The live runs used `claude -p` with the skill copied as `sdd-lite-branch` into a throwaway repository (`/home/paulo/Projetos/sdd-lite-live-proof`, transcripts in its `runs/`); the answers were given by the user role.
- Observation fixed, not re-run: in A1 the `Risk triggers` line said `skipped` for the part whose spec was opened; `change.md` now says to record `spec opened (<spec ID>)`.
