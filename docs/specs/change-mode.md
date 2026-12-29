# Change mode and rounds

## Purpose

`sdlc-lite code "<instruction>"` handles small changes with the instruction as the contract: a change record for new work, or a new round on a delivered item (`sdlc round`).

## Requirements

### Requirement: Instruction as contract

Without a matching item the instruction SHALL become `I-NN` items with expected result and check in `.sdlc/changes/<ID>[-slug]/execution.md`, implemented with no spec, plan, or approval.

#### Scenario: New change

- WHEN the user runs `code "rename the button"`
- THEN a change branch and record are created and implemented

#### Scenario: ID on another branch

- WHEN the given ID exists only on another branch
- THEN the agent shows it and asks whether to continue there

#### Scenario: Empty instruction

- WHEN no `I-NN` item is filled
- THEN `check --stage code` fails with `INSTRUCTION_MISSING`

### Requirement: Risk gate

When the instruction hits a risk trigger the agent SHALL warn once, before any change, and offer to follow without a spec, open the spec, or skip that part; size alone never stops it.

#### Scenario: Mixed instruction

- WHEN only part of the instruction is risky
- THEN the warning names only that part and the rest proceeds

#### Scenario: Spec chosen

- WHEN the user chooses to open the spec
- THEN the agent stops at the finished spec

### Requirement: Branch situation

`sdlc round <item>` SHALL fetch `origin` and report whether the item is on `origin/<base>`, the branch of its latest round, and the next round for continuing or for a new `change/<ID>-r<N>`, without changing local files.

#### Scenario: Not an item

- WHEN the target is not an item folder
- THEN it is refused

#### Scenario: Git failure

- WHEN the fetch fails or the base branch is missing
- THEN the error is shown and nothing changes

### Requirement: Branch choice

With `--branch continue|new --apply` the tool SHALL do only the user's choice and write `Pending round: N` at the top of an existing `review.md`, turning a `complete` review into `open`; it never rebases or force-pushes.

#### Scenario: Continue with dirty tree

- WHEN `continue` is applied with uncommitted changes
- THEN it is refused

#### Scenario: Merge conflict

- WHEN merging `origin` or the base conflicts
- THEN the merge is aborted with a `MERGE_CONFLICT` warning and no marker is written

#### Scenario: New not available

- WHEN `new` is applied and the item is not on the base
- THEN it is refused telling to use `continue`

#### Scenario: Apply without choice

- WHEN `--apply` is passed without `--branch`
- THEN it is refused

### Requirement: Round on an older item

In round mode, approval-validation failures and a missing `Branch` header SHALL be warnings, while blocked or cancelled items and other errors still block.

#### Scenario: Lost approval commit

- WHEN a squash merge removed the `Approved commit`
- THEN check passes with a warning and the round proceeds

### Requirement: Criterion change

A fix against an existing criterion SHALL proceed without a question; a changed criterion is confirmed once, then the item is reopened, that criterion updated, and it is re-approved through `sdlc state`.

#### Scenario: Changed criterion

- WHEN the instruction changes `AC-02`
- THEN the user's confirmation is the approval and the previous approved commit is recorded in the round entry
