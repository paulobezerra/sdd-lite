# SPEC — Single proportional spec

**ID:** 003-single-proportional-spec · **Status:** approved · **Date:** 2026-12-21

## Problem, baseline, and goal

Every non-bug change in SDLC Lite currently passes through three separate planning stages before implementation (`feature → spec → plan`), producing three documents (`feature.md`, `spec.md`, `plan.md`) and requiring three separate user approvals. In addition, `skills/sdlc-lite/commands/spec.md` and `skills/sdlc-lite/templates/spec.md` generate option cards and a viability matrix by default even for low-risk changes, require empty `None` placeholder sections for readiness tracking, and force every technical verification beyond reading into a full POC requiring upfront user authorization.

**Verified baseline:**
- `skills/sdlc-lite/SKILL.md` dispatches 7 commands (`init`, `feature`, `spec`, `plan`, `bug`, `code`, `review`), declares the `feature → spec → plan → code → review` flow, and maps `feature` to `commands/feature.md` + `guidelines/workflow.md` + `guidelines/branching.md` and `spec` to `commands/spec.md` + `guidelines/workflow.md` + conditional `guidelines/poc.md`.
- `skills/sdlc-lite/commands/feature.md` owns backlog intake, ID/collision resolution, pinpoint-bug redirect, and `feature/NNN-name` branch creation; `skills/sdlc-lite/templates/feature.md` defines `feature.md`.
- `skills/sdlc-lite/commands/spec.md` requires `feature.md` `Status: approved`, presents option cards + viability matrix whenever multiple options exist regardless of risk, enforces readiness via mandatory `Open product questions`, `Credentials, permissions, and access`, and `Proofs of concept` sections, and recognizes only analysis or full POC (`guidelines/poc.md`).
- `skills/sdlc-lite/commands/plan.md`, `commands/code.md`, `commands/review.md`, `guidelines/workflow.md`, `guidelines/branching.md`, `guidelines/poc.md`, `templates/{plan,review,bug,backlog,poc,execution}.md`, `agents/openai.yaml`, `README.md`, and `docs/index.html` all assume `feature.md` and mandatory `plan.md` for non-bug work.
- `skills/sdlc-lite/commands/bug.md` triages against 4 criteria and redirects failed triage to `$sdlc-lite feature`.

**Goal:** Retire the `feature` stage so `spec` becomes the single, risk-proportional entry point for non-bug work (`spec → plan (optional) → code → review`), introduce two-level investigation during `spec` (local quick verification vs. POC), align `bug` triage with the same risk triggers redirecting to `spec`, and update all skill files and public documentation consistently.

## Scope and constraints

- **Included:**
  - Removing the `feature` stage, command (`skills/sdlc-lite/commands/feature.md`), and template (`skills/sdlc-lite/templates/feature.md`), and updating all references across `skills/sdlc-lite/`, `README.md`, and `docs/index.html`.
  - Moving entry-point responsibilities (backlog intake, ID/collision resolution, pinpoint-bug triage redirect, and `feature/NNN-name` branch creation) into `skills/sdlc-lite/commands/spec.md` and updating the static stage-to-files map in `skills/sdlc-lite/SKILL.md` so `spec` loads `guidelines/branching.md`.
  - Replacing `skills/sdlc-lite/templates/spec.md` with the concise, proportional English template (5 fixed sections with `AC-01…`; 6 optional sections omitted when empty) and updating `commands/spec.md` with the `Open items` readiness gate, risk-based trigger for `Alternatives` (option cards + viability matrix), and two-level investigation policy (quick verification vs. POC).
  - Aligning `skills/sdlc-lite/guidelines/poc.md` and `skills/sdlc-lite/templates/poc.md` so POCs also cover spec-viability or external/credential/cost doubts (not only multi-option comparisons) and integrate with `Open items` and `Impacts and verifications`.
  - Making `plan` optional (multi-task with dependencies or execution waves) and updating `commands/plan.md`, `commands/code.md`, `commands/review.md`, `guidelines/workflow.md`, `guidelines/branching.md`, and `templates/{plan,review,backlog,execution}.md` so simple changes reach `code` directly from an approved `spec.md` with inline `Tasks`.
  - Aligning `skills/sdlc-lite/commands/bug.md` triage with the 5 risk criteria and redirecting failed triage to `$sdlc-lite spec`.
  - Updating `skills/sdlc-lite/agents/openai.yaml`, `README.md`, and `docs/index.html`.
  - Documented walkthrough validation of all acceptance scenarios plus link, grep, and diff audits.
- **Out of scope:**
  - Changing approval/lifecycle states, commit-bound approval, or `blocked`/`cancelled` states (deferred to backlog item `004`).
  - Removing mandatory subagents or task reviews in `code` (deferred to `005`).
  - Changing `review` output schema (deferred to `006`).
  - Adding CLI tooling or a generated index (deferred to `007`).
  - Editing historical artifacts under `.sdlc/specs/001-*`, `.sdlc/specs/002-*`, or `.sdlc/specs/003-single-proportional-spec/feature.md`.
- **Constraints:**
  - Markdown skill files, YAML adapter, README, and standalone single-file `docs/index.html`; no application runtime, package manifest, or automated test suite (`.sdlc/project-context.md`).
  - Multi-agent premise: all workflow rules must work through repository files alone, without scripts, hooks, or agent-specific enforcement (`skills/sdlc-lite/guidelines/workflow.md`).
  - Fixed static stage-to-files map in `SKILL.md` with single source of truth per rule (established in `002-stage-scoped-rules`).
  - Templates are distributed in English and rendered in each consuming project's configured artifact language.
  - Project-agnostic skill: no repository-specific rules in `skills/sdlc-lite/`.

## Decision brief — complete before asking the user to choose

**Verified baseline:**
- Observed in `skills/sdlc-lite/SKILL.md`, `commands/*.md`, `guidelines/*.md`, `templates/*.md`, `agents/openai.yaml`, `README.md`, and `docs/index.html`: all 7 commands are wired statically through `SKILL.md`; `feature.md` and `plan.md` are mandatory upstream inputs for `spec`/`code`/`review`; `spec.md` always includes fixed readiness headings and defaults to option cards/matrix; `guidelines/poc.md` assumes a POC only compares options already in a Spec decision brief; `commands/bug.md` redirects failed triage to `$sdlc-lite feature`.

**Feature decision drivers:**
- **Hard constraints (from [feature.md](feature.md) and `.sdlc/implementation.md`):**
  - Retire `feature` completely as a command, stage, and artifact; leave no stale references in `skills/sdlc-lite/`, `README.md`, or `docs/index.html`.
  - Primary flow becomes `spec → plan (optional) → code → review`; bug flow remains `bug → code → review`; task branches keep the `feature/NNN-name` prefix.
  - Exact `spec.md` structure: 5 fixed sections (`Origin`, `Need`, `Scope`, `Acceptance criteria` with `AC-01…`, `Impacts and verifications`) and 6 optional sections omitted when empty (`Technical decision`, `Alternatives`, `Tasks`, `Dependencies`, `Rollback`, `Open items`).
  - Readiness gate: `Open items` holds open questions, undefined credentials/permissions, and in-progress/undecided POCs, and blocks approval while present; defined credentials live in `Dependencies`; quick-verification one-liners and resolved POC links live in `Impacts and verifications`.
  - Risk-proportional `Alternatives` (option cards + viability matrix) only on user request or at least one of the 5 risk triggers (external library swap, data schema change, public contract change, security, irreversible operation); same 5 triggers redirect `bug` triage to `spec`.
  - Optional `plan` only for multiple tasks with dependencies or execution waves; otherwise tasks live in `spec.md`'s `Tasks` section and `code`/`review` consume them with a single approval on `spec.md`, while preserving task structure (`TNNN-XX`, criteria, write paths, acceptance, test, gate) required by `code` before item `005`.
  - Two-level investigation in `spec`: local quick verification (temp folder, no external access, no credentials, no cost, no project changes, no approval needed, 1-line record in `Impacts and verifications`) vs. POC (external access/credentials/cost or viability-determining, `Open items` while active, explicit authorization, `guidelines/poc.md` read only at POC level, "when in doubt, POC").
  - Preserve static stage-to-files map (`SKILL.md`), file-only multi-agent premise, and out-of-scope boundaries (`004` states, `005` code subagents/task review, `006` review schema, `007` CLI).

**Recommendation:** Only one viable technical solution satisfies all verified constraints and explicit preferences in `feature.md`: direct in-place consolidation of the skill's static stage files, templates, guidelines, adapter, and docs into the single proportional Spec workflow, deleting `commands/feature.md` and `templates/feature.md`.

Relevant alternatives fail hard constraints:
- **Keeping `commands/feature.md` as a deprecation shim or alias to `spec`:** fails the hard constraint to remove `feature` as a command, stage, and artifact with no stale references across `skills/sdlc-lite/`, `README.md`, and `docs/index.html`, and adds unnecessary maintenance/token overhead (**Economical**).
- **Splitting `spec` into two templates (`spec-lite.md` and `spec-full.md`) or two commands:** violates the explicit requirement for a single proportional `spec.md` template whose optional sections appear only when populated, and reintroduces size-based branching instead of risk-based proportionality.
- **Using unstructured bullet tasks in `spec.md`'s `Tasks` section (omitting write paths, test, or gate):** fails `commands/code.md` (which requires declared write paths for `git status` isolation, worker scope, local task commits, and task review, and requires tests/gates for verification) and violates the **Effective** parity constraint prior to item `005`.
- **Deferring `guidelines/poc.md` alignment:** leaves contradictory rules in the skill (`guidelines/poc.md` currently restricts POCs to comparing options already in a decision brief and references a removed `Proofs of concept` section), breaking internal consistency (**Effective**).

**Decision requested:** None — proceed with the only viable solution.

## Technical solution

**Technical decision:** 2026-12-21 — Direct in-place consolidation to the single proportional Spec flow (only viable solution meeting all hard constraints and explicit preferences in `feature.md`).

- **Estimated code impact:** moderate (2 deleted files, ~18 edited Markdown/YAML/HTML files across `skills/sdlc-lite/`, `README.md`, and `docs/index.html`; no application runtime or schema changes).
- **Affected components:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/agents/openai.yaml`, `skills/sdlc-lite/commands/{feature,spec,plan,bug,code,review,init}.md`, `skills/sdlc-lite/guidelines/{workflow,branching,poc,quality}.md`, `skills/sdlc-lite/templates/{feature,spec,plan,bug,review,backlog,poc,execution,project-context,implementation}.md`, `README.md`, `docs/index.html`.
- **Non-applicable criteria:** runtime performance, database migrations, authentication/CSRF, deployment infrastructure (this repository contains only agent skill Markdown instructions, YAML metadata, and a static HTML documentation page).

**Reason for the decision:** All product and structural choices (retired `feature` stage, exact fixed/optional `spec.md` sections, `Open items` readiness gate, 5 risk triggers, optional `plan`, two-level investigation, and static stage-to-files map) are fixed by `feature.md` and `.sdlc/implementation.md`. Every alternative violates at least one hard constraint.

## Open product questions

None

## Credentials, permissions, and access

None

## Proofs of concept

None

## Requirements

- **S003-01 — Retire `feature` stage, command, and template:** Delete `skills/sdlc-lite/commands/feature.md` and `skills/sdlc-lite/templates/feature.md`. Remove `feature` from `skills/sdlc-lite/SKILL.md` (frontmatter description, Dispatch table, Flows, and Stage-to-files map) and `skills/sdlc-lite/agents/openai.yaml`. Ensure no stale references to a `feature` stage, command, or `feature.md` artifact remain in `skills/sdlc-lite/`, `README.md`, or `docs/index.html` (while preserving `feature/NNN-name` as the task branch prefix and "feature" where it refers to a product capability or PR draft). Affected consumers: skill router, agent adapter, all commands, guidelines, templates, README, docs page.
- **S003-02 — Update static stage-to-files map and shared workflow/branching rules:** In `skills/sdlc-lite/SKILL.md`, add `guidelines/branching.md` to `spec`'s always-read shared guidelines, keep `guidelines/poc.md` as `spec`'s sole conditional guideline ("only at POC level, never during routine specs or quick verifications"), and describe the flow as `spec → plan (optional) → code → review` and `bug → code → review`. Update `skills/sdlc-lite/guidelines/workflow.md` (flows, immutable inputs, approval contract allowing `spec → code` directly when no `plan.md` exists, and stage write boundaries) and `skills/sdlc-lite/guidelines/branching.md` (shared by `spec` and `bug`; `feature/NNN-name` recorded in `spec.md`, `fix/NNN-name` in `bug.md`). Dependency: S003-01. Affected consumers: all stages.
- **S003-03 — Single proportional `spec.md` template:** Replace `skills/sdlc-lite/templates/spec.md` with the concise English template (rendered in each project's configured artifact language) containing:
  - Header: `# SPEC — <short title>`, `**ID:** NNN-name · **Status:** proposed | decision pending · **Date:** YYYY-MM-DD`, `**Branch:** \`feature/NNN-name\``.
  - 5 fixed sections (always present): `Origin`, `Need`, `Scope`, `Acceptance criteria` (`AC-01…` in English, rendered in artifact language e.g. `CA-01…`), and `Impacts and verifications` (including a mandatory `Risk triggers: none | <which of the 5 apply>` line so the decision to include or omit `Alternatives` is explicitly recorded and auditable).
  - 6 optional sections (included only when populated, never as empty headings or `None` placeholders): `Technical decision`, `Alternatives` (option cards + viability matrix with `✓`/`✗`/`⚠` legend, no scores/totals), `Tasks` (inline `TNNN-XX` tasks with Criteria, Write paths, Acceptance, Test, Gate), `Dependencies` (including defined credentials/permissions ready for `code`, without secret values), `Rollback`, and `Open items` (open questions, undefined credentials/permissions, in-progress/undecided POCs).
  Affected consumers: `spec`, `plan`, `code`, `review`.
- **S003-04 — Entry-point intake, branching, and risk-proportional alternatives in `commands/spec.md`:** Rewrite `skills/sdlc-lite/commands/spec.md` to:
  1. Absorb backlog intake, ID/collision resolution, free-number reservation skipping backlog IDs, pinpoint-bug triage redirect (`$sdlc-lite bug`), and `feature/NNN-name` branch creation (via `guidelines/branching.md`) from the retired `feature` command.
  2. Trigger the `Alternatives` section (option cards + viability matrix + `Status: decision pending` + user-facing delivery of full cards/matrix with nonbinding recommendation) **only** when explicitly requested by the user OR when the change involves at least one of the 5 risk triggers: **external library swap, data schema change, public contract change, security, or an irreversible operation** (criterion is risk, not size). Always record a mandatory `Risk triggers: none | <which of the 5 apply>` line under `Impacts and verifications` so the inclusion or omission of `Alternatives` is explicit and verifiable by Review. For low-risk changes without a user request, record `Risk triggers: none`, omit `Alternatives`, and do not generate option cards or a viability matrix.
  3. Enforce the `Open items` readiness gate: `spec.md` cannot become `approved` while an `Open items` section exists (covering open questions, undefined credentials/permissions, or in-progress/undecided POCs). Once each item is resolved, move it to its final section (defined credentials/permissions to `Dependencies` with what, purpose, scope/level, provider, how `code` receives it, and verified status — never secret values; resolved POC links/outcomes to `Impacts and verifications`; product/technical decisions to `Scope`/`Acceptance criteria`/`Technical decision`) and remove the `Open items` section.
  4. When no `plan.md` is needed (single task or tasks without dependencies/waves), populate the `Tasks` section directly in `spec.md` with structured `TNNN-XX` tasks; when multiple tasks have dependencies or execution waves, omit `Tasks` and direct the user to `$sdlc-lite plan` after Spec approval.
  Dependency: S003-02, S003-03. Affected consumers: `spec`, `plan`, `code`, `review`.
- **S003-05 — Two-level investigation policy in `commands/spec.md` and aligned `guidelines/poc.md` + `templates/poc.md`:**
  - Define two investigation levels in `commands/spec.md`:
    - **Quick verification:** local test in a temporary folder, with no external access, no credentials, no cost, and no changes to the project repository. The agent runs it during analysis without asking for user approval and records what was tested and the result in a single line under `Impacts and verifications` in `spec.md`. Does **not** read `guidelines/poc.md`.
    - **POC:** required when verification needs external access, credentials, or cost, or when the result determines whether the spec is viable. While proposed, authorized, or undecided, it lives in `Open items` (blocking approval), requires explicit user authorization, and follows `guidelines/poc.md` (read only at POC level). Once resolved (concluded or declined with user decision), its link and outcome move to `Impacts and verifications` and the `Open items` entry is removed.
    - **Tie-breaker:** when in doubt between quick verification and POC, treat it as a POC.
  - Update `skills/sdlc-lite/guidelines/poc.md` and `skills/sdlc-lite/templates/poc.md` to support both multi-option comparison and spec-viability/external/credential/cost doubts, reference `Open items` and `Impacts and verifications` instead of the retired `Proofs of concept` / mandatory `decision brief` sections, and preserve all existing POC safety rules (isolated local `poc/NNN-POC-NN-slug` branch, never pushed/merged, never reused in Plan or Code, no secrets/user data, cost-benefit and user go/no-go).
  Dependency: S003-03, S003-04. Affected consumers: `spec`, `plan`, `code`, `review`.
- **S003-06 — Optional `plan` and updated `plan.md` contract:** Update `skills/sdlc-lite/commands/plan.md` and `skills/sdlc-lite/templates/plan.md` to:
  - State that `plan` is optional and used only when a spec has multiple tasks with dependencies or execution waves.
  - Remove `feature.md` as an input and template header link (`**Spec:** [spec.md](spec.md)` only).
  - Check the updated Spec readiness gate: `spec.md` must have `Status: approved` and **no `Open items` section**; if `Open items` exists, stop, list blockers, and send the user back to `spec`.
  - Reference `AC-XX` acceptance criteria IDs from `spec.md` (instead of `SNNN-XX`) and keep `Write paths`, `Execution waves`, and no-POC-reuse rules intact.
  Dependency: S003-03, S003-04. Affected consumers: `plan`, `code`, `review`.
- **S003-07 — `code` and `review` support for direct `spec.md` tasks (without `plan.md`):**
  - Update `skills/sdlc-lite/commands/code.md` so feature tasks (`TNNN-XX`) are resolved from `plan.md` when present, or directly from `spec.md`'s `Tasks` section when `plan.md` does not exist.
  - Approval gate in `code.md`: require `plan.md` `Status: approved` when `plan.md` exists; when `plan.md` does not exist, require `spec.md` `Status: approved` and verify `spec.md` has no `Open items` section.
  - Execution order in `code.md`: when `plan.md` exists, `all` follows `Execution waves` as today; when tasks live in `spec.md` (no `plan.md`), `all` runs them sequentially in listed order under sections 2–6 (preserving `agent=<name>`, slots, write paths, local commits, and task review — unchanged until item `005`).
  - Update `skills/sdlc-lite/commands/review.md` and `skills/sdlc-lite/templates/review.md` to remove `feature.md` from source artifacts, make `plan.md` optional in the `Source:` header (`[spec.md](spec.md)` or `[spec.md](spec.md) · [plan.md](plan.md)`), audit against `spec.md` (and `plan.md` when present) and `AC-XX` criteria, check `spec.md`'s `Risk triggers` line against the actual diff/scope to verify that `Alternatives` was not improperly omitted, and keep the decision audit (`P-NN`), POC-reuse check, and optional `pr.md` generation intact.
  - Update `skills/sdlc-lite/templates/execution.md` and `skills/sdlc-lite/guidelines/quality.md` to remove stale references to mandatory `Plan` or `Feature` where `spec.md` may hold the tasks directly.
  Dependency: S003-03, S003-06. Affected consumers: `code`, `review`.
- **S003-08 — Risk-aligned `bug` triage redirecting to `spec`:** Update `skills/sdlc-lite/commands/bug.md` so triage explicitly redirects to `$sdlc-lite spec` (replacing `$sdlc-lite feature`) any defect that involves a product decision, non-local/cross-cutting cause, POC need, **or any of the 5 risk criteria**: external library swap, data schema change, public contract change (API, schema, events, CLI), security, or an irreversible operation. Preserve the existing bug flow (`bug → code → review`), `fix/NNN-name` branch, and `bug.md` readiness gate. Dependency: S003-01, S003-04. Affected consumers: `bug`.
- **S003-09 — Update remaining templates and `init` wording:** Update `skills/sdlc-lite/templates/backlog.md` (invoke `$sdlc-lite spec <ID>`, approval belongs to `spec.md`, statuses `pending → spec created → delivered`), `skills/sdlc-lite/commands/init.md`, `skills/sdlc-lite/templates/project-context.md`, and `skills/sdlc-lite/templates/implementation.md` so no references to the retired `feature` stage/command/artifact remain while keeping backlog and PR draft preferences intact. Dependency: S003-01. Affected consumers: `init`, backlog users.
- **S003-10 — Align public documentation (`README.md` and `docs/index.html`):** Update `README.md` and `docs/index.html` to reflect the 6 commands (`init`, `spec`, `plan`, `bug`, `code`, `review`), the `spec → plan (optional) → code → review` flow, the proportional `spec.md` structure (fixed/optional sections, `Open items` readiness gate, risk-triggered `Alternatives`), two-level investigation (quick verification vs. POC), backlog intake via `$sdlc-lite spec <ID>`, and risk-aligned `bug` triage redirecting to `spec`. Preserve the `Goal`, `Values`, and `Decision rule` verbatim from item `000` and the existing single-file HTML/CSS/JS structure of `docs/index.html`. Dependency: S003-01 through S003-09. Affected consumers: external users and docs site.
- **S003-11 — Scenario walkthroughs and consistency audit:** Verify all three acceptance scenarios from `feature.md` (small test feature without `Alternatives` or `plan.md`; public contract change triggering `Alternatives` with option cards and viability matrix; locally resolvable technical doubt closed via quick verification without approval or reading `guidelines/poc.md`) plus bug triage redirect and `Open items` readiness blocking, and verify zero stale `feature`-stage references or broken relative links across `skills/sdlc-lite/`, `README.md`, and `docs/index.html`. Dependency: S003-01 through S003-10. Affected consumers: release quality.

## Contracts, data, and security

### Static stage-to-files map (`skills/sdlc-lite/SKILL.md`)

| Stage | Command file | Shared guidelines (always read) | Conditional guideline | Project knowledge |
|---|---|---|---|---|
| `init` | `commands/init.md` | `guidelines/workflow.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` (if present) |
| `spec` | `commands/spec.md` | `guidelines/workflow.md`, `guidelines/branching.md` | `guidelines/poc.md` (only at POC level, never during routine specs or quick verifications) | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `plan` | `commands/plan.md` | `guidelines/workflow.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `bug` | `commands/bug.md` | `guidelines/workflow.md`, `guidelines/branching.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `code` | `commands/code.md` | `guidelines/workflow.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `review` | `commands/review.md` | `guidelines/workflow.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |

### Proportional `spec.md` template contract (`skills/sdlc-lite/templates/spec.md`)

- **Header:** `ID: NNN-name`, `Status: proposed | decision pending` (becomes `approved` only on explicit user approval with no `Open items` section), `Date: YYYY-MM-DD`, `Branch: feature/NNN-name`.
- **Fixed sections (5 — always included):**
  1. `## Origin` — backlog item link + ID, or short statement of intent.
  2. `## Need` — who is affected, current verified problem, and desired outcome.
  3. `## Scope` — included, out of scope, and relevant constraints/baseline.
  4. `## Acceptance criteria` — observable, testable criteria with stable IDs (`AC-01…` in English; rendered in project's artifact language, e.g. `CA-01…` in Portuguese), covering success, relevant failures, and preserved behavior.
  5. `## Impacts and verifications` — mandatory `**Risk triggers:** none | <which of the 5 apply>` line (recording whether any of external library swap, data schema change, public contract change, security, or irreversible operation apply, so `Alternatives` inclusion/omission is auditable by Review), affected files/consumers/contracts, applicable verification gate, quick-verification one-liners (what was tested + result), and resolved POC links/outcomes when applicable.
- **Optional sections (6 — included ONLY when populated; never render an empty heading or `None` placeholder):**
  1. `## Technical decision` — chosen approach, rationale, accepted tradeoffs, and date (included when a notable technical choice was made or chosen from `Alternatives`).
  2. `## Alternatives` — included **only** on user request or when a risk trigger applies (external library swap, data schema change, public contract change, security, irreversible operation). Contains complete option cards (approach, affected components, estimated code impact `low | moderate | high`, fit to criteria, benefits, costs/risks, constraints/conditions, evidence) + viability matrix (`✓` meets, `✗` does not meet, `⚠` partial/conditional fit; no prose/scores/totals in cells) + nonbinding recommendation + decision requested.
  3. `## Tasks` — included when `plan.md` is not needed (no inter-task dependencies or execution waves). Each task uses a compact structured item compatible with `commands/code.md`:
     - `- **TNNN-01 — <delivered outcome>.**`
       - `**Criteria:** <AC-XX covered>`
       - `**Write paths:** <files or directories this task may change, tests included>`
       - `**Acceptance:** given <state>, when <action>, then <observable result and relevant failures>`
       - `**Test:** <test expected to fail before the change, or real check for non-behavioral work>`
       - `**Gate:** <focused checks from project-context>`
  4. `## Dependencies` — external/internal prerequisites and defined credentials, permissions, or access ready for `code` (each naming what it is, purpose, scope/level, provider, how `code` receives it via env var or secret store, and whether verified — never secret values).
  5. `## Rollback` — rollback/recovery procedure when the change is not trivially reversible by git revert (e.g., migrations, config/flag switches, external state).
  6. `## Open items` — open product/technical questions, still-undefined credentials/permissions, and in-progress/undecided POCs. **Readiness gate invariant:** `spec.md` cannot be approved while `## Open items` exists. As each item is resolved, it moves to its final section and `## Open items` is deleted once empty.

### Security and safety boundaries

- **Quick verification safety:** must run exclusively in a temporary directory outside the repository working tree, with zero external network/service access, zero credentials, zero financial cost, and zero edits to project files. When in doubt, escalate to POC.
- **POC safety:** unchanged from `guidelines/poc.md` — explicit user authorization before running, isolated local `poc/NNN-POC-NN-slug` branch (never pushed/merged, never reused by Plan or Code), credentials by reference only, no real user data or secret values.
- **Secrets:** never store secret values in `spec.md`, `Dependencies`, `Open items`, `pocs/`, or any other artifact.

### Compatibility and invariants

- Existing lifecycle status values (`proposed`, `decision pending`, `open`, `approved`) remain unchanged; state-machine changes are deferred to `004`.
- `code` subagent orchestration, `agent=<name>`, task review, and local task commits remain unchanged; simplifications are deferred to `005`.
- Existing `.sdlc/specs/001-*`, `.sdlc/specs/002-*`, and `.sdlc/specs/003-single-proportional-spec/feature.md` remain untouched historical records.

## Acceptance and verification criteria

- **Success — Small low-risk feature walkthrough (S003-03, S003-04, S003-07):** given the updated skill files and a small low-risk feature request (no risk triggers, single task, no dependencies/waves), when tracing `$sdlc-lite spec` through approval and `$sdlc-lite code`, then `spec.md` contains the 5 fixed sections + `Tasks`, records `Risk triggers: none` under `Impacts and verifications`, has no `Alternatives` section, no viability matrix, no empty optional headings, and no `feature.md` or `plan.md`, and `code` accepts `spec.md` `Status: approved` directly. Test: documented dry-run walkthrough against `commands/spec.md`, `templates/spec.md`, and `commands/code.md`.
- **Success — Public contract change walkthrough (S003-03, S003-04):** given a change that modifies a public contract (one of the 5 risk triggers), when tracing `$sdlc-lite spec`, then `spec.md` records `Risk triggers: public contract change` under `Impacts and verifications`, includes the `Alternatives` section with complete option cards and a viability matrix (`✓`/`✗`/`⚠`), sets `Status: decision pending`, and requires a choice before finalizing `Technical decision`. Test: documented dry-run walkthrough against `commands/spec.md` and `templates/spec.md`.
- **Success — Locally resolvable technical doubt walkthrough (S003-05):** given a technical doubt testable locally in a temp folder with no external access, no credentials, no cost, and no project changes, when tracing `$sdlc-lite spec`, then the agent executes quick verification without asking for approval, does not load `guidelines/poc.md`, and records what was tested and the result in one line under `Impacts and verifications`. Test: documented dry-run walkthrough against `SKILL.md` and `commands/spec.md`.
- **Failure/boundary — Readiness gate with `Open items` (S003-04, S003-06, S003-07):** given a `spec.md` that contains an `Open items` section (e.g., an open question, undefined credential, or undecided POC), when the user asks to approve the spec or invoke `plan`/`code`, then approval and downstream execution are blocked with blockers listed; once resolved and moved to `Dependencies`/`Impacts and verifications` and `Open items` is removed, approval succeeds with zero empty headings. Test: rule verification across `commands/spec.md`, `commands/plan.md`, and `commands/code.md`.
- **Failure/boundary — Risk-triggered `bug` triage redirect (S003-08):** given a bug report involving any of the 5 risk triggers (external library swap, data schema change, public contract change, security, irreversible operation) or a POC/product decision, when tracing `$sdlc-lite bug`, then triage refuses to continue in the bug flow and redirects to `$sdlc-lite spec`. Test: rule verification against `commands/bug.md`.
- **Failure/boundary — Investigation tie-breaker (S003-05):** given a technical doubt where it is unclear whether quick verification suffices (e.g., needs external access, credentials, cost, or determines spec viability), when tracing `$sdlc-lite spec`, then it is treated as a POC, placed in `Open items`, requires explicit user authorization, and loads `guidelines/poc.md`. Test: rule verification against `commands/spec.md` and `guidelines/poc.md`.
- **Integration/compatibility — Stale reference, link, and docs alignment audit (S003-01, S003-02, S003-09, S003-10, S003-11):** given the completed diff across `skills/sdlc-lite/`, `README.md`, and `docs/index.html`, when running `grep` for stale `feature` stage/command/`feature.md` references and checking all relative Markdown links and `SKILL.md` ↔ `README.md` ↔ `docs/index.html` ↔ `agents/openai.yaml` alignment, then zero stale stage/command references and zero broken links remain, and `Goal`/`Values`/`Decision rule` remain intact. Test: shell `grep`/link check and manual diff review.

**Applicable gate:** Documentation/guidelines gate per `skills/sdlc-lite/guidelines/quality.md` and `.sdlc/implementation.md`: verify all relative links, `grep` for stale `feature` stage/command/`feature.md` references, verify cross-file consistency (`SKILL.md`, `commands/*`, `guidelines/*`, `templates/*`, `agents/openai.yaml`, `README.md`, `docs/index.html`), execute documented walkthroughs for all acceptance scenarios, and review full `git diff`. No automated test runner or CI exists in this repository (record as a limit).

## Decisions and history

- 2026-12-21 — Completed Spec for `003-single-proportional-spec` as a single viable solution (no option cards or viability matrix needed because `feature.md` and `.sdlc/implementation.md` fix all architectural boundaries and every alternative violates a hard constraint). Supersedes the multi-stage `feature → spec → plan` contract upon Spec approval and delivery.
