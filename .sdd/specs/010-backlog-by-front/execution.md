# Code execution record — 010-backlog-by-front

**ID:** 010-backlog-by-front · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** 0520866
- **Base commit:** 8e2e791
- **Delivery commits:**
  - 9a1b457: feat(T010-01): stop reading the old backlog for ID allocation
  - c74a5cd: feat(T010-02): drop the old backlog from Init, Spec, Bug, and the contract
  - 306cd4b: feat(T010-03): create a spec or bug from a backlog item
  - f90c1df: feat(T010-04): carry the item's ID line in the approval commit
  - e4af6a6: feat(T010-05): add the read-only backlog front view
  - e3a67ac: feat(T010-06): add the backlog command, its dispatch, and the docs
  - d1d7699: docs(T010-01..T010-06): record execution
  - daeef3d: docs(010): review, blocked on AC-04
  - c50de7f: docs(backlog): rewrite item 010 and register item 015
  - 196d7da: docs(010-backlog-by-front): finalize spec.md
  - 4136be2: docs(010-backlog-by-front): approve spec.md
  - 09f4577: fix(R-01): keep later items and prose out of the front parser's way (R-01, R-02)
  - d64a673: fix(R-03): name backlog in the skill description
  - 516a9f8: docs(R-01,R-02,R-03): record execution
  - 496b1f8: docs(R-05): say where the Key line goes and discourage hand edits
- **Changed files:**
  - `.sdd/specs/010-backlog-by-front/execution.md`
  - `.sdd/specs/010-backlog-by-front/review.md`
  - `.sdd/specs/010-backlog-by-front/spec.md`
  - `CHANGELOG.md`
  - `README.md`
  - `docs/index.html`
  - `sdd-lite-backlog-de-melhorias.md`
  - `skills/sdd-lite/SKILL.md`
  - `skills/sdd-lite/agents/openai.yaml`
  - `skills/sdd-lite/commands/backlog.md`
  - `skills/sdd-lite/commands/bug.md`
  - `skills/sdd-lite/commands/init.md`
  - `skills/sdd-lite/commands/review.md`
  - `skills/sdd-lite/commands/spec.md`
  - `skills/sdd-lite/guidelines/branching.md`
  - `skills/sdd-lite/guidelines/workflow.md`
  - `skills/sdd-lite/scripts/sdd.py`
  - `skills/sdd-lite/templates/backlog.md`
  - `skills/sdd-lite/templates/bug.md`
  - `skills/sdd-lite/templates/project-context.md`
  - `skills/sdd-lite/templates/spec.md`
  - `tests/test_sdd.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T010-01 | new allocation test against the previous `sdd.py` (red) | fail | 1 | expected: the leftover backlog ID was still reserved |
| T010-01 | `python3 -m unittest tests/test_sdd.py` | pass | 0 | |
| T010-02 | search of the task's files for the old backlog path, preference, and statuses | pass | 0 | |
| T010-02 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T010-03 | `TestSddNewFromBacklog` before the change (red) | fail | 1 | expected: flag unknown |
| T010-03 | `python3 -m unittest tests/test_sdd.py` | pass | 0 | |
| T010-04 | `TestSddApprovalCarriesTheItemId` against the previous `sdd.py` (red) | fail | 1 | expected: ID line left out of C1 |
| T010-04 | `python3 -m unittest tests/test_sdd.py` | pass | 0 | |
| T010-05 | `python3 -m unittest tests/test_sdd.py` | pass | 0 | |
| T010-06 | `python3 -m unittest tests/test_sdd.py` (78 tests) | pass | 0 | |
| T010-06 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T010-06 | search of the skill, README, and docs page for the old terms; relative links in the skill | pass | 0 | |
| T010-06 | throwaway-repo run of AC-02 to AC-08 with the real tool through the command line, with a second clone | pass | 0 | |
| T010-06 | throwaway-repo walk-through of AC-01 and AC-11 by the session agent (front written by hand from the template; nothing committed without OK; with OK only the front pushed) | pass | 0 | |
| T010-06 | `backlog` command run by an independent agent in a fresh session | not run | n/a | |
| R-01, R-02 | new `TestFrontItems` against the previous `sdd.py` (red) | fail | 1 | expected: items hidden by inline or unterminated blocks; prose read as `Key`/`ID` |
| R-01, R-02 | `python3 -m unittest tests/test_sdd.py` (82 tests) | pass | 0 | |
| R-01, R-02 | throwaway-repo `sdd backlog p` with inline `<!--`, unclosed fence, and prose field lines | pass | 0 | |
| R-01, R-02, R-03 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| R-05 | search of `README.md` and `docs/index.html` for the `Key` position and the hand-edit warning; diff review | pass | 0 | |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11
- **Pending:** None

## Spec deviations

- D-01 — Branch scanning reads both the local and the `origin` ref of a same-named branch. Basis: AC-05, AC-06. Reason: an ID recorded only on the `origin` copy of a stale local branch would be missed. Alternatives: keep local-first deduplication.
- D-02 — `sdd backlog` also accepts `--base`. Basis: T010-05. Reason: same escape as the other subcommands when the context declares no base branch. Alternatives: none.
- D-03 — The `ID` line goes after the item's `Key` line, else directly under the heading, as one single line. Basis: AC-03, AC-04. Reason: the approval check can require exactly that line. Alternatives: add blank lines around it.
- D-04 — `commands/plan.md` was not edited. Basis: T010-06. Reason: a plan's approval still commits only `plan.md`, so its wording is already correct. Alternatives: none.
- D-05 — Creating two items of one front before approving the first makes each approval stop, because the uncommitted `ID` line of the other item travels to the new branch. This follows the approved rule (any other uncommitted change stops the approval); README says to approve one item before creating the next. Basis: AC-04. Reason: staging only one of two lines needs a Git call outside the allowed set. Alternatives: refuse `new --from-backlog` while the front file is dirty (a new refusal, so a Spec decision). Update: the re-approved Spec (196d7da) rewrote AC-04 to require exactly this behavior, which resolves P-01; a test now covers the approve-then-create sequence.
- D-06 — A code fence or HTML comment hides headings only when it is closed; inline code never opens a comment, and a later opener (a fence with an info string, or another `<!--`) means the first one was never closed. Basis: R-01. Reason: an unterminated block must not hide items. Known limit: two bare fences, one left open in an item and one in a later item, still pair, as they also render. Alternatives: never skip blocks.
- D-07 — R-01 and R-02 share one commit, scoped `fix(R-01)`. Basis: R-01, R-02. Reason: both are the same function and test class. Alternatives: split the hunks by hand.
- D-08 — R-04 needed no change: the backlog file was committed in c50de7f. Basis: R-04.
- D-09 — `docs/index.html` got the same text as the README, and both strongly discourage editing a front by hand (user's request on 2026-12-24). Basis: R-05. Reason: the docs stay aligned, and no static validator of the backlog exists. Alternatives: README only.

## Pending items

- None
