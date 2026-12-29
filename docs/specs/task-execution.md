# Task execution

## Purpose

`sdlc-lite code` implements approved tasks and review corrections and leaves a minimal record anchored in Git, produced with `sdlc evidence`.

## Requirements

### Requirement: Scope selection

Code SHALL run `code <scope> [agent=<name>] [commit=no]`, the scope being a task ID, `all`, `corrections`, one `R-NN` or `P-NN`, or an instruction; a missing or ambiguous scope is asked before anything is written.

#### Scenario: No scope

- WHEN the user runs `sdlc-lite code` with several eligible tasks
- THEN the agent lists them and waits

### Requirement: Contract gate

Code MUST NOT start unless the upstream contract passes `check --stage code` and the task's dependencies are verified complete.

#### Scenario: Invalidated approval

- WHEN the spec was edited after approval
- THEN code refuses and points to re-approval

### Requirement: Direct or delegated

Code SHALL implement in the session agent unless `agent=<name>` is given; an unavailable or unknown agent stops the run with nothing written, without falling back.

#### Scenario: Unknown agent

- WHEN `agent=nobody` is passed
- THEN alternatives are offered and nothing is written

### Requirement: Verified tasks

Each task SHALL start from a failing test for new behavior, stay within its write paths, run its checks, and never record an unrun check as `pass`.

#### Scenario: Check not runnable

- WHEN a required check cannot run
- THEN it is recorded `not run` with exit code `n/a`

### Requirement: Local commits

Unless `commit=no`, code SHALL commit each task's write paths and then `execution.md` locally, and MUST NOT push; uncommitted user changes in those paths make it stop and ask.

#### Scenario: Pending task

- WHEN a task ends `PENDING`
- THEN partial work is committed as `wip(<task ID>)`

### Requirement: Blockers

Code SHALL solve implementation blockers within the contract and record them as `D-NN`; a missing decision, credential, or permission leaves the task `PENDING`, routed to spec or bug, while independent tasks continue.

#### Scenario: Missing credential

- WHEN a task needs an unapproved credential
- THEN it is listed in `Pending items` and not improvised

### Requirement: Multi-task runs

`all` SHALL run tasks in wave or listed order (waves in parallel only with `agent=`), and `corrections` SHALL take open `critical` and `major` findings and blocking code-routed points, sequentially.

#### Scenario: Nothing to correct

- WHEN `corrections` runs with no open blocking item
- THEN the agent says so and writes nothing

#### Scenario: Prerequisite pending

- WHEN a task needs the result of a `PENDING` task, or code cannot tell whether it does
- THEN it is not implemented and the reason is recorded

#### Scenario: Upstream point

- WHEN a `P-NN` is routed to spec
- THEN code does not run it and lists it as pending

### Requirement: Evidence collection

`sdlc evidence <target> [--base <sha>] --apply` SHALL create `execution.md` if absent and rewrite only `References` with approved commit, base commit, delivery commits (appending to those recorded), and changed files.

#### Scenario: Second run

- WHEN new commits exist since the last run
- THEN earlier commit lines and check rows are preserved

### Requirement: Evidence refusals

`sdlc evidence` SHALL refuse a missing or unapproved upstream contract, a change record without `execution.md`, a missing `References` section, an unknown or malformed commit SHA, a round with no `Base commit`, and a change record with no base.

#### Scenario: Unapproved contract

- WHEN the spec is `proposed`
- THEN nothing is written
