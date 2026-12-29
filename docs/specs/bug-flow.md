# Bug flow

## Purpose

`sdlc-lite bug` diagnoses a pinpoint defect in one step, writing `bug.md` as diagnosis and task contract, in place of spec and plan.

## Requirements

### Requirement: Triage

The bug command SHALL proceed only when the expected behavior is already clear, the cause is local, no POC or design choice is needed, and no risk trigger applies; otherwise it names the failed criterion and recommends spec, unless the user insists, which is noted in `bug.md`.

#### Scenario: Larger than triaged

- WHEN diagnosis shows a schema change is needed
- THEN the agent stops and recommends spec, summarizing the findings

### Requirement: Diagnosis

`bug.md` SHALL record observed and expected behavior, reproduction, root cause with file evidence, the smallest fix and what must not change, and `BNNN-XX` tasks with a regression test expected to fail first.

#### Scenario: Untestable behavior

- WHEN the bug cannot be tested automatically
- THEN the task names a real manual or environment check and why

### Requirement: Bug readiness

A bug MUST NOT be approved unless `Open decisions` is `None`, and the fix is not applied by this command.

#### Scenario: Open decision

- WHEN a decision is still listed
- THEN the blockers are shown and the status stays `open`
