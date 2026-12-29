# Review

## Purpose

`sdlc-lite review` audits a delivery against its contract and the real Git diff, and records the result in `review.md`.

## Requirements

### Requirement: Independent audit

Review SHALL compare the approved contract (or recorded instruction), the diff from the base commit, `execution.md` claims, conventions, and checks it runs itself; the first audit runs the full suite and gates, later ones run checks proportional to the corrections. It MUST NOT implement, commit, or edit upstream artifacts or `execution.md`.

#### Scenario: Blocked artifact

- WHEN the contract is `blocked` or `cancelled`
- THEN review writes nothing

#### Scenario: Out-of-scope change

- WHEN a file outside the declared scope changed
- THEN it is a `major` or `critical` finding

### Requirement: Findings and decisions

Each finding SHALL have an `R-NN` ID, severity `critical`, `major`, or `minor`, evidence, correction, and acceptance; divergent decisions of Code, including reused POC code, become blocking or non-blocking `P-NN` points.

#### Scenario: Re-audit

- WHEN corrections are reviewed
- THEN the same file is updated keeping IDs and history

### Requirement: Consolidated result

The header SHALL give `Result`: `blocked` for an upstream defect, invalid approval, or unrun mandatory gate; `changes_requested` for open `critical` or `major` findings or blocking points; otherwise `pass`, which awaits the user's final acceptance.

#### Scenario: Only minor findings

- WHEN the only open findings are `minor`
- THEN the result is `pass`

### Requirement: Self-review flag

`Self-review` SHALL be `yes` when code and review ran in the same session, `no` only when the user says another agent implemented, else `unknown`, and MUST NOT be inferred or act as a gate.

#### Scenario: Unknown author

- WHEN nothing states who implemented
- THEN the flag is `unknown`

### Requirement: Feature PR draft

When the saved preference is enabled, a feature audit SHALL write or update `pr.md` beside `review.md`, keeping compatible user edits and publishing nothing.

#### Scenario: Disabled

- WHEN the preference is disabled or unresolved, or the item is a bug
- THEN no `pr.md` is touched

#### Scenario: Draft failure

- WHEN `pr.md` cannot be read or written
- THEN the audit is kept and the failed path and error are reported
