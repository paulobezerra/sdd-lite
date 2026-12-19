# PLAN — <spec name>

**Spec:** [spec.md](spec.md) · **Date:** YYYY-MM-DD · **Status:** open

## Delivery strategy

<order and dependencies; how each increment delivers usable behavior without breaking existing behavior>

## Tasks

- **TNNN-01 — <delivered functional outcome>.**
  - **Requirements:** <SNNN-XX covered>.
  - **Precondition:** <required state>.
  - **Scope:** <complete path, including relevant data/API/UI/docs>.
  - **Write paths:** <files or directories this task may change, tests included>.
  - **Acceptance:** given <state>, when <action>, then <observable result and relevant failures>.
  - **TDD/characterization:** <test expected to fail before the change; legacy behavior to preserve, if any>.
  - **Gate:** <focused tests and task checks under quality.md; name any broad gate required for this task>.
  - **Dependencies:** <IDs or none>.
  - **Complexity:** <optional 1–4 capability needed; omit when the Code default fits>.

<Repeat the full format for each task. Do not add tasks for branches, isolated scaffolding, or formatting.>

## Execution waves

- **Wave 1:** <task IDs>.
- **Wave 2:** <task IDs that depend on earlier waves>.

<Every task appears in exactly one wave. Tasks in a wave have no mutual dependency and no overlapping write paths; otherwise place them in separate waves. Use the fewest waves that respect dependencies; never make one-task waves for simple sequential edits.>

## Risks and final verification

<migration, compatibility, security, operations, or browser behavior that needs an integrated test on spec completion; omit if tasks already cover it>

<Before Code, check that every Spec requirement appears in at least one task and every task delivers an identifiable requirement. Record only real gaps or dependencies between increments.>

<Plan never references, reuses, or builds on POC code or branches; only the Spec's recorded POC decisions apply.>

<Code records task state and evidence in execution.md. Before a dependent task, verify predecessor changes and checks; status alone is insufficient.>
