# SPEC — Project goal and four values in README, docs page, and skill entry point

**ID:** 000-goal-and-values · **Status:** approved · **Date:** 2026-12-21

## Problem, baseline, and goal

Maintainers and agents working on SDD Lite do not see the project's definition of "lite", its four core values with market-relative targets, or its trade-off decision rule in the repository's primary entry points. Those definitions currently exist only in [sdd-lite-backlog-de-melhorias.md](../../../sdd-lite-backlog-de-melhorias.md) and ad-hoc prompts.

**Verified baseline:**
- [README.md](../../../README.md) (95 lines) opens with `# SDD Lite`, a one-line summary, a docs link, and `## Install`, followed by `## Quick start`, `## Commands`, `## Code: orchestrator and workers`, `## Flows`, `## Rules in short`, `## What lands in your project`, `## Repository layout`, `## License`, and `## Publishing the docs`. It contains no statement of the goal, the four values with market-relative targets, or the decision rule.
- [skills/sdd-lite/SKILL.md](../../../skills/sdd-lite/SKILL.md) (49 lines) opens with YAML frontmatter (`name`, `description`, `license`, `metadata`), `# SDD Lite`, `Invocation:`, and `## Dispatch`. It contains no statement of the goal, the four values, or the decision rule.
- [docs/index.html](../../../docs/index.html) (177 lines) is a standalone single-file HTML document with inline CSS and JavaScript (`<nav>`, `<header class="hero">`, `<section id="install">`, `<section id="flows">`, `<section id="commands">`, `<section id="artifacts">`, `<section id="rules">`, `<section id="faq">`, `<footer>`). It contains no statement of the goal, the four values, or the decision rule.
- No build toolchain, package manifest, templating step, or automated test suite exists in the repository (`.specs/project-context.md`, `.specs/implementation.md`).

**Expected outcome:** `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` all present the same canonical project goal, four values with market-relative targets, and decision rule; no workflow, command, stage gate, or artifact template changes; and existing contradictory statements in those three files are left unmodified and documented as open points in `.specs/features/000-goal-and-values/review.md`, each linked to the backlog item (`001`–`013`) that will address it.

## Scope and constraints

- **Included:**
  - Defining one canonical English formulation for the goal, four values with market-relative targets, and decision rule.
  - Adding that canonical formulation to the opening of `README.md` (before `## Install`).
  - Adding that same canonical formulation concisely to `skills/sdd-lite/SKILL.md` (before `## Dispatch`), framed as a criterion the agent applies at every stage.
  - Mirroring that same canonical formulation into `docs/index.html` (before `<section id="install">`), preserving the standalone single-file HTML/CSS/JS structure and light/dark theme styling.
  - Auditing `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` during Review to record existing statements that contradict the goal or values as non-blocking open points in `.specs/features/000-goal-and-values/review.md`, each linked to its backlog item (`001`–`013`).
- **Out of scope:**
  - Modifying any command procedure (`skills/sdd-lite/commands/`), shared guideline (`skills/sdd-lite/guidelines/`), artifact template (`skills/sdd-lite/templates/`), or agent adapter (`skills/sdd-lite/agents/`).
  - Rewriting, softening, or removing existing statements in `README.md`, `skills/sdd-lite/SKILL.md`, or `docs/index.html` that contradict the goal or values (deferred to backlog items `001`–`013`).
  - Introducing build scripts, generators, or external dependencies.
- **Constraints:**
  - Single shared formulation across all three target files (`feature.md`).
  - `skills/sdd-lite/SKILL.md` must stay concise so loading the entry point does not add unnecessary token overhead (`feature.md`).
  - Skill remains project-agnostic and multi-agent compatible (`feature.md`, `.specs/project-context.md`, `.specs/implementation.md`).
  - Stage write boundaries remain intact: `code` edits only the three target documentation/skill files (plus `execution.md`); `review` owns `.specs/features/000-goal-and-values/review.md` (`skills/sdd-lite/guidelines/workflow.md`).

## Decision brief — complete before asking the user to choose

**Verified baseline:** `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` are static, hand-maintained files with no build pipeline or runtime (`.specs/project-context.md`). `skills/sdd-lite/` is distributed independently as a global skill directory, so `SKILL.md` cannot rely on reading `README.md` from the repository root.

**Feature decision drivers:**
- **Hard constraints (from `feature.md`):**
  1. Exact same formulation of the goal, four values with market-relative targets, and decision rule across `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html`.
  2. Visible before installation and command details in both `README.md` and `docs/index.html`.
  3. Concise presentation in `skills/sdd-lite/SKILL.md` framed as a criterion the agent applies at every stage.
  4. Zero changes to workflows, commands, stage gates, templates, or existing contradictory text in the three target files.
  5. Existing contradictions recorded as open points in `.specs/features/000-goal-and-values/review.md`, each linked to the backlog item (`001`–`013`) that will resolve it.
  6. Project-agnostic, multi-agent compatible, and consistent with the repository's zero-toolchain stack.

**Recommendation:** Proceed with the single viable solution — directly authoring one canonical text block inline in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` (with a dedicated section before `#install` in `docs/index.html`), leaving existing contradictory statements untouched, and recording those contradictions as linked open points in `review.md` during Review.

**Why relevant alternatives fail:**
- **Single-source generation script / templating pipeline** (generating or syncing the three files from a shared source): Violates the repository's zero-runtime/zero-toolchain baseline (`.specs/project-context.md`), adds maintenance and installation surface outside the Feature's scope, and introduces skill-level scripting before backlog items `001`/`007` establish script conventions.
- **Link-only reference** (defining the goal and values in `README.md` and linking to it from `SKILL.md` and `docs/index.html`): Violates hard constraints 1–3. Installed global skills only ship `skills/sdd-lite/`, so `SKILL.md` cannot depend on `README.md`; forcing an agent to fetch an external file adds token overhead and breaks multi-agent self-containment; and `docs/index.html` readers would not immediately see the goal, values, and decision rule before installation.
- **Editing or removing existing contradictory statements in-place**: Violates hard constraint 4 and the Feature's explicit out-of-scope boundary, which defers all contradiction fixes to backlog items `001`–`013`.

**Decision requested:** None — proceed with the only viable solution. This does not approve the Spec.

## Technical solution

**Technical decision:** 2026-12-21 — Single clearly evident solution selected from repository and Feature constraints: place one canonical formulation directly in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html`, leave existing contradictory text untouched, and record existing contradictions in `review.md` during Review.

- **Selected solution — Direct canonical authoring across the three entry points:**
  - **Estimated code impact:** low.
  - **Affected components:** `README.md`, `skills/sdd-lite/SKILL.md`, `docs/index.html` (implemented in Code); `.specs/features/000-goal-and-values/review.md` (authored in Review).
  - **Fit and caveats:** Meets every hard constraint with minimal diff and zero new dependencies. Because the canonical block is maintained in three static files, consistency is verified explicitly by exact text comparison during Code and Review.
  - **Non-applicable criteria:** Persistence/migrations, HTTP/auth contracts, runtime performance, and external infrastructure do not apply (documentation and Markdown skill instructions only).

**Reason for the decision:** The repository is purely static Markdown and one standalone HTML file with no build system, and the Feature explicitly requires the same formulation to appear inline in all three files without changing workflows or existing contradictory statements. All alternatives either violate hard Feature constraints or introduce unjustified tooling.

## Open product questions

None

## Credentials, permissions, and access

None

## Proofs of concept

None

## Requirements

### Canonical formulation (shared across S000-01, S000-02, and S000-03)

All three target files must use the exact wording below for the goal, the four values with their market-relative targets, and the decision rule (formatting may adapt to Markdown prose/list vs. HTML cards/callout, without altering the wording):

- **Goal:** Being lite means delivering at the same level as other market players (Spec Kit, OpenSpec, Kiro) while eliminating their bureaucracy.
- **Values:**
  - **Economical:** more economical than other players (lower total token spend per delivered feature).
  - **Agile:** more agile than other players (fewer steps, approvals, and user interactions to delivery).
  - **Efficient:** same level as other players (nothing mechanical decided or performed by hand by the agent; no rework).
  - **Effective:** same level as other players (right, safe, reviewed, and documented delivery).
- **Decision rule:** Bureaucracy cuts that drop efficiency or effectiveness below market level do not enter; controls that only add a step without improving efficiency or effectiveness come out.

### Functional requirements

- **S000-01 — README opening framing**
  - **Affected consumers:** Maintainers, contributors, and users reading `README.md`.
  - **Behavior:** Given `README.md` opened from the top, immediately after `# SDD Lite` (and before `## Install`), the file presents the canonical **Goal**, the four **Values** with their market-relative targets, and the **Decision rule** using the exact canonical formulation. Existing sections from `## Install` onward remain unchanged, including any statements that contradict the goal or values.

- **S000-02 — Skill entry point framing**
  - **Affected consumers:** Any coding agent loading `skills/sdd-lite/SKILL.md`.
  - **Behavior:** Given `skills/sdd-lite/SKILL.md` loaded at invocation, immediately after `# SDD Lite` and before `Invocation:` / `## Dispatch`, the file presents a concise section (e.g., `## Goal and values`) framed with a single sentence stating that the agent applies these criteria at every stage, followed by the exact canonical **Goal**, four **Values**, and **Decision rule**. YAML frontmatter, `Invocation:`, `## Dispatch`, `## Flows`, `## Shared rules`, and `## Project-specific knowledge` remain unchanged in behavior and wording.

- **S000-03 — Public docs page mirroring**
  - **Affected consumers:** Readers visiting `docs/index.html` (GitHub Pages).
  - **Behavior:** Given `docs/index.html` rendered in a browser, immediately after `<header class="hero">` and before `<section id="install">`, a dedicated section (e.g., `<section id="values">`, linked from `<nav>` before `Install`) presents the exact canonical **Goal**, four **Values** with their market-relative targets, and **Decision rule** using the page's existing single-file inline CSS design tokens and components (`.wrap`, `.grid`, `.card`, `.note`) with full light/dark theme compatibility. Existing sections from `#install` onward, inline theme toggle, and copy-install-command script remain unchanged and functional.

- **S000-04 — Zero behavioral or template drift**
  - **Affected consumers:** All SDD Lite commands, guidelines, templates, and adapters.
  - **Behavior:** No files under `skills/sdd-lite/commands/`, `skills/sdd-lite/guidelines/`, `skills/sdd-lite/templates/`, or `skills/sdd-lite/agents/` are modified. Existing statements in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` that contradict the goal or values are preserved unmodified.

- **S000-05 — Contradiction inventory in Review**
  - **Affected consumers:** Maintainers executing backlog items `001`–`013`; `review` stage.
  - **Behavior:** During Review (not Code, preserving stage write boundaries), `.specs/features/000-goal-and-values/review.md` records an explicit list of open points enumerating every existing statement in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` that contradicts the goal or any of the four values. Each open point cites: (1) file path and statement/section, (2) which value(s) or rule it contradicts, and (3) the backlog item ID (`001`–`013` in `sdd-lite-backlog-de-melhorias.md`) that will address it. Because modifying those statements is explicitly out of scope for `000`, these recorded open points are non-blocking for approving/completing `000`.

## Contracts, data, and security

- **File and layout contracts:**
  - `README.md` retains valid GitHub-flavored Markdown and all existing headings/anchors (`#install`, `#quick-start`, `#commands`, etc.).
  - `skills/sdd-lite/SKILL.md` retains valid YAML frontmatter (`name`, `description`, `license`, `metadata`) and keeps the added goal/values block concise (target: ≤ 12 lines) to minimize token overhead on every skill invocation.
  - `docs/index.html` remains a single self-contained HTML5 file with inline CSS and JavaScript, valid markup, accessible heading hierarchy (`h1` → `h2` → `h3`), and working `#theme` and `#copy` controls in both light and dark themes.
- **Security and privacy:** No secrets, credentials, external scripts, or third-party assets are introduced.
- **Data and migrations:** Not applicable.

## Acceptance and verification criteria

- **Success — README opening (S000-01):**
  - Given the updated `README.md`, when inspected from top to bottom, then the canonical Goal, four Values with market-relative targets, and Decision rule appear verbatim before `## Install`, and all existing sections below remain intact.
  - Test: Manual text verification and `git diff README.md`.
- **Success — Skill entry point (S000-02):**
  - Given the updated `skills/sdd-lite/SKILL.md`, when inspected, then YAML frontmatter is intact, the exact canonical Goal, four Values, and Decision rule appear concisely before `## Dispatch` framed as a criterion applied at every stage, and no dispatch/flow/rule wording is altered.
  - Test: Manual text comparison against `README.md` and `git diff skills/sdd-lite/SKILL.md`.
- **Success — Public docs page (S000-03):**
  - Given the updated `docs/index.html`, when inspected and checked structurally, then a section before `<section id="install">` displays the exact canonical Goal, four Values with targets, and Decision rule using existing inline styles, `<nav>` links resolve to valid section IDs, and `#theme` / `#copy` scripts and existing sections remain intact.
  - Test: Manual text comparison against `README.md`, HTML structure/link check, and `git diff docs/index.html` (browser rendering check if available; record limit if not run).
- **Boundary — Scope and non-modification of contradictions (S000-04):**
  - Given `git status` and `git diff --stat` after Code, when inspected, then only `README.md`, `skills/sdd-lite/SKILL.md`, `docs/index.html`, and `.specs/features/000-goal-and-values/execution.md` are modified; no workflow, command, guideline, or template file is touched; and pre-existing contradictory statements in the three files remain intact.
  - Test: `git diff --stat` and line-level diff inspection.
- **Integration — Contradiction audit in Review (S000-05):**
  - Given `.specs/features/000-goal-and-values/review.md` produced during Review, when inspected, then every contradiction found in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` is listed as a non-blocking open point with file/section reference, contradicted value(s), and target backlog item (`001`–`013`).
  - Test: Review audit check against `sdd-lite-backlog-de-melhorias.md`.

**Applicable gate:** Documentation/guidelines-only gate from `skills/sdd-lite/guidelines/quality.md` and `.specs/implementation.md`: verify exact canonical wording parity across all three files, internal/navigation links, HTML structural validity, scope-only diff (`git diff --stat`), and record checks actually run and any limits (e.g., no automated test runner or CI exists in this repository).

## Decisions and history

- 2026-12-21 — Selected direct inline authoring of one canonical formulation across `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` (single clearly evident solution; no build toolchain, link-only fails self-containment, and in-place contradiction fixes violate out-of-scope rules). Assigned contradiction inventory to `.specs/features/000-goal-and-values/review.md` during Review to preserve stage write boundaries.
