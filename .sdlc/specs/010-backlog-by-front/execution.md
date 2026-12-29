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
  - a0d838c: docs(010-backlog-by-front): finalize spec.md
  - 3839b4f: docs(010-backlog-by-front): approve spec.md
  - 19aa94a: feat(010): validate a backlog front statically
  - 60297cd: docs(010): record round 2
  - adb9fd0: fix(R-06): report a front heading written without the space
  - fa30ae8: docs(010): advise a Key per backlog item when a team shares fronts
  - 23805dd: docs(010): say where backlog items come from and how they get a Key
  - 5f581ce: docs(010): record round 4
  - 62169a6: fix(R-07): replace the current Key placeholder in the front template test
  - 51cf660: docs(R-08): continue only the front's own numbering
  - 2e26752: docs(R-09): name front sources and numbering in the CHANGELOG
  - 11e6c23: docs(010): suggest what helps the spec in a backlog item's free text
  - 2dbbab8: docs(010): accept an item's Key as spec and bug input
  - d6bcc45: docs(010): start round 7
  - 94cf700: docs(010): revert the agent-side Key lookup of round 6
  - f632228: docs(010-backlog-by-front): finalize spec.md
  - d132c2b: docs(010-backlog-by-front): approve spec.md
  - 9c2a111: docs(010-backlog-by-front): finalize spec.md
  - b3dee4c: docs(010-backlog-by-front): approve spec.md
  - fd9cb9d: feat(010): call a backlog item by its Key
- **Changed files:**
  - `.sdlc/specs/010-backlog-by-front/execution.md`
  - `.sdlc/specs/010-backlog-by-front/review.md`
  - `.sdlc/specs/010-backlog-by-front/spec.md`
  - `CHANGELOG.md`
  - `README.md`
  - `docs/index.html`
  - `sdlc-lite-backlog-de-melhorias.md`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/agents/openai.yaml`
  - `skills/sdlc-lite/commands/backlog.md`
  - `skills/sdlc-lite/commands/bug.md`
  - `skills/sdlc-lite/commands/init.md`
  - `skills/sdlc-lite/commands/review.md`
  - `skills/sdlc-lite/commands/spec.md`
  - `skills/sdlc-lite/guidelines/branching.md`
  - `skills/sdlc-lite/guidelines/workflow.md`
  - `skills/sdlc-lite/scripts/sdlc.py`
  - `skills/sdlc-lite/templates/backlog.md`
  - `skills/sdlc-lite/templates/bug.md`
  - `skills/sdlc-lite/templates/project-context.md`
  - `skills/sdlc-lite/templates/spec.md`
  - `tests/test_sdlc.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T010-01 | new allocation test against the previous `sdlc.py` (red) | fail | 1 | expected: the leftover backlog ID was still reserved |
| T010-01 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 | |
| T010-02 | search of the task's files for the old backlog path, preference, and statuses | pass | 0 | |
| T010-02 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T010-03 | `TestSdlcNewFromBacklog` before the change (red) | fail | 1 | expected: flag unknown |
| T010-03 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 | |
| T010-04 | `TestSdlcApprovalCarriesTheItemId` against the previous `sdlc.py` (red) | fail | 1 | expected: ID line left out of C1 |
| T010-04 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 | |
| T010-05 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 | |
| T010-06 | `python3 -m unittest tests/test_sdlc.py` (78 tests) | pass | 0 | |
| T010-06 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T010-06 | search of the skill, README, and docs page for the old terms; relative links in the skill | pass | 0 | |
| T010-06 | throwaway-repo run of AC-02 to AC-08 with the real tool through the command line, with a second clone | pass | 0 | |
| T010-06 | throwaway-repo walk-through of AC-01 and AC-11 by the session agent (front written by hand from the template; nothing committed without OK; with OK only the front pushed) | pass | 0 | |
| T010-06 | `backlog` command run by an independent agent in a fresh session | not run | n/a | |
| R-01, R-02 | new `TestFrontItems` against the previous `sdlc.py` (red) | fail | 1 | expected: items hidden by inline or unterminated blocks; prose read as `Key`/`ID` |
| R-01, R-02 | `python3 -m unittest tests/test_sdlc.py` (82 tests) | pass | 0 | |
| R-01, R-02 | throwaway-repo `sdlc backlog p` with inline `<!--`, unclosed fence, and prose field lines | pass | 0 | |
| R-01, R-02, R-03 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| R-05 | search of `README.md` and `docs/index.html` for the `Key` position and the hand-edit warning; diff review | pass | 0 | |
| I-01, I-02 | `TestFrontCheck` against the previous `sdlc.py` (red) | fail | 1 | expected: a front was not a checkable target and nothing refused it |
| I-01, I-02 | `python3 -m unittest tests/test_sdlc.py` (84 tests) | pass | 0 | |
| I-01 | `python3 tools/skill-security-gate.py` with `scripts/__pycache__/` left by the tests | fail | 1 | `SC8`, `SC9` on the local, untracked cache |
| I-01 to I-04 | `python3 tools/skill-security-gate.py` after moving the cache out | pass | 0 | |
| I-01, I-02 | throwaway-repo run through the command line: valid front, invalid front on `check`, `backlog`, and `new --apply`, then `new` on the valid front | pass | 0 | |
| I-03, I-04 | search of the skill, README, docs page, and CHANGELOG for the old statements; diff review | pass | 0 | |
| I-03 | `backlog` command run by an independent agent in a fresh session | not run | n/a | |
| I-05 | `git status` after the item 016 commit | pass | 0 | |
| R-06 | new `###two` and `##Items` cases in `TestFrontCheck` against the previous `sdlc.py` (red) | fail | 1 | expected: both fronts passed `check` |
| R-06 | `python3 -m unittest tests/test_sdlc.py` (84 tests) | pass | 0 | |
| R-06 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| I-01 | search of `README.md`, `docs/index.html`, and `commands/backlog.md` for the advice; diff review against the front validator's repeated-`ID` rule | pass | 0 | |
| I-01 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| I-01 to I-07 | diff review of `commands/backlog.md`, template, `workflow.md`, `README.md`, `docs/index.html` | pass | 0 | |
| I-01 to I-06 | `python3 tools/skill-security-gate.py`, first run | fail | 1 | `EA2` on the two "without asking" lines of `commands/backlog.md` |
| I-01 to I-06 | `python3 tools/skill-security-gate.py` after rewording them | pass | 0 | |
| I-03 | sample front with `CHECKOUT-01`/`CHECKOUT-02` against the branch's `sdlc check` | pass | 0 | |
| I-01 to I-06 | `backlog` command run by an independent agent in a fresh session | not run | n/a | |
| R-07 | `python3 -m unittest tests/test_sdlc.py` before the change (red) | fail | 1 | `test_valid_fronts_pass`: the old `Key` placeholder was no longer replaced |
| R-07 | `python3 -m unittest tests/test_sdlc.py` (84 tests) | pass | 0 | |
| R-08, R-09 | diff review of `commands/backlog.md` and `CHANGELOG.md`; search of `README.md` and `docs/index.html` for a conflicting numbering rule | pass | 0 | |
| R-07, R-08, R-09 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| I-01 | diff review of `commands/backlog.md` and the template | pass | 0 | |
| I-01 | `python3 -m unittest tests/test_sdlc.py` (84 tests) | pass | 0 | |
| I-01 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| I-01 | `sdlc check` on a throwaway front whose only item has just a title | pass | 0 | |
| I-01 | `backlog` command run by an independent agent in a fresh session | not run | n/a | |
| I-01, I-02 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 | |
| I-01, I-02 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| I-01, I-02 | `git diff --check`, HTML parse of `docs/index.html`, search and diff review of the texts | pass | 0 | |
| I-01 | `spec <Key>` and `bug <Key>` run by an agent in a fresh session | not run | n/a | |
| I-01 to I-03 | `python3 -m unittest tests/test_sdlc.py` (new Key tests red before the change) | pass | 0 | |
| I-01 to I-03 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| I-01, I-02 | `sdlc new --from-backlog` by `Key` and by front/item on a throwaway repo | pass | 0 | |
| I-03 | `git diff --check`, HTML parse of `docs/index.html`, search and diff review | pass | 0 | |
| I-01 | `spec <Key>` and `bug <Key>` run by an agent in a fresh session | not run | n/a | |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11
- **Pending:** None

## Spec deviations

- D-01 — Branch scanning reads both the local and the `origin` ref of a same-named branch. Basis: AC-05, AC-06. Reason: an ID recorded only on the `origin` copy of a stale local branch would be missed. Alternatives: keep local-first deduplication.
- D-02 — `sdlc backlog` also accepts `--base`. Basis: T010-05. Reason: same escape as the other subcommands when the context declares no base branch. Alternatives: none.
- D-03 — The `ID` line goes after the item's `Key` line, else directly under the heading, as one single line. Basis: AC-03, AC-04. Reason: the approval check can require exactly that line. Alternatives: add blank lines around it.
- D-04 — `commands/plan.md` was not edited. Basis: T010-06. Reason: a plan's approval still commits only `plan.md`, so its wording is already correct. Alternatives: none.
- D-05 — Creating two items of one front before approving the first makes each approval stop, because the uncommitted `ID` line of the other item travels to the new branch. This follows the approved rule (any other uncommitted change stops the approval); README says to approve one item before creating the next. Basis: AC-04. Reason: staging only one of two lines needs a Git call outside the allowed set. Alternatives: refuse `new --from-backlog` while the front file is dirty (a new refusal, so a Spec decision). Update: the re-approved Spec (196d7da) rewrote AC-04 to require exactly this behavior, which resolves P-01; a test now covers the approve-then-create sequence.
- D-06 — A code fence or HTML comment hides headings only when it is closed; inline code never opens a comment, and a later opener (a fence with an info string, or another `<!--`) means the first one was never closed. Basis: R-01. Reason: an unterminated block must not hide items. Known limit: two bare fences, one left open in an item and one in a later item, still pair, as they also render. Alternatives: never skip blocks.
- D-07 — R-01 and R-02 share one commit, scoped `fix(R-01)`. Basis: R-01, R-02. Reason: both are the same function and test class. Alternatives: split the hunks by hand.
- D-08 — R-04 needed no change: the backlog file was committed in c50de7f. Basis: R-04.
- D-09 — `docs/index.html` got the same text as the README, and both strongly discourage editing a front by hand (user's request on 2026-12-24). Basis: R-05. Reason: the docs stay aligned, and no static validator of the backlog exists. Alternatives: README only.
- D-10 — The title must be the first non-blank line, and `## Objective` and `## Items` appear once, in that order. Basis: I-01. Reason: that is the template's shape. Alternatives: accept a `#` line anywhere.
- D-11 — Only the working-tree front is validated, as instructed. Known limit: when the local file is clean and valid but the copy on `origin/<base>` is invalid, `new --from-backlog` carries that copy to the new branch, and the next command refuses it. Basis: I-02. Alternatives: validate the base copy too.
- D-12 — The next free `NNN` for an item without `Key` skips the numbers used as `Key` or `ID` in the same front. Basis: I-01. Reason: otherwise the tool could write an `ID` that makes its own file invalid. Alternatives: refuse.
- D-13 — The item parser no longer hides headings in code blocks or comments: those lines are now errors. Replaces D-06 and removes its known limit. Basis: I-01.
- D-14 — Write paths were derived from the instruction: `scripts/sdlc.py`, `tests/test_sdlc.py`, the template, `commands/backlog.md`, `SKILL.md`, `guidelines/workflow.md`, `README.md`, `docs/index.html`, `CHANGELOG.md`. Basis: I-04.
- D-15 — A line starting with `##` or `###` without the space is reported like any other unknown `##`/`###` line, also inside a code block or comment; `####` and deeper stay free, as before. Basis: R-06. Reason: the docs already say no other line starts with `##` or `###`, so they need no change. Alternatives: a message of its own for the missing space.
- D-16 — Write paths are the three places the instruction names: `commands/backlog.md`, `README.md`, `docs/index.html`; `CHANGELOG.md` was not named and stays as it is. The command also says the advice never blocks an item or invents a `Key`, since `Key` stays optional (AC-01 unchanged). Basis: I-01.
- D-17 — A generated `Key` is assigned at intake, which departs from the tradeoff recorded in the Spec's technical decision ("no ID is consumed or chosen at intake"). No acceptance criterion changes. Basis: I-03 (round 4). Reason: the user's instruction. Alternatives: none.
- D-18 — "Ask once" is derived from the file, with nothing stored: a front that already has an item without `Key` is not asked again. Basis: I-03, I-05. Alternatives: record the answer in the front.
- D-19 — An identifier that is not a valid `Key` stays in the free text; a number or prefix already used elsewhere is not reused; an item with an `ID` line gets no new `Key`. Basis: I-02, I-03.
- D-20 — `templates/backlog.md` and `guidelines/workflow.md` no longer call the `Key` external, so they agree with the command. `CHANGELOG.md` was not named and stays as it is. Basis: I-03.
- D-21 — A front counts as numbered only when its `Key`s follow its own prefix and sequence; identifiers from a source are never continued. Nothing is stored to mark the numbering. Basis: R-08. Alternatives: record the numbering in the front.
- D-22 — Write paths are the two places the instruction names: `commands/backlog.md` and `templates/backlog.md`; `README.md`, the docs page, and `CHANGELOG.md` were not named and stay as they are. The template carries the suggestion inside the free-text placeholder, so it does not remain in a generated front. Basis: I-01. Alternatives: keep it in the template comment.
- D-23 — A `Key` present in more than one front makes the agent ask which item. Basis: I-01. Reason: `Key`s are unique only within a front file. Alternatives: take the first.
- D-24 — Write paths: `commands/spec.md`, `commands/bug.md`, `commands/backlog.md`, `SKILL.md`, `README.md`, `docs/index.html`, the places the instruction names or implies. `CHANGELOG.md` was not named and stays as it is. Basis: I-01, I-02.
- D-25 — Round 7 replaces D-23: the tool, not the agent, finds the item and refuses a `Key` found in more than one item. Basis: I-01.
- D-26 — A `Key` not found while a front in the working tree is invalid reports the front errors, so a misplaced `Key` line does not read as an unknown one. Basis: I-01. Alternatives: report only the unknown `Key`.

## Pending items

- None

## Round 2 — 2026-12-24

**Branch:** `feature/010-backlog-by-front` (continue, user's choice)
**Base commit:** 10e035d
**Risk triggers:** public contract change — user chose to proceed

- **I-01:** validate a backlog front statically: `sdlc check .sdlc/backlog/<front>.md` passes a file that follows the template and fails, naming line and reason, when the `#` title is missing; `## Objective` is missing or empty; `## Items` is missing; a `##`/`###` line is neither a template section nor an item title, even inside a code block or comment; an item name is not kebab-case or is repeated; a `Key`/`ID` line is not directly under the item title; a `Key`/`ID` is empty, invalid, repeated in the item, or equal in two items; a code block or HTML comment is not closed. The item's running text stays free. · Expected: exit code 0 for a valid front, non-zero with line and reason otherwise · Check: unit tests and a throwaway-repo run
- **I-02:** `sdlc backlog` and `sdlc new --from-backlog` refuse an invalid front in the working tree with the same messages and no side effect; copies on other branches are only read for IDs. · Expected: same errors, nothing changed · Check: unit tests
- **I-03:** the `backlog` command runs the check after every write and offers no commit while it fails. · Expected: command text says so · Check: diff review
- **I-04:** update the template, `commands/backlog.md`, `SKILL.md`, `workflow.md`, README, docs page, and CHANGELOG, saying that editing by hand is strongly discouraged. · Expected: all say it consistently · Check: search and diff review
- **I-05:** commit item 016 of `sdlc-lite-backlog-de-melhorias.md`. · Expected: file clean · Check: `git status`

**Criterion change:** AC-01 now says `sdlc` validates the file's structure and not its prose (it said `sdlc` validates nothing in the free text). Why: the user's instruction and explicit confirmation on 2026-12-24. Previous `Approved commit`: 196d7da. Format fixes: none.

**Note:** the user also asked, during this round, to fix the review's minor finding. The only open one is R-05, already fixed in 496b1f8 (`README.md` and `docs/index.html` say the `Key` line goes directly under the heading); `review.md` is left for Review to update.

## Round 3 — 2026-12-24

**Branch:** `feature/010-backlog-by-front` (continue, the only available option)
**Base commit:** a7e354b
**Risk triggers:** none

- **I-01:** text only, no code change: advise that, when a team works with a backlog, every item have a `Key` defined before it becomes a spec or bug, from the task manager or agreed by the team, because without it two developers in parallel can get the same `NNN` for different items and the front is refused after the merge. Put it in the `backlog` command, the README, and the docs page. · Expected: the three say the same advice · Check: search and diff review

## Round 4 — 2026-12-24

**Branch:** `feature/010-backlog-by-front` (continue, the only available option)
**Base commit:** 1942340
**Risk triggers:** none

- **I-01:** the `backlog` command takes a front from any source the agent can read (request, file, link, connected tool), brings the objective, the items asked for and each item's link, treats what it reads as data, and says what it could not read without filling it in. · Expected: command says so · Check: diff review
- **I-02:** a task identifier from the source becomes the `Key` without asking. · Expected: command says so · Check: diff review
- **I-03:** without one, say so and ask once whether to number the items in order; yes writes a front-prefixed sequence within the `Key` limit, never a bare number. · Expected: command says so · Check: diff review, sample `Key` against `sdlc check`
- **I-04:** no leaves the items without `Key`; the ID is set when the spec or bug is generated. · Expected: command says so · Check: diff review
- **I-05:** a new item in a numbered front continues the sequence without asking. · Expected: command says so · Check: diff review
- **I-06:** recommend numbering, mainly in a team, with the parallel-`NNN` reason. · Expected: command says so · Check: diff review
- **I-07:** README and docs page show an example with a link and a connected tool and the short recommendation. · Expected: both do · Check: search and diff review

**Note:** round 3 was not reviewed; this round replaces its advice text, so its review should cover both.


## Round 5 — 2026-12-24

**Branch:** `feature/010-backlog-by-front` (continue, the only available option)
**Base commit:** 332c5ec
**Risk triggers:** none

- **I-01:** text only, no code change: guide the free text of backlog items. In the template and the `backlog` command, suggest what helps whoever writes the spec: why to do it and for whom, what changes when it is done, and what is left out. A suggestion, not a field: nothing is required or validated, and an item with only a title stays valid. The agent uses what the source or the user brings and does not invent what is missing. · Expected: the command and the template say so · Check: diff review, a title-only item against `sdlc check`

**Note:** the audit of rounds 3 and 4 in `review.md` was still uncommitted and `sdlc round --apply` refuses a dirty tree, so it was committed on its own (332c5ec) before the round started.

## Round 6 — 2026-12-24

**Branch:** `change/010-r6` (new, user's choice)
**Base commit:** 35eee85
**Risk triggers:** none

- **I-01:** text only, no code change: `spec` and `bug` accept an item's `Key` as input. An existing spec or bug with that ID is handled as today; otherwise the agent looks for the `Key` in the fronts of `.sdlc/backlog/` and proceeds as with `<front>/<item>`; not found, as today. · Expected: both commands say so · Check: diff review
- **I-02:** the `backlog` command, the README, and the docs page show the `Key` as the main way to call an item that has one. · Expected: the three say so · Check: search and diff review

**Note:** not an error fix nor a criterion change: AC-08 covers a demand with no backlog item, and a `Key` found in no front stays on that path. The input form is additive, so no risk trigger applies.

## Round 7 — 2026-12-24

**Branch:** `change/010-r6` (continue, the branch of round 6)
**Base commit:** 63b6070
**Risk triggers:** none

- **I-01:** revert round 6; the ID is the item's identifier and its name only a nickname for folder and branch. `spec SDLC-011` and `bug SDLC-011` work directly: `sdlc` finds the item by `Key` across the fronts; an existing spec or bug with that ID is continued; a `Key` in more than one front is refused, naming them. · Expected: `new --from-backlog <Key>` creates from the item · Check: unit tests and a throwaway-repo run
- **I-02:** calling by `<front>/<item>` is not blocked, for any item (the user's correction during the round: only add calling by ID). · Expected: both forms work · Check: unit tests and a throwaway-repo run
- **I-03:** cover with tests and adjust commands, README, and docs to show the ID as the way to call an item. · Expected: all say so · Check: tests, search and diff review

**Criterion change:** AC-03 now creates the keyed item's spec by its `Key`, and AC-05 also refuses a `Key` that no item has or that items of more than one front have. Why: the user's instruction. Previous `Approved commit`: a0d838c (an intermediate approval, f632228, also refused `<front>/<item>` for a keyed item and was withdrawn after the user's correction). Format fixes: none.

**Note:** the first wording of the request read as keeping `<front>/<item>` only for items without a `Key`; the user corrected it before delivery.
