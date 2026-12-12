# FEATURE — Refine command

**ID:** 008-refine-command · **Status:** approved · **Date:** 2026-12-12

**Branch:** `feature/008-refine-command`.

## Business need

Project owners preparing a backlog for unattended delivery need to settle decisions, access and tooling while they are available. Missing prerequisites stop work once the owner leaves.

## Desired outcome

The owner runs `refine` to settle each item's technical decisions and prepare an isolated environment. An item marked `ready` can proceed without further interaction.

## Boundaries and context

- **Included** — item decisions, access, authorizations, necessary POCs, the isolated environment, the project quality gate, CLI readiness and the owner-approved model table. [Backlog item 008-refine-command](../../backlog.md#008-refine-command--ready)
- **Out of scope** — unattended execution, quota-based model selection and production delivery. Manual use remains available without Docker.
- **Product constraints** — Docker is the default for isolation. Agent CLIs use the owner's subscriptions. Only application processes receive project credentials, and refinement shows only variable names. Shared decisions stay in the Init artifacts and item-specific decisions stay in the backlog item.

## Success signals

- An item becomes `ready` when its decisions, credentials and permissions are settled and the environment, quality gate, configured CLIs and model table are ready. It may rely on an earlier backlog item listed under `Depends on` before that item is delivered. A dependency or promise involving anything else that does not yet exist keeps the item pending.
- Each configured CLI can answer, edit and commit unattended inside the isolated environment and retains its login across recreation.
- The owner decides on an editable model table based on cost per delivered feature across the whole workflow, including corrections. The proposal recommends Top for Feature, Spec and Plan where it costs little more than Strong and notes prices that rise with context size. Refinement revisits the table when the owner requests a change or adds a CLI.
