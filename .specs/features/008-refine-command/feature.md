# FEATURE — Refine command

**ID:** 008-refine-command · **Status:** proposed · **Date:** 2026-12-12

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

- An item becomes `ready` only when its decisions, credentials and permissions are settled, everything it depends on or promises has been delivered, and the environment, quality gate, configured CLIs and model table are ready.
- Each configured CLI can answer, edit and commit unattended inside the isolated environment and retains its login across recreation.
- The owner can edit the saved model table. Refinement revisits it when the owner requests a change or adds a CLI.
