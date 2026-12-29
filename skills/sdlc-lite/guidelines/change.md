# Change mode (instruction as the contract)

Conditional guideline, read by `code` and `review` **only** when the target is a change record or a round. Never read it for spec or bug runs. It holds every rule of the mode; `code.md`, `review.md`, and `SKILL.md` only point here.

The contract is the user's instruction, recorded in `execution.md`. No spec, plan, bug, or approval is created for it. Only the five risk triggers stop the agent, never size: for an explicit `code` instruction the agent may say a change is large, and proceeds.

## 1. Which path

- `code "<instruction>"`, or `code <ID> "<instruction>"` where `<ID>` matches no item: a **change record** under `.sdlc/changes/<ID>[-<slug>]/` (`<ID>` and the slug are optional; the next free `NNN` is used when none is given).
- `code <ID> "<instruction>"` where `<ID>` is a delivered item (spec, bug, or change record): a **round** in that item's folder. The new round appends an entry to its `execution.md` and `review.md`.
- The kind of item is never deduced from the ID (`BUG-45` is just an ID). `sdlc` looks the ID up in specs, bugs, and changes. When `<ID>` is not in the working tree, run `sdlc.py new change --id <ID>` without `--apply`: `sdlc` also searches the other local and `origin` branches, and when the ID is on one of them it refuses and names the branch. Show the user that branch and ask whether to continue there (check it out; then it is a round). Only an ID found nowhere becomes a new change record, never a second item with the same ID. When it reports more than one folder, ask which item it is (see section 3) and pass `sdlc` the chosen folder path.
- Task IDs use the ID in place of `NNN`: `T<ID>-XX`, `B<ID>-XX`. A change record or round has no tasks; the `## Checks` column `Task` holds the `I-NN` item.

## 2. Risk gate (before any file, branch, or record is created)

Read the instruction and the affected code first. The five triggers are: external library swap, data schema change, public contract change, security, and irreversible operation.

- **No trigger:** proceed directly. Record `**Risk triggers:** none`.
- **A trigger:** give **one** emphatic warning, before any change (no file, branch, or record creation), naming each trigger hit, what can break, and who is affected. Offer three choices, the recommended one first with one line of justification (for example *open the spec* for an irreversible operation or a security change; *follow without a spec* for a low-impact contract change):
  1. **Follow without a spec:** implement it and record `<trigger> — user chose to proceed` in the `Risk triggers` line.
  2. **Open the spec now:** this choice is the explicit request to run `spec`. Read `commands/spec.md` (the only case where `code` reads another stage's command file), generate the spec from the instruction reusing the analysis already done, create it with `sdlc new spec`, add `--relates-to <ID>` when the instruction pointed to an item, and stop at the finished spec waiting for approval. Do not continue into `code`. Record `<trigger> — spec opened (<spec ID>)` in the `Risk triggers` line.
  3. **Skip that part:** leave it out, list it as not done in `## Pending items`, and record `<trigger> — skipped` in the `Risk triggers` line.
- **Mixed instruction:** one warning naming only the risky parts. The user decides on those; the other parts proceed with no question. When the choice is to open the spec, finish the parts without risk first and only then open the spec, on its own branch via `sdlc new spec`.
- **Trigger found during implementation:** the same warning before that part. Work already done without risk stands.

## 3. Questions

All questions needed before starting come in **one batch** on the agent's own question screen: options to choose, room for another answer, and the recommended option first and marked. An agent without that screen shows the same options numbered in text and waits. Never ask what the instruction already states. No agent-specific feature is required.

The batch holds, when they apply: the risk choice (section 2), the branch choice (section 5), and the criterion question (section 6). The question that picks the item folder when `sdlc` reports an ID matching more than one folder comes first, since it decides which item the rest refers to.

## 4. Change record (no reference item)

1. After the risk answers, run `python3 <skill-dir>/scripts/sdlc.py new change [<slug>] [--id <ID>] [--base <branch>] [--branch-name <name>] --apply`. It creates `change/<ID>[-<slug>]` (or the branch name you pass when the project names branches differently, recorded in the record's `Branch` header) and `.sdlc/changes/<ID>[-<slug>]/execution.md`. It needs no clean tree: the user's changes stay untouched and out of its files, and when Git refuses the branch switch its own error is shown. When `project-context.md` does not make the base branch clear, ask the user in the batch and pass `--base`.
2. Fill `## Instruction` in that `execution.md`: the verbatim instruction as `- **I-NN:** <text> · Expected: <observable result> · Check: <what proves it>` items, and the `**Risk triggers:**` line. `python3 <skill-dir>/scripts/sdlc.py check <target> --stage code` fails while no item is filled.
3. Implement directly (`Mode: direct`), following `commands/code.md` sections 4 to 6: red test first for new behavior, the project's applicable gate recorded in `## Checks` with its real result, `D-NN` decisions in `## Spec deviations`. The declared write paths are the files the instruction names or implies; record how they were derived as a `D-NN`.
4. Run `sdlc.py evidence <target> --apply`, then commit the implementation as `<type>(<ID>): <summary>` and `execution.md` (with the record it was created in) as `docs(<ID>): record execution`. Never push. A change record has no artifact to approve (`sdlc.py state` refuses it); the user's instruction and the risk answers are its confirmation.

## 5. Round on a delivered item

1. Run `sdlc.py check <target> --stage code --round --json`. Approval-validation failures (older format, `Approved commit` lost to a squash merge) come as `warnings` with exit code 0: tell the user, record it in the round entry, and proceed with no new approval. A missing `Branch` header is also only a warning. Every other refusal (a `blocked` or `cancelled` item, any other missing header, a decision really open) stays an error and stops the round; ask the user, or, when the instruction changes a criterion, section 6 fixes the format-only ones.
2. Run `sdlc.py round <target>` (it fetches `origin` references only). Show the situation with a recommendation and ask the branch question in the batch: **continue** on the branch holding the item's latest round (the local copy when it exists), or **new** `change/<ID>-r<N>` from `origin/<base>`, offered only when `on_base` is true. A Git failure (no `origin`, a missing branch) is shown as Git's own error and stops the round: anything done outside SDLC Lite in Git is the user's to resolve.
3. Run `sdlc.py round <target> --branch <continue|new> --apply` (add `--base <branch>` when the base is not declared, and `--branch-name <name>` when the branch to continue on, or the one to create, is off the `change/<ID>-r<N>` pattern; an item's own branch is read from its `Branch` header). `continue` merges, so it needs a clean tree; `new` does not, and keeps the user's changes. On a merge conflict the tool aborts the merge and warns: report it and stop. The same call writes `Pending round: N` at the top of the item's `review.md` (a `complete` review becomes `open`; `corrections pending` keeps its status and corrections); commit it together with `execution.md`.
4. Append one dated entry at the end of the item's `execution.md`, headed `## Round N — YYYY-MM-DD`, with the `I-NN` items, the `**Risk triggers:**` line, `**Base commit:**` (the short `HEAD` when the round starts), the branch used, any approval warning from step 1, and the error-fix classification or criterion change of section 6. Earlier rounds stay below as history.
5. Implement as in section 4, then run `sdlc.py evidence <target> --apply` (it derives the round's commits as `Base commit..HEAD` and keeps earlier evidence) and `sdlc.py check <target> --stage code`. Commit `execution.md` and `review.md` as `docs(<ID>): record round N`.

## 6. Instruction against an acceptance criterion

- **Error fix** (the instruction fixes behavior against an existing criterion without changing it): proceed with no question. The round entry names the criterion (`AC-XX`) and says it is an error fix, so `review` can audit the classification.
- **Criterion change** (the instruction changes an acceptance criterion): before changing any file, settle which criterion changes and how. When the instruction already states both, it is the user's explicit confirmation: ask nothing, name the change in the batch or the round entry, and proceed. Otherwise ask once, in the batch, and the answer is the confirmation. Either way that confirmation is the approval. Then:
  1. Fix refusals from `sdlc.py check <target> --stage code --round` that are format only (for example a missing `Branch` field) without changing content: `sdlc.py state` validates the required headers before any transition, so this comes first. A refusal of content, such as a decision really open, stops the agent to ask.
  2. Revert the item with `sdlc.py state <target> proposed --apply` (spec) or `sdlc.py state <target> open --apply` (bug). Never edit `Status` or `Approved commit` by hand.
  3. Update only that criterion in `spec.md` or `bug.md`.
  4. Run `sdlc.py state <target> approved --apply` (a new `C1 → C2` pair); `sdlc.py check <target> --stage code` then reports the new `Approved commit` intact.
  5. Record in the round entry what changed, why, what format fixes were made, and the previous `Approved commit`.
- An instruction that hits a risk trigger still gets the warning first (section 2).

## 7. Boundaries

Code may edit `spec.md` or `bug.md` only in the criterion path above, and `review.md` is written only by `sdlc` (the `Pending round:` marker) and by `review`. Everything else follows `commands/code.md`: local commits only, never push, no `.sdlc/index.md` read, no per-task review.

## 8. Review of a change record or a round

`review` reads this section only when the target is a change record or a round. It keeps `commands/review.md` for everything else, with these differences.

1. **Baseline.** Run `sdlc.py check <target> --stage review` (a change record needs a filled instruction and has no artifact to approve; a round reports approval failures as `warnings`, which `blocked` or `cancelled` still override) and `sdlc.py evidence <target>` read-only. The contract is the recorded instruction: for a round, the latest `## Round N` entry; for a change record, `## Instruction`. The diff to audit is `Base commit..HEAD` of the change record, or of that round, plus delivery working-tree changes.
2. **Instruction audit.** Compare the diff, `## Checks`, and `execution.md` with each `I-NN` item, its expected observable result, and its check. A change outside what the instruction asks, or an item without delivery, is an `R-NN` finding (`major` for an out-of-scope change, `critical` for an item that is not delivered).
3. **Risk triggers.** Compare the recorded `**Risk triggers:**` line with the actual diff against the five triggers. A trigger that applied but was recorded as `none`, or one the line shows as skipped but the diff contains, is at least `major`. A recorded `user chose to proceed` is not a finding.
4. **Criterion audit.** Audit the classification recorded in the round entry: an instruction recorded as an error fix must keep the cited `AC-XX` unchanged in meaning, and a recorded criterion change must show the updated criterion in `spec.md` or `bug.md`, the round's what/why/previous `Approved commit`, and an intact `Approved commit` from `sdlc.py check`. A delivery that contradicts a criterion that was not updated is a `critical` finding. Compare the delivery with the updated spec as well as the instruction.
5. **Record.** For a change record, `review.md` sits in the change folder with `**Source:** [execution.md](execution.md)`. For a round, write the round's entry at the top of `## Round history`, delete the `Pending round: N` line, set the header `Status`, `Result`, and `Verdict` for the latest round, and keep earlier rounds below as history, so an earlier `pass` never reads as valid for the new round. `Result: pass` completes the audit only and awaits the user's final acceptance.
6. `review` does not edit `spec.md`, `bug.md`, or `execution.md`, and creates no `pr.md` for a change record or a round.
