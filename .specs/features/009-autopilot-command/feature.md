# FEATURE — Autopilot command

**ID:** 009-autopilot-command · **Status:** proposed · **Date:** 2026-12-12

**Branch:** `feature/009-autopilot-command`

## Business need

Project maintainers must return to approve each stage and start the next one, even when a refined backlog already contains every decision needed for delivery.

## Desired outcome

Run ready backlog items in order inside the isolated project environment. Each feature gets a fresh orchestrator that follows the existing flow, uses independent approval, and leaves enough evidence to understand or resume the run.

## Boundaries and context

- Source item [009-autopilot-command](../../backlog.md#009-autopilot-command--ready) uses the readiness, dependencies, environment, and model decisions from item 008.
- Deliver to the project's chosen `local` or `pr` level. Publication is a separate host action. Production delivery is item 010.
- Keep manual SDD Lite usable without Docker. Run the live Docker, subscription login, and link-shortener validation after items 006–009 are delivered.

## Success signals

- Ready items proceed without prompts. A blocked item stops its dependents while independent items continue.
- A blocked item can resume after an independent item advances integration. It keeps its work and evidence, and the combined result meets acceptance and passes the project quality gate before delivery.
- The maintainer can see what passed, what stopped, and where to resume. Slow or quiet work can finish, and a dropped connection can resume the same agent session where the CLI supports it.
- A simple feature takes less than 30 minutes of active work. The run protects the maintainer's subscription reserves and leaves publication under host control.

## Product questions

None.
