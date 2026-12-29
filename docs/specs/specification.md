# Specification

## Purpose

`sdlc-lite spec` turns a free-text need or backlog item into a proportional, verifiable `spec.md`, the entry point for all non-bug work.

## Requirements

### Requirement: Proportional content

A spec SHALL always have `Origin`, `Need`, `Scope`, `Acceptance criteria` with stable `AC-XX` IDs, and `Impacts and verifications` with a `Risk triggers` line; optional sections appear only when they have content.

#### Scenario: Low risk

- WHEN no risk trigger applies and the user asks for no alternatives
- THEN the spec has no `Alternatives` section

### Requirement: Triage

Spec SHALL continue an existing spec instead of duplicating it, and recommend the bug flow when the request is a pinpoint defect.

#### Scenario: Pinpoint defect

- WHEN the request is a small local fix of wrong behavior
- THEN the agent recommends `sdlc-lite bug`

### Requirement: Alternatives on risk

When a risk trigger applies (external library swap, data schema change, public contract change, security, irreversible operation) or the user asks, the spec SHALL present the viable options as cards with a matrix and a nonbinding recommendation, set `decision pending`, and wait for the choice.

#### Scenario: Public contract change

- WHEN the change alters a CLI and more than one option is viable
- THEN the user chooses before the spec is finished

#### Scenario: One viable option

- WHEN only one option is viable
- THEN the reason is recorded without cards or a matrix

### Requirement: Two-level investigation

A doubt SHALL be settled by a local temporary-folder verification when it needs no access, credential, or cost; otherwise by a POC that runs only after the user authorizes it, on a local `poc/` branch never pushed or merged, with a record under `pocs/`. POC code MUST NOT be reused in the delivery.

#### Scenario: POC proposed

- WHEN a verification needs external credentials
- THEN a POC plan with cost and value is presented and listed in `Open items`

#### Scenario: POC declined

- WHEN the user declines it
- THEN the record keeps the analysis and the accepted assumption

### Requirement: Inline tasks

A spec SHALL carry its tasks in its `Tasks` section, in execution order, naming any dependency in the task's `Acceptance`; it MUST omit them and direct the user to `plan` only when the user asks for `plan` or wants parallel subagents.

#### Scenario: Single task

- WHEN one task delivers the change
- THEN code can run right after approval

#### Scenario: Dependent tasks

- WHEN tasks depend only on execution order
- THEN they stay in `Tasks` and code can run right after approval

#### Scenario: Large delivery

- WHEN the agent judges the delivery large
- THEN it suggests `plan` in one line and keeps the tasks in the spec unless the user accepts

### Requirement: Readiness gate

A spec MUST NOT be approved while it has an `## Open items` section.

#### Scenario: Approval with open items

- WHEN the user asks to approve a spec with open items
- THEN the blockers are listed and the status does not change
