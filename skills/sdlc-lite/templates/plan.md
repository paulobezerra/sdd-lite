# PLAN — <short title>

**Spec:** [spec.md](spec.md) · **Date:** YYYY-MM-DD · **Status:** open | approved | blocked | cancelled
**Approved commit:** <C1-short-sha> <!-- include only when Status is approved -->
**Blocked:** <reason> · **Return to:** <spec | plan | bug | code | review> <!-- include only when Status is blocked; remove on resume -->

<!-- Optional artifact: create `plan.md` only when the user asks for it or wants the work run with parallel subagents; otherwise keep tasks in `spec.md`'s `Tasks` section, even when they depend on execution order. Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, TNNN-XX, Status history, etc.) fixed in English; write prose in the project's configured artifact language. -->

## Delivery strategy

<order and dependencies; how each increment delivers usable behavior without breaking existing behavior>

## Tasks

- **TNNN-01 — <delivered functional outcome>.**
  - **Criteria:** <AC-XX covered>.
  - **Precondition:** <required state>.
  - **Scope:** <complete path, including relevant data/API/UI/docs>.
  - **Write paths:** <files or directories this task may change, tests included>.
  - **Acceptance:** given <state>, when <action>, then <observable result and relevant failures>.
  - **TDD/characterization:** <test expected to fail before the change; existing behavior to preserve, if any>.
  - **Gate:** <focused tests and task checks under quality.md; name any broad gate required for this task>.
  - **Dependencies:** <IDs or none>.

<Repeat the full format for each task. Do not add tasks for branches, isolated scaffolding, or formatting.>

## Execution waves

- **Wave 1:** <task IDs>.
- **Wave 2:** <task IDs that depend on earlier waves>.

<Every task appears in exactly one wave. Tasks in a wave have no mutual dependency and no overlapping write paths; otherwise place them in separate waves.>

## Risks and final verification

<migration, compatibility, security, operations, or browser behavior that needs an integrated test on completion; omit if tasks already cover it>

<Before Code, check that every Spec acceptance criterion (`AC-XX`) appears in at least one task and every task delivers an identifiable criterion. Record only real gaps or dependencies between increments.>

<Plan never references, reuses, or builds on POC code or branches; only the Spec's recorded POC decisions apply.>

<Code records task state and evidence in execution.md. Before a dependent task, verify predecessor changes and checks; status alone is insufficient.>

## Status history

<Optional — omit unless `blocked` or `cancelled` is used. Append a permanent entry whenever `Status` transitions to `blocked` (recording reason and return stage) or `cancelled` (recording reason), and preserve all entries on resume.>

- **YYYY-MM-DD — blocked:** <reason> · **Return to:** <spec | plan | bug | code | review>
- **YYYY-MM-DD — resumed:** <blocker cleared; restored status and return stage>
- **YYYY-MM-DD — cancelled:** <reason>
