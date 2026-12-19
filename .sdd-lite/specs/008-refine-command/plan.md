# PLAN — Refine command

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-12 · **Status:** approved

## Delivery strategy

Ship the command, routing and public instructions together in one Markdown-focused task.

## Tasks

- **T008-01 — Refine backlog items for unattended delivery.**
  - **Requirements:** S008-01 through S008-06.
  - **Precondition:** The delegated approver has approved the Feature, Spec and Plan for Code.
  - **Scope:** Write the short `refine [ID]` procedure using the setup in the Spec. Cover item selection, decisions, credentials, POCs, Docker and the project gate, subscription probes, the model table and the readiness rule. Add command routing, document its allowed writes in the workflow, and add the invocation to the README and docs site.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** Both invocation forms reach the command. A fully settled item can become `ready` with an undelivered earlier item listed under `Depends on`. A dependency or promise involving something else that does not yet exist keeps the item `pending`, as do missing Docker, unresolved access, failed checks or an undecided table. The table weighs cost per delivered feature including corrections, proposes Top for Feature, Spec and Plan where it costs little more than Strong, and notes prices that rise with context size. Unrelated entries are preserved and manual use still works without Docker.
  - **TDD/characterization:** Before the change, the command is absent from routing and public docs. Afterward, trace the command against the Spec, including copying a new gate into the isolated clone without a host commit and keeping project credentials out of agent CLI processes.
  - **Gate:** Run `python3 .autopilot/check.py` and review links, instructions and the diff. Live Docker, subscription login and link-shortener runs are deferred until items 006–009 are delivered.
  - **Dependencies:** None.

## Execution waves

- **Wave 1:** T008-01.
