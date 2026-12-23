# PLAN — Instruction-driven change with risk gates

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-23 · **Status:** approved
**Approved commit:** 41462b0

## Delivery strategy

Tool first, instructions after. `sdd.py` and `tests/test_sdd.py` are single files, so every task that touches them runs in its own wave, in this order: IDs and `new change` (T009-01), `Relates to:` (T009-02), `check`/`evidence`/`state` for changes and rounds (T009-03), `round` consultation (T009-04), `round` branch choice (T009-05), the `Pending round:` marker (T009-06). Each leaves spec and bug flows unchanged and passes `python3 -m unittest tests/test_sdd.py` before the next starts.

Instruction files do not touch `sdd.py`, so they run beside the tool tasks: the `code` path and `guidelines/change.md` (T009-07, after T009-01 fixes the template), then the `review` path (T009-08). Docs and the SKILL.md/workflow.md contract come last (T009-09), once the behavior is fixed. T009-10 proves the agent-behavior criteria in a throwaway repository and runs the gates; it changes no deliverable except to fix what it finds.

## Tasks

- **T009-01 — `sdd new change` and external IDs.**
  - **Criteria:** AC-04, first part of AC-01 (record creation).
  - **Precondition:** spec approved; current `new` accepts only `NNN` and `spec|bug`.
  - **Scope:** ID validation (1 to 16 characters of letters, digits, `_`, `-`, and `.`, starting and ending with a letter or digit, no `..`; format and use only, never reformatted), next free `NNN` across `.sdd/specs/`, `.sdd/bugs/`, `.sdd/changes/` and an enabled backlog, optional ID and slug, `new change` creating `change/<ID>[-<slug>]` and `.sdd/changes/<ID>[-<slug>]/execution.md`, no kind deduced from the ID, task IDs `T<ID>-XX` and `B<ID>-XX`, and the `## Instruction` section with `I-NN` items and the `Risk triggers` line in the execution template.
  - **Write paths:** `skills/sdd-lite/scripts/sdd.py`, `tests/test_sdd.py`, `skills/sdd-lite/templates/execution.md`.
  - **Acceptance:** given `PROJ-123`, `v1.2_a`, `BUG-45`, or no ID, when `sdd new change --apply` runs, then the folder and branch use the ID or the next free `NNN`; given `-a`, `a..b`, `a.`, a 17-character ID, or an used ID, then it is refused with no side effect.
  - **TDD/characterization:** tests for valid and refused IDs, allocation across the four sources, and no ID prefix read as a kind, failing before the change; existing `new spec` and `new bug` tests keep passing unchanged.
  - **Gate:** `python3 -m unittest tests/test_sdd.py`.
  - **Dependencies:** none.

- **T009-02 — `Relates to:` header read, validated, and written.**
  - **Criteria:** AC-05.
  - **Precondition:** T009-01 done (IDs of any form exist).
  - **Scope:** `check` parses the comma-separated `Relates to:` line, errors on an ID with no matching item folder, and exposes the list in `--json`; `list --json` exposes it too; `new` accepts a `Relates to` value and writes it into the new header.
  - **Write paths:** `skills/sdd-lite/scripts/sdd.py`, `tests/test_sdd.py`.
  - **Acceptance:** given `Relates to: 007, PROJ-9`, when `check` runs, then both IDs appear in `--json`; given an unknown ID, then `check` reports an error; given `sdd new spec --relates-to 007`, then the header holds the value.
  - **TDD/characterization:** tests for the three cases, failing before; items without the field read as before.
  - **Gate:** `python3 -m unittest tests/test_sdd.py`.
  - **Dependencies:** T009-01.

- **T009-03 — `check`, `evidence`, and `state` for changes and rounds.**
  - **Criteria:** AC-06, AC-03d (warnings), AC-03b (tool side), AC-04 (ambiguous ID), AC-08 (state refusal, flows unchanged).
  - **Precondition:** T009-02 done.
  - **Scope:** `check <target> --stage code|review` accepts a change record or a round without an approval, fails clearly when the instruction is missing or empty; in round mode approval-validation failures become additive `warnings` in `--json` with exit code 0 while `blocked` and `cancelled` still block; `evidence --apply` fills `References` and `Changed files` from Git without an upstream contract, deriving a round's commits as `Base commit..HEAD`; `state` refuses a change record; `state <spec> proposed|"decision pending" --apply` and `state <bug> open --apply` now accept `approved` as the current status (today they refuse), clear `Approved commit`, and append no extra history, so the agent never reverts a spec or bug by hand when an instruction changes a criterion; plans and cancelled items stay refused and every other transition stays as it is. Target resolution looks the ID up in specs, bugs, and changes (the ambiguity message that lists folders today now includes changes) and accepts the chosen folder path, which is how the agent resolves an ID that matches more than one item.
  - **Write paths:** `skills/sdd-lite/scripts/sdd.py`, `tests/test_sdd.py`.
  - **Acceptance:** given a change record with an instruction, when `check --stage code` runs, then it passes; given an empty instruction, then it fails; given a delivered item with a lost `Approved commit`, then round mode exits 0 with a warning; given `state <change> approved`, then it is refused; given an approved spec, when `state <spec> proposed --apply` runs, then `Status` is `proposed` and `Approved commit` is gone; given an approved bug, `state <bug> open --apply` gives `open` with no `Approved commit`; the same call on a plan or a cancelled item is refused; given an ID that exists as a spec and as a change, then the tool lists both folders and accepts the folder path chosen.
  - **TDD/characterization:** tests for each case, failing before, including the existing test that expects refusal of `approved → open` for a bug, which changes to expect the transition; spec and bug `check`/`evidence` outputs stay byte-compatible apart from the additive field.
  - **Gate:** `python3 -m unittest tests/test_sdd.py`.
  - **Dependencies:** T009-02.

- **T009-04 — `sdd round <target>` reports the branch situation.**
  - **Criteria:** AC-03c (consultation).
  - **Precondition:** T009-03 done.
  - **Scope:** new read-only `round` command that runs `git fetch origin` (references only), considers the item's own branch and every `change/<ID>-r<N>`, decides the last round, tells whether it is integrated (ancestor of `origin/<base>`, or for squash merges the entry of the last round exists in the item's `execution.md` on `origin/<base>`; the file existing there proves nothing for round 2 or later, because it arrives with the original delivery, and counts only when the last round is the original delivery), returns the recommended new branch name and its start point, and warns on no `origin`, a branch only local, or commits outside the base; text and `--json`.
  - **Write paths:** `skills/sdd-lite/scripts/sdd.py`, `tests/test_sdd.py`.
  - **Acceptance:** given a merged item, a squash-merged item, an unmerged branch, a deleted branch, and no `origin`, when `sdd round` runs in each temporary repository, then it reports the matching situation and changes no file and no local branch; given an item integrated with round 2 still outside the base, then the last round is reported as not integrated even though `execution.md` exists on `origin/<base>`.
  - **TDD/characterization:** tests with temporary repositories for the five situations plus the item integrated with round 2 still outside the base, failing before; `fetch` is the only network call and goes through `run_git`.
  - **Gate:** `python3 -m unittest tests/test_sdd.py`.
  - **Dependencies:** T009-03.

- **T009-05 — `sdd round --branch <continue|new> --apply` executes the user's choice.**
  - **Criteria:** AC-03c (execution).
  - **Precondition:** T009-04 done.
  - **Scope:** `continue` checks out the item's branch and brings it up to date with `origin` (fast-forward, otherwise merge `origin/<base>`, abort and warn on conflict); when that branch was deleted or integrated by squash merge, `continue` recreates it with the same name from `origin/<base>`, and when the old branch holds commits outside the base it does so only with the flag `--confirm-recreate`, which the agent passes only after the user answered the branch question, whose text must warn that choosing `continue` recreates the branch and what commits it would replace (that answer is the confirmation; the tool never infers it); `new` creates `change/<ID>-r<N+1>` from `origin/<base>` when the last round is integrated and from the branch holding it otherwise; never rebases, never force-pushes, never loses a commit, refuses to recreate a branch with commits outside the base without `--confirm-recreate`, warns before using a local copy when `origin` is unreachable.
  - **Write paths:** `skills/sdd-lite/scripts/sdd.py`, `tests/test_sdd.py`.
  - **Acceptance:** given each situation of T009-04, when the user's choice is applied, then the branch is on the expected start point with every earlier round and the item folder present; given a merge conflict, then the branch stays as it was and the tool warns; given `continue` on a deleted or squash-integrated branch, then it is recreated with the same name from `origin/<base>`; given commits outside the base, then it is refused without `--confirm-recreate` and recreated with it.
  - **TDD/characterization:** temporary-repository tests for both choices, the conflict abort, recreation of a deleted and of a squash-integrated branch, and the refusal without and acceptance with `--confirm-recreate`, failing before; without `--apply` nothing changes.
  - **Gate:** `python3 -m unittest tests/test_sdd.py`.
  - **Dependencies:** T009-04.

- **T009-06 — `Pending round: N` marker in `review.md`.**
  - **Criteria:** AC-03.
  - **Precondition:** T009-05 done.
  - **Scope:** when a round starts, `sdd` writes the single line `Pending round: N` at the top of the item's `review.md`; `Status` goes `complete → open` only when the previous review was `complete`, and stays when it was `corrections pending`; `complete → open` is valid only in that case; no review file yet means no marker.
  - **Write paths:** `skills/sdd-lite/scripts/sdd.py`, `tests/test_sdd.py`.
  - **Acceptance:** given a `complete` review, when a round starts, then `Status` is `open` and `Pending round: N` is present; given `corrections pending`, then `Status` and the open corrections stay and the line is added.
  - **TDD/characterization:** tests for both previous states and the invalid transition, failing before; reviews of other flows are untouched.
  - **Gate:** `python3 -m unittest tests/test_sdd.py`.
  - **Dependencies:** T009-05.

- **T009-07 — `code` accepts an instruction, with the risk warning and rounds.**
  - **Criteria:** AC-01, AC-02, AC-02b, AC-02c, AC-03, AC-03b, AC-03d (agent side), AC-10.
  - **Precondition:** T009-01 done (template and record location fixed).
  - **Scope:** new conditional `guidelines/change.md` holding the change-mode rules for `code` (instruction as contract, the five triggers and the one batched warning with three choices and recommended first, mixed instructions, triggers found mid-work, opening the spec as the explicit request to run `spec`, rounds on delivered items, branch question (its text warns that `continue` on a deleted or squash-merged branch recreates it from the base and may replace commits), the one-time criterion question with the spec or bug reverted by `sdd state` (never by hand), then `C1 → C2` redo and format-only fixes, the question screen with numbered-text fallback, which also carries the question that picks the folder when `sdd` reports an ID matching more than one item, answered by passing that folder path to `sdd`); `commands/code.md` also drops the rule that the first letter of the ID defines the flow (the folder does, and `sdd` resolves the ID) and shows task IDs as `T<ID>-XX` and `B<ID>-XX`, changing only the ID wording of the existing flows; `commands/code.md` gets the reference to it; the execution template gains the round entry shape.
  - **Write paths:** `skills/sdd-lite/guidelines/change.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/templates/execution.md`.
  - **Acceptance:** given the instruction cases of the Spec, when the rules are followed, then the stop happens before any file or branch change and only the five triggers stop the agent.
  - **TDD/characterization:** no text-only test; the behavior is proven in T009-10; spec and bug paths of `code.md` stay as they are.
  - **Gate:** manual diff review that the change rules sit only in `change.md` and that `code.md` changed only by the reference to it and by the ID wording described in Scope; `templates/` keep the `NNN-name` markers byte for byte, since `sdd.py` fills them by that exact text.
  - **Dependencies:** T009-01, T009-03 (the criterion path uses `sdd state <spec> proposed`).

- **T009-08 — `review` audits against the instruction and recorded triggers.**
  - **Criteria:** AC-07, AC-03 (review side), AC-03b (review side).
  - **Precondition:** T009-07 done.
  - **Scope:** review rules in `guidelines/change.md` and a reference in `commands/review.md`; review compares diff and `execution.md` with the recorded instruction, compares the `Risk triggers` line with the diff (an unrecorded or ignored trigger is at least `major`, a delivery contradicting a non-updated criterion is `critical`), audits the error-fix classification, writes the round's entry, removes `Pending round:`, and keeps earlier rounds below; `templates/review.md` shows the round entry and marker.
  - **Write paths:** `skills/sdd-lite/guidelines/change.md`, `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/templates/review.md`.
  - **Acceptance:** given a delivery with a planted out-of-scope change, then `review` yields a `major` finding; given a clean delivery, then `Result: pass` awaiting acceptance.
  - **TDD/characterization:** proven in T009-10; spec and bug review paths unchanged.
  - **Gate:** manual diff review that `review.md` grew only by the reference.
  - **Dependencies:** T009-07.

- **T009-09 — SKILL.md, workflow.md, README, docs page, and CHANGELOG agree.**
  - **Criteria:** AC-09.
  - **Precondition:** T009-06 and T009-08 done.
  - **Scope:** `SKILL.md` dispatch exception (a stage's rules read only when the user opens the spec from a risk warning), the conditional `change.md` in the map, new CLI limits (the `round` fetch without `--apply`, the added Git subcommands); `workflow.md` gets one sentence saying `NNN` stands for the item's ID (the templates keep the `NNN-name` marker untouched) and its frozen table (`.sdd/changes/`, `Relates to:`, `Pending round:`, `complete → open`), flows, and the write-boundary exceptions (marker by `sdd`, spec criterion edit by `code`); README, `docs/index.html`, and CHANGELOG on instruction path, rounds, trigger rule, external IDs, task IDs, record location, and review marker.
  - **Write paths:** `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`, `README.md`, `docs/index.html`, `CHANGELOG.md`.
  - **Acceptance:** given the delivered files, when read side by side, then each term and rule is stated the same way and change-mode rules are referenced, never duplicated.
  - **TDD/characterization:** none trivial; a real check by grep of each frozen term across the five files plus a link check.
  - **Gate:** `python3 tools/skill-security-gate.py` and manual consistency, link, and diff review.
  - **Dependencies:** T009-06, T009-08.

- **T009-10 — Throwaway-repository proof and final gates.**
  - **Criteria:** AC-01, AC-02, AC-02b, AC-02c, AC-03b, AC-07, AC-08, AC-10.
  - **Precondition:** T009-09 done.
  - **Scope:** exercise each agent-behavior criterion in a throwaway repository outside this one, plus the paper walkthrough of `code 007 "deixar o sdd.py mais parametrizável, tirar textos fixos do código, reduzir acoplamento e melhorar a coesão"`; run both gates; fix only what these runs expose.
  - **Write paths:** any file already listed by T009-01 to T009-09, only for fixes found here.
  - **Acceptance:** given the throwaway repository, when each criterion is run, then the recorded result matches the Spec; the walkthrough shows one warning for the public-contract parts, the rest proceeding, the 007 approval passing, and the one-time criterion question.
  - **TDD/characterization:** the full suite and security gate are the characterization.
  - **Gate:** `python3 -m unittest tests/test_sdd.py` and `python3 tools/skill-security-gate.py`.
  - **Dependencies:** T009-09.

## Execution waves

- **Wave 1:** T009-01.
- **Wave 2:** T009-02.
- **Wave 3:** T009-03.
- **Wave 4:** T009-04, T009-07.
- **Wave 5:** T009-05, T009-08.
- **Wave 6:** T009-06.
- **Wave 7:** T009-09.
- **Wave 8:** T009-10.

## Risks and final verification

`sdd.py` is one file, so the six tool tasks cannot run in parallel; the order above keeps each green before the next. T009-07 waits for T009-03 because the criterion path needs `sdd state` to revert a spec. `round` is the riskiest piece (squash-merge detection, deleted branches, conflicts): T009-04 and T009-05 test every situation of AC-03c in temporary repositories. Because T009-07 and T009-08 are instruction text, their only proof is T009-10; do not close them as done on reading alone. The public contract change is this item's own risk trigger, already accepted in the Spec.

Coverage check: AC-01 T01/T07/T10, AC-02 T07/T10, AC-02b T07/T10, AC-02c T07/T10, AC-03 T06/T07/T08, AC-03b T03/T07/T08/T10, AC-03c T04/T05, AC-03d T03/T07, AC-04 T01/T03/T07, AC-05 T02, AC-06 T03, AC-07 T08/T10, AC-08 T03/T10, AC-09 T09, AC-10 T07/T10.
