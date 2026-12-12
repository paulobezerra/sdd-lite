# SDD Lite · Plan

Turn a selected `spec.md` into deliverable `TNNN-XX` tasks. Read `.specs/project-context.md` (if missing, suggest `$sdd-lite init`), [workflow](../guidelines/workflow.md), [quality](../guidelines/quality.md), the [template](../templates/plan.md), Feature, Spec, and relevant code/tests. By default, perform Plan only; continue to Code only when the user explicitly included it in the requested scope and its gates pass.


## 1. Check prerequisites

1. Require `spec.md` to have `Status: approved`; if not, stop and identify the missing approval. In an authorized autopilot joint draft, a proposed Spec may proceed to Plan for the separate joint approval; its readiness gate still applies. Check the readiness gate on every Spec, approved or not: if "Open product questions" is not `None` or "Credentials, permissions, and access" has an incomplete item, stop, list the blockers, and send the user back to Spec. A legacy approved Spec without the credentials section counts as `None`, unless a task needs a credential, which Plan records as a pending upstream gap. Confirm the technical choice is recorded, requirements have IDs, and acceptance criteria are observable. Check conflicts with Feature, current code, project-context, and `.specs/implementation.md`. Do not change Feature or Spec. Never reference or reuse POC code or `poc/…` branches in tasks; only the Spec's recorded decisions apply. Record any deviation and its impact in the Plan, request explicit user approval for a contract change, and leave affected dependencies pending until decided.
2. Make a short inventory of requirements, consumers, and risks that require work: data/migration, domain, API, UI, security, and operations as applicable. Do not create tasks for layers the feature does not touch.

## 2. Divide into increments

1. Order tasks by dependency and risk. Each ID must deliver usable, verifiable behavior with prerequisites, success, relevant failure, and preservation of the prior contract. Include everything needed to complete that slice: migration, backend, API, UI, tests, and documentation. Technical preparation belongs in the first task that uses it; branches, isolated scaffolding, and formatters are not functional increments.
2. Cite requirements covered by each task and dependencies between IDs. State the test expected to fail before implementation and the applicable gate; for non-behavioral changes, specify a real check instead of a trivial test. Keep tasks small: one behavior each, finished and tested by a medium model in one session, with the files and functions to change, inputs, outputs, error cases, and the proving test already decided; divide anything larger into slices that each deliver a usable result.
3. For each task, fill **Write paths** with every file or directory it may change, tests included. Group tasks into ordered **Execution waves**: every task in exactly one wave, and a task after all the tasks it depends on.

## 3. Audit the Plan before delivery

1. Check requirement → task → acceptance/verification: every implementable requirement needs a task, and every task must deliver a Spec outcome. Check dependency order and final integration risks, especially data preservation, HTTP contract, authorization, and browser behavior where affected.
2. Audit the waves: tasks in one wave must have no mutual dependency and no overlapping write paths. When independence cannot be shown, split them into separate waves; never deliver a wave that violates these rules.
3. Write `plan.md` from the template with stable IDs. Keep each task ID/title as a parent list item and each field (Requirements, Precondition, Scope, Write paths, Acceptance, TDD/characterization, Gate, Dependencies) on its own source line as a nested Markdown bullet, in that order. Repeat this structure for every task so fields remain separate list items when rendered; ordinary line wrapping is insufficient. Keep Plan Status non-approved until the user explicitly approves the completed Plan. Approval changes only Status to `approved`; creating or refining the Plan does not imply approval. Deliver the link, execution order, and any gaps that still prevent Code.
