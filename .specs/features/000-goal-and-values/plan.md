# PLAN — Project goal and four values in README, docs page, and skill entry point

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-21 · **Status:** approved

## Delivery strategy

All three Code tasks (`T000-01`, `T000-02`, `T000-03`) consume the canonical English formulation fixed in [spec.md](spec.md) and touch disjoint static files (`README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html`), so they can execute independently in a single wave (`Wave 1`) without mutual dependencies or write-path overlap. Each task adds only the canonical goal, four values with market-relative targets, and decision rule in the specified location while preserving all existing sections, behavior, and pre-existing contradictory statements (`S000-04`).

Requirement `S000-05` (recording existing contradictory statements in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` as non-blocking open points linked to backlog items `001`–`013`) is owned by the Review stage in `.specs/features/000-goal-and-values/review.md` to preserve stage write boundaries and is therefore not assigned to a Code task.

## Tasks

- **T000-01 — Frame README opening with canonical goal, four values, and decision rule.**
  - **Requirements:** `S000-01`, `S000-04`.
  - **Precondition:** `spec.md` is approved; `README.md` currently opens with `# SDD Lite`, a one-line summary, docs link, and `## Install` with no goal/values/decision-rule block.
  - **Scope:** Insert the exact canonical **Goal**, four **Values** with market-relative targets (**Economical**, **Agile**, **Efficient**, **Effective**), and **Decision rule** from `spec.md` immediately after `# SDD Lite` (and before `## Install`) in `README.md`. Keep the existing summary/docs link and all sections from `## Install` onward (including existing contradictory statements) unchanged, and preserve valid GitHub-flavored Markdown and existing heading anchors.
  - **Write paths:** `README.md`.
  - **Acceptance:** given `README.md` opened from the top, when inspected before `## Install`, then the exact canonical Goal, four Values with market-relative targets, and Decision rule appear verbatim, all sections from `## Install` onward remain untouched, and no other file is modified.
  - **TDD/characterization:** Non-behavioral documentation change (no automated test runner in this repository). Pre-change check (expected to fail before edit): searching `README.md` before `## Install` for the canonical Goal, four Values, and Decision rule strings returns no matches. Characterization check to preserve: all existing headings (`## Install` through `## Publishing the docs`), links, and pre-existing statements below `## Install` show zero deletions or modifications in `git diff README.md`.
  - **Gate:** Documentation/guidelines-only gate (`quality.md`, `.specs/implementation.md`): exact wording comparison against `spec.md`'s canonical formulation, Markdown structure and link check, and `git diff --stat` / `git diff README.md` scope check; record checks actually run and the repository limit (no automated test runner or CI).
  - **Dependencies:** none.

- **T000-02 — Frame skill entry point with concise canonical goal, values, and decision rule.**
  - **Requirements:** `S000-02`, `S000-04`.
  - **Precondition:** `spec.md` is approved; `skills/sdd-lite/SKILL.md` currently opens with YAML frontmatter, `# SDD Lite`, `Invocation:`, and `## Dispatch` with no goal/values/decision-rule block.
  - **Scope:** Insert a concise section (e.g., `## Goal and values`, target ≤ 12 lines) immediately after `# SDD Lite` and before `Invocation:` / `## Dispatch` in `skills/sdd-lite/SKILL.md`, framed with a single sentence stating that the agent applies these criteria at every stage, followed by the exact canonical **Goal**, four **Values**, and **Decision rule** from `spec.md`. Preserve YAML frontmatter, `Invocation:`, `## Dispatch`, `## Flows`, `## Shared rules`, and `## Project-specific knowledge` unchanged in behavior and wording, and do not touch any file under `skills/sdd-lite/commands/`, `guidelines/`, `templates/`, or `agents/`.
  - **Write paths:** `skills/sdd-lite/SKILL.md`.
  - **Acceptance:** given `skills/sdd-lite/SKILL.md` loaded at invocation, when inspected, then YAML frontmatter is intact, the added section appears concisely (≤ 12 lines) before `Invocation:` / `## Dispatch` with the stage-criterion framing and exact canonical Goal, four Values, and Decision rule, and all existing sections and wording remain unchanged.
  - **TDD/characterization:** Non-behavioral skill-instruction change (no automated test runner in this repository). Pre-change check (expected to fail before edit): searching `skills/sdd-lite/SKILL.md` for the canonical Goal, four Values, and Decision rule strings returns no matches. Characterization check to preserve: YAML frontmatter keys (`name`, `description`, `license`, `metadata`) and every existing line from `Invocation:` to EOF remain unchanged in `git diff skills/sdd-lite/SKILL.md`, and added lines stay within the ≤ 12-line conciseness target.
  - **Gate:** Documentation/guidelines-only gate (`quality.md`, `.specs/implementation.md`): exact wording comparison against `spec.md`'s canonical formulation, added-line count check (≤ 12 lines), YAML frontmatter and relative-link check, and `git diff --stat` / `git diff skills/sdd-lite/SKILL.md` scope check; record checks actually run and repository limits.
  - **Dependencies:** none.

- **T000-03 — Mirror canonical goal, four values, and decision rule in public docs page.**
  - **Requirements:** `S000-03`, `S000-04`.
  - **Precondition:** `spec.md` is approved; `docs/index.html` is a standalone single-file HTML5 page with `<nav>`, `<header class="hero">`, and `<section id="install">` through `<footer>`, and no goal/values/decision-rule section.
  - **Scope:** Add a dedicated section (e.g., `<section id="values">`) immediately after `<header class="hero">` and before `<section id="install">` in `docs/index.html`, and add a corresponding `<nav>` link before `Install`. Present the exact canonical **Goal**, four **Values** with market-relative targets, and **Decision rule** from `spec.md` using existing inline CSS tokens and components (`.wrap`, `.grid`, `.card`, `.note`) with accessible heading hierarchy (`h1` → `h2` → `h3`) and full light/dark theme compatibility. Keep `<header class="hero">`, `<section id="install">` onward (including existing contradictory statements), inline `#theme` toggle, and `#copy` script unchanged and functional; introduce no external scripts or assets.
  - **Write paths:** `docs/index.html`.
  - **Acceptance:** given `docs/index.html` inspected and checked structurally, when viewed from top to bottom, then `<section id="values">` appears before `<section id="install">` with a matching `<nav>` anchor before `Install`, displays the exact canonical Goal, four Values with targets, and Decision rule using existing inline styles compatible with light/dark themes, and all existing sections and `#theme`/`#copy` scripts remain intact.
  - **TDD/characterization:** Non-behavioral static documentation page change (no automated test runner in this repository). Pre-change check (expected to fail before edit): searching `docs/index.html` for `id="values"` and the canonical Goal, four Values, and Decision rule strings returns no matches. Characterization check to preserve: all existing `<nav>` targets (`#install`, `#flows`, `#commands`, `#rules`, `#artifacts`), existing sections from `#install` through `<footer>`, and `#theme`/`#copy` inline script remain unchanged in `git diff docs/index.html`.
  - **Gate:** Documentation/guidelines-only gate (`quality.md`, `.specs/implementation.md`): exact wording comparison against `spec.md`'s canonical formulation, HTML structural/nesting and anchor-ID check (every `#...` href in `<nav>` resolves to an element `id`), `git diff --stat` / `git diff docs/index.html` scope check, and browser rendering check if available (explicitly record limit if headless/browser verification is not run).
  - **Dependencies:** none.

## Execution waves

- **Wave 1:** `T000-01`, `T000-02`, `T000-03`.

## Risks and final verification

- **Cross-file wording parity (`S000-01`, `S000-02`, `S000-03`):** Because the canonical text is maintained inline in three static files with no build pipeline, Review must verify character-for-character wording parity of the Goal, four Values with targets, and Decision rule across `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html`.
- **Scope boundary and non-modification of contradictions (`S000-04`):** After Code finishes Wave 1, verify via `git status` and `git diff --stat` that only `README.md`, `skills/sdd-lite/SKILL.md`, `docs/index.html`, and `.specs/features/000-goal-and-values/execution.md` changed, that no file under `skills/sdd-lite/commands/`, `guidelines/`, `templates/`, or `agents/` was touched, and that pre-existing contradictory statements in the three edited files remain intact.
- **Contradiction inventory (`S000-05`, Review-owned):** During Review, audit `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` against the canonical goal and four values and record every existing contradictory statement as a non-blocking open point in `.specs/features/000-goal-and-values/review.md`, citing file/section, contradicted value(s) or rule, and the corresponding backlog item (`001`–`013`) in `sdd-lite-backlog-de-melhorias.md`.
- **Environment limit:** This repository has no automated test runner, linter, or CI workflow; visual light/dark theme rendering of `docs/index.html` requires a browser check if available or must be explicitly noted as a verification limit.
