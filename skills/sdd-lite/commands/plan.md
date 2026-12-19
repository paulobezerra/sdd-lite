# SDD Lite · Plan

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

Turn `spec.md` into deliverable `TNNN-XX` tasks. Resolve `.sdd-lite/specs/NNN-name/spec.md`; read `.sdd-lite/project-context.md` (if missing, suggest `$sdd-lite init`), `.sdd-lite/implementation.md`, [workflow](../guidelines/workflow.md), [template](../templates/plan.md), the unified Spec, and relevant code/tests. End after Plan unless later stages were explicitly requested and their gates pass.

## 1. Prerequisites

1. Require `spec.md` `Status: approved` (or an authorized `autopilot` joint draft with `proposed` Spec; its independent joint approval of Spec and Plan is still required before Code). Always run the Spec readiness check: if "Open product questions" is not `None`, any business/scope/technology decision is unresolved, "Credentials, permissions, and access" has an incomplete item, or a POC lacks its record, go/no-go, or result decision, stop, list blockers, and return to Spec. An approved but unready Spec is blocked.
2. Confirm technical choice, requirement IDs, and observable acceptance criteria. Check conflicts with code, `project-context.md`, and `.sdd-lite/implementation.md` without editing Spec. Never reference or reuse POC code or `poc/…` branches—only recorded Spec decisions apply. Record any deviation and impact in Plan, ask explicit approval for contract changes, and keep affected dependencies pending.
3. Inventory affected layers/consumers/risks (data/migration, domain, API, UI, security, operations); omit untouched layers.

## 2. Slice into tasks

1. Order tasks by dependency and risk. Each `TNNN-XX` delivers a complete, verifiable vertical slice (migration, backend, API, UI, tests, docs) with prerequisites, success, failure, and preserved contract. Put technical setup in the first task that uses it (no standalone branch, scaffolding, or formatter tasks).
2. Keep tasks small: one behavior each, completable and testable by a medium model in one session, with target files/functions, inputs, outputs, error cases, linked requirements, dependencies, failing-first test (or real check for non-behavioral tasks), and applicable gate (see [quality](../guidelines/quality.md) when defining gates).
3. Populate **Write paths** for every task (tests included) and group all tasks into ordered **Execution waves** (each task in one wave, after all its dependencies). Size proportionally: use the fewest vertical tasks that meet the requirements and never split a simple edit into artificial tasks or waves. Set optional **Complexity** (`1`–`4`, the capability needed) only when it differs from the Code default (`2`), so the runner can choose a cheap node for mechanical work.

## 3. Audit and write

1. Verify requirement → task → acceptance coverage and integration risks (data preservation, HTTP contract, authorization, browser).
2. Audit waves: tasks in the same wave must have **no mutual dependency and no overlapping write paths**; split into separate waves if independence cannot be proven. Group only genuinely parallel tasks; the independent approver rejects bloated plans and artificial waves.
3. Write `plan.md` from the template using stable IDs, each task ID/title as a parent list item and each field (`Requirements`, `Precondition`, `Scope`, `Write paths`, `Acceptance`, `TDD/characterization`, `Gate`, `Dependencies`, then optional `Complexity`) on its own source line as a nested Markdown bullet in that order. Keep `Status` non-approved until explicit user approval (changes only `Status` to `approved`). Deliver link, execution order, and any gaps blocking Code.
