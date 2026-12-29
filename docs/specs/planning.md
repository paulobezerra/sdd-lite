# Planning

## Purpose

`sdlc-lite plan` is optional: on the user's request or for parallel subagents, it splits an approved spec into `plan.md` with vertical tasks and execution waves.

## Requirements

### Requirement: Approved spec required

Plan SHALL run only when `check --stage plan` finds the spec approved and intact, with no open items and neither blocked nor cancelled.

#### Scenario: Spec not approved

- WHEN the spec is `proposed`
- THEN plan stops with the diagnostics

### Requirement: When to plan

Plan SHALL be used only when the user asks for it or wants parallel subagents; dependencies between tasks alone MUST NOT require it.

#### Scenario: Spec already has tasks

- WHEN the user asks for `plan` on an approved spec that has `Tasks` and approves the plan
- THEN code and review use `plan.md` and the spec stays unchanged

### Requirement: Task breakdown

Each `TNNN-XX` task SHALL deliver verifiable behavior and list criteria, precondition, scope, write paths, acceptance, test, gate, and dependencies, and every acceptance criterion needs a task.

#### Scenario: Waves

- WHEN tasks are grouped into execution waves
- THEN tasks of one wave have no mutual dependency and no overlapping write paths

### Requirement: Plan approval

A plan SHALL stay `open` until the user explicitly approves it, and MUST NOT change the spec.

#### Scenario: Conflict with code

- WHEN the plan finds the spec contradicted by the code
- THEN the deviation is recorded in the plan and the user's approval is asked
