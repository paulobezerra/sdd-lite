# PROJECT CONTEXT — SDD Lite

**Updated:** 2026-12-12 · **Origin:** existing project (analyzed) · **Artifact language:** English (`assumption`, following the existing documentation)

## Purpose

SDD Lite is a globally installable agent skill for a lightweight, documented development workflow. It guides users through project initialization, feature and bug planning, implementation, and review across projects and agents. Evidence: `README.md`, `skills/sdd-lite/SKILL.md`.

## Stack and constraints

- **Languages/runtime:** Markdown instructions and templates; a standalone HTML/CSS/JavaScript documentation page. No application runtime, package manifest, or versioned toolchain is present.
- **Infrastructure:** `docs/` is described as a GitHub Pages site deployed from `main` / `/docs`; repository hosting configuration was not verified. The README documents consumer installation with `npx skills add paulobezerra/sdd-lite -g` (not run here).
- **Constraint:** The skill is project-agnostic; a consuming project's knowledge belongs in that project's `.specs/`, not in this skill. Evidence: `README.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`.

## Structure and boundaries

- `skills/sdd-lite/SKILL.md` routes invocations to one command file in `commands/`. Shared behavior lives in `guidelines/`; artifact shapes live in `templates/`; `agents/openai.yaml` is an agent adapter.
- `docs/index.html` is the standalone public documentation page; `README.md` explains installation, commands, and publishing.
- `.specs/` records this repository's own context. No application source, database, tests, CI, or deployment configuration is tracked.

## Commands

- **Consumer installation (documented, unverified):** `npx skills add paulobezerra/sdd-lite -g` on the host (`README.md`).
- **Full quality gate:** `python3 .autopilot/check.py` (links resolve; every command is documented in `SKILL.md`, `README.md`, and `docs/index.html`). It does not judge content: documentation changes also require a manual consistency and diff review.
- **Repository run/focused test/lint/format/static analysis:** no project command is defined; there is no CI.
- **Publishing (documented, unverified):** configure GitHub Pages to deploy `main` / `/docs` in repository settings (`README.md`).

## Optional SDD artifacts

- **Project backlog:** enabled
- **Backlog path:** `.specs/backlog.md`
- **Feature PR drafts:** enabled
- **Autopilot delivery:** `pr` (one pull request per run; the user merges)

## Conventions

The origin integration branch for new feature and bug branches is `origin/main` (explicitly selected by the user). Refresh it before creating task branches.

Implementation rules live in [implementation.md](implementation.md).

## Authorization limits

Do not commit, push, publish, deploy, send messages, or perform destructive operations without an explicit request. Do not add credentials or sensitive data to the repository. Evidence: `skills/sdd-lite/guidelines/workflow.md`.

## Current state and known risks

- The seven command procedures, four shared guidelines, and eight artifact templates are present; the README and one-page site describe the workflow. Feature workflows use five files (`feature.md`, `spec.md`, `plan.md`, `execution.md`, `review.md`); bug workflows use three (`bug.md`, `execution.md`, `review.md`).
- The quality gate checks only links and command coverage; no CI runs it.
- The README's GitHub Pages publishing instructions describe a manual setup; its live configuration was not verified.

## Open questions

- Confirm English as the language for this repository's SDD artifacts.
- Decide whether to add CI and a repository publishing configuration.
