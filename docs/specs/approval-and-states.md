# Approval and artifact states

## Purpose

How specs, plans, and bugs are approved, paused, and cancelled, and how `sdlc check`, `sdlc state`, and `sdlc list` enforce and report it.

## Requirements

### Requirement: Explicit approval

The agent MUST NOT set `Status: approved` without the user's explicit approval in the current session; silence, a technical choice, or a request to run a later stage is not approval.

#### Scenario: Request to code

- WHEN the user asks to code an unapproved spec
- THEN the agent refuses and asks for approval

### Requirement: Approval commits

`sdlc state <target> approved --apply` SHALL commit the artifact as `C1` (reused when already clean), write `Status: approved` and `Approved commit: <C1>`, and commit that as `C2`, with the index for a spec and never pushing.

#### Scenario: First approval

- WHEN an untracked ready spec is approved
- THEN two local commits exist and the artifact is clean

#### Scenario: Already approved

- WHEN approval is requested again and the content is intact
- THEN the result is unchanged

#### Scenario: Front with the ID line

- WHEN the spec came from the backlog and its front's only change is the item's `ID` line
- THEN `C1` also carries the front

#### Scenario: Front with other changes

- WHEN that front has other uncommitted changes
- THEN approval is refused before any commit

### Requirement: Allowed transitions

The tool SHALL approve a spec from `proposed` or `decision pending` and a plan or bug from `open`, move a spec among `proposed`, `decision pending`, and back from `approved`, reopen an approved bug as `open`, and refuse any other transition. Readiness gates are checked first.

#### Scenario: Invalid transition

- WHEN `cancelled` is asked to become `approved`
- THEN it is refused and nothing changes

#### Scenario: Plan reopening

- WHEN an approved plan is asked to become `open`
- THEN it is refused as an invalid transition

#### Scenario: Invalid input

- WHEN the status is not one of the artifact's, the current status is invalid, a required header is missing, or the target is a change record
- THEN it is refused with the reason

### Requirement: Blocking and resuming

`blocked` SHALL require `--reason` and `--return-to` (`spec`, `plan`, `bug`, `code`, `review`), record both in the header and history, and `resume` restores `approved` only if the contract is unchanged, else the pre-approval status.

#### Scenario: Resume after edit

- WHEN an approved spec was edited while blocked
- THEN resume returns it to `proposed` with no `Approved commit`

#### Scenario: Changing a block

- WHEN a blocked artifact is blocked again with another reason or stage
- THEN it is refused until resumed

#### Scenario: Resume when not blocked

- WHEN `resume` targets an artifact never blocked
- THEN it is refused

### Requirement: Cancellation

`cancelled` SHALL require `--reason`, drop `Approved commit` and `Blocked`, keep the reason in the history, and be final.

#### Scenario: Cancel

- WHEN an artifact is cancelled with a reason
- THEN plan, code, and review refuse to run on it

### Requirement: Artifact validation

`sdlc check <file, folder, or ID>` SHALL report missing headers, invalid `Status`, `Result`, or `Self-review`, inconsistent `Approved commit`, `Blocked`, or history, unknown `Relates to` IDs, missing `execution.md` sections, and approval readiness, without writing.

#### Scenario: Edited after approval

- WHEN the body of an approved spec differs from its `Approved commit` beyond approval, blocked, or history metadata
- THEN check fails with `POST_APPROVAL_BODY_MODIFIED`

#### Scenario: Ambiguous ID

- WHEN an ID matches more than one folder
- THEN it is refused listing them

#### Scenario: Bad target

- WHEN the target does not exist, is not a known artifact file, or is a folder with no contract
- THEN it is refused with the reason

### Requirement: Stage preconditions

With `--stage`, check SHALL also require what the stage needs: an intact approved spec for plan; approved spec and existing plan, or approved bug, for code and review; no blocked or cancelled artifact; and for a change record only `code` or `review` with a filled `I-NN` item.

#### Scenario: Upstream not approved

- WHEN `--stage code` runs and `plan.md` is `open`
- THEN it fails with `UPSTREAM_NOT_APPROVED`

### Requirement: Listing and index

`sdlc list` SHALL list specs, plus bugs with `--include-bugs`, filtered by `--status`, and with `--apply` regenerate `.sdlc/index.md`, which lists specs only.

#### Scenario: Regeneration

- WHEN `sdlc list --apply` runs
- THEN the index has one row per spec with ID, title, status, front, and link
