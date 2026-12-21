---
name: sdd-lite
description: "Lightweight spec-driven development workflow for any project. Commands: init (create/update the project context), feature, spec, plan, code, bug (short flow for a pinpoint bug), review. Use when the user invokes $sdd-lite or /sdd-lite <command>, or asks to start a feature, write a spec or plan, implement a plan task, fix a bug through the SDD flow, or audit delivered work."
license: MIT
metadata:
  version: "1.0"
---

# SDD Lite

## Goal and values

Apply these criteria at every stage of the workflow:

- **Goal:** Being lite means delivering at the same level as other market players (Spec Kit, OpenSpec, Kiro) while eliminating their bureaucracy.
- **Values:**
  - **Economical:** more economical than other players (lower total token spend per delivered feature).
  - **Agile:** more agile than other players (fewer steps, approvals, and user interactions to delivery).
  - **Efficient:** same level as other players (nothing mechanical decided or performed by hand by the agent; no rework).
  - **Effective:** same level as other players (right, safe, reviewed, and documented delivery).
- **Decision rule:** Bureaucracy cuts that drop efficiency or effectiveness below market level do not enter; controls that only add a step without improving efficiency or effectiveness come out.

Invocation: `$sdd-lite <command> [ID or free text]` (Codex) · `/sdd-lite <command> [ID or free text]` (Claude Code and others). `code` takes parameters: `code <scope> agent=<name> [reviewer=<name>] [commit=no]`, with scope a task ID, `all <target>`, `corrections <target>`, or one `R-NN`/`P-NN`. If the agent has no native syntax, the user may say "run sdd-lite <command>".

## Dispatch

Take the first word after `sdd-lite` as the command, read **only** that command file (paths relative to this skill's directory), and execute it. The remainder is the user's ID or context.

| Command | File | Purpose | Artifact (in the user's project) |
|---|---|---|---|
| `init` | [commands/init.md](commands/init.md) | Create or refresh the project context and implementation conventions (empty or existing project) | `.specs/project-context.md`, `.specs/implementation.md`, enabled backlog (default `.specs/backlog.md`) |
| `feature` | [commands/feature.md](commands/feature.md) | Define the product need | `.specs/features/NNN-name/feature.md` |
| `spec` | [commands/spec.md](commands/spec.md) | Choose and write the technical contract; a Spec readiness gate blocks approval with open decisions or undefined credentials; a POC only as a last resort | `.../spec.md`, optional `pocs/POC-NN-slug.md` |
| `plan` | [commands/plan.md](commands/plan.md) | Split the spec into tasks with write paths and execution waves | `.../plan.md` |
| `bug` | [commands/bug.md](commands/bug.md) | One-step flow for a pinpoint bug (replaces feature → spec → plan) | `.specs/bugs/NNN-name/bug.md` |
| `code` | [commands/code.md](commands/code.md) | Orchestrate worker subagents (`agent=<name>`) that implement a task, `all` tasks in execution waves, or Review corrections (feature **or** bug); asks for scope and agent when missing; local per-task commits | appends execution status, evidence, and decisions to `execution.md` in that workflow folder |
| `review` | [commands/review.md](commands/review.md) | Audit the delivered work (feature **or** bug), including a decision audit (`P-NN`) | `review.md` in the feature/bug folder, plus `pr.md` for an enabled feature PR draft |

No command, an unknown command, or `help`: list this table and ask which one to run. Do not guess. By default, execute only the requested command. If the user explicitly requests several commands, Code IDs, or the whole Plan, execute the requested scope in dependency order and preserve each stage gate; completing a step alone never authorizes the next one.

## Flows

- **Feature:** `feature → spec → plan → code → review` (artifacts: feature, spec, plan, execution, review, an optional PR draft during Review, and optional `pocs/` records from Spec).
- **Bug:** `bug → code → review` (artifacts: bug, execution, review). The bug command triages first; if the problem is not a pinpoint bug it redirects to the feature flow.
- `code` runs through an orchestrator and worker subagents; `all` follows the Plan's execution waves, and each task ends in a local commit that is never pushed. Without `agent=<name>` it asks first, and it refuses or needs `agent=none` when the agent cannot start subagents.
- `code` and `review` serve both flows: the ID tells them which (`T…` = feature task, `B…` = bug task) and they work inside that item's folder.

## Shared rules (read when needed, not on every call)

- [guidelines/workflow.md](guidelines/workflow.md) — approval gates, immutability between steps, context guidance, stage write boundaries, branches, and change policy. **Every command applies it.**
- [guidelines/specification.md](guidelines/specification.md) — used by `spec`.
- [guidelines/poc.md](guidelines/poc.md) — used by `spec` only when analysis cannot settle a doubt.
- [guidelines/quality.md](guidelines/quality.md) — used by `code`, `bug`, `review`.
- [guidelines/review.md](guidelines/review.md) — used by `review`.
- [templates/](templates/) — one per artifact (including `poc.md` for a feature's optional `pocs/` records).

## Project-specific knowledge

This skill is project-agnostic. Project knowledge lives in two files created by `init`: `.specs/project-context.md` (stack, structure, commands, limits) and `.specs/implementation.md` (boundaries, contracts, security, data and testing conventions). Every command reads the first; `spec`, `code`, `bug` and `review` also read the second; if it is missing, tell the user to run `$sdd-lite init` (or proceed with a warning if they insist).

Init also saves independent backlog and feature PR draft preferences in project context. It initializes an enabled backlog from [templates/backlog.md](templates/backlog.md), or reuses its documented active in-project path. Existing files and manual entries survive refresh or decline. Init creates no PR draft; other commands do not ask preference questions, and missing preferences preserve legacy behavior. See the shared workflow and Init procedure for resolution rules.
