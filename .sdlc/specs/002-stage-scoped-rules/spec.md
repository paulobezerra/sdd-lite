# SPEC — Stage-scoped workflow rules

**ID:** 002-stage-scoped-rules · **Status:** approved · **Date:** 2026-12-21

## Problem, baseline, and goal

Every SDLC Lite command currently loads `skills/sdlc-lite/guidelines/workflow.md`, which combines all-stage core rules with rules exclusive to individual stages (Init optional preferences, Feature/Bug branch creation, Spec and Bug readiness gates, Code subagent orchestration and `execution.md` slot lifecycle, and Review PR draft and publication checks). Similarly, `skills/sdlc-lite/guidelines/quality.md` is read by `plan`, `bug`, `code`, and `review` (and referenced by `templates/spec.md` and `templates/plan.md`), yet mixes Code-only rules (red/green tests, implementation loop, task review, `execution.md` slot states) with Review-only rules (first-audit vs. re-audit gates) alongside the shared verification evidence table.

The goal is to restructure the skill's guidelines so every stage (`init`, `feature`, `spec`, `plan`, `bug`, `code`, `review`) reads only its own command file (which holds that stage's exclusive rules and procedure) plus the shared guideline file(s) that apply to it — driven by a fixed, static stage → files map in `skills/sdlc-lite/SKILL.md` (with `guidelines/poc.md` as `spec`'s sole conditional read), with zero cross-stage rule leakage, single source of truth for every rule, no regression in workflow behavior, and updated public documentation (`README.md` and `docs/index.html`).

## Scope and constraints

- **Included:**
  - Restructuring `skills/sdlc-lite/guidelines/workflow.md` into a compact all-stage core.
  - Slimming `skills/sdlc-lite/guidelines/quality.md` to the shared verification baseline (`plan`, `bug`, `code`, `review`) and extracting task branch creation into `skills/sdlc-lite/guidelines/branching.md` (`feature`, `bug`).
  - Moving all stage-exclusive rules from `workflow.md` and `quality.md` into their respective `skills/sdlc-lite/commands/<stage>.md` files, and absorbing `skills/sdlc-lite/guidelines/specification.md` into `commands/spec.md` and `skills/sdlc-lite/guidelines/review.md` into `commands/review.md` (removing those two legacy guideline files).
  - Keeping `skills/sdlc-lite/guidelines/poc.md` as `spec`'s sole conditional read, with its explicit trigger.
  - Defining the fixed, static stage → files map in `skills/sdlc-lite/SKILL.md` and aligning every `commands/<stage>.md` read list and affected templates with it.
  - Updating `README.md` and `docs/index.html` to reflect the updated guideline organization.
  - Validating end-to-end walkthroughs for a test feature and a test bug with no regression.
- **Out of scope:**
  - Changing workflow stages, flows, artifact formats, or lifecycle states.
  - Merging `feature` and `spec` (`003`), changing approval/state semantics (`004`), removing mandatory subagents in `code` (`005`), changing `review` output (`006`), or adding scripts/CLI tooling (`007`).
- **Constraints:**
  - Plain Markdown skill files usable by any agent without hooks, scripts, or dynamic rule-selection logic (`.sdlc/implementation.md`, `skills/sdlc-lite/guidelines/workflow.md`).
  - No automated test runner or CI exists in this repository (`.sdlc/project-context.md`); verification relies on link/consistency audits, diff review, and documented end-to-end walkthroughs.
  - Artifact language: English (`.sdlc/project-context.md`).

## Decision brief — complete before asking the user to choose

**Verified baseline:**
- `skills/sdlc-lite/SKILL.md` (61 lines) lists 5 guideline files under `## Shared rules`: `workflow.md` ("Every command applies it"), `specification.md` (`spec`), `poc.md` (`spec`, conditional), `quality.md` (listed as `code`, `bug`, `review`, though `commands/plan.md` also reads it), and `review.md` (`review`).
- `skills/sdlc-lite/guidelines/workflow.md` (67 lines) mixes all-stage rules with stage-only sections: `## Optional project preferences` (`init`, lines 14–18), `### Code execution records` (`code`, lines 34–36), `**Code and subagents:**` (`code`, line 41), `Spec readiness` / `Bug readiness` (`spec`/`bug`, line 49), Code task dependency/resumption rules (`code`, line 51), task branch creation (`feature`/`bug`, line 55 — also duplicated verbatim in `commands/feature.md` line 23 and `commands/bug.md` line 27), Review publication check (`review`, line 57), and Code local commit rules (`code`, line 61).
- `skills/sdlc-lite/guidelines/quality.md` (31 lines) mixes Code-only rules (red/green and characterization tests, `## During implementation`, `Code:` stage gate and task review, `execution.md` `PENDING`/`SUCCESS` slot lifecycle), Review-only rules (`First Review:` and `Later Reviews:` gates), and shared verification baseline rules (evidence-over-claims, no artificial exclusions, and the 5-row `Change | Additional expected evidence` table used by `plan`, `bug`, `code`, and `review`).
- `skills/sdlc-lite/guidelines/specification.md` (24 lines), `skills/sdlc-lite/guidelines/poc.md` (66 lines), and `skills/sdlc-lite/guidelines/review.md` (31 lines) are already single-stage files.
- `skills/sdlc-lite/templates/spec.md` (line 91) and `skills/sdlc-lite/templates/plan.md` (line 18) reference `quality.md`; `README.md` (line 92) enumerates the 5 current guideline filenames; `docs/index.html` (line 118) describes per-command loading.

**Feature decision drivers:**
- **Hard constraints (from `feature.md`):**
  1. **Zero cross-stage rule leakage:** Every stage receives only the small all-stage core plus rules applicable to that stage — never rules exclusive to another stage (applies across all guideline files, including `quality.md`).
  2. **All-stage core + per-stage rules:** `workflow.md` becomes a compact all-stage core, complemented by one stage-specific rules file per stage (`init`, `feature`, `spec`, `plan`, `bug`, `code`, `review`). *(Divergence recorded below in Technical solution.)*
  3. **Single source of truth & producing-stage ownership:** No stage-specific rule is duplicated; rules produced by one stage and referenced by another live with the producing stage, with an explicit pointer from the consuming stage.
  4. **Pointer isolation:** Cross-stage pointers must not pull the producing stage's unrelated rules into the consuming stage's default read set.
  5. **Fixed static map in `SKILL.md`:** Explicit stage → files map with no scripts and no dynamic agent selection; `guidelines/poc.md` is the sole conditional entry (`spec` only, when analysis cannot settle a doubt).
  6. **No workflow regression:** Identical flows, artifacts, templates, and lifecycle states.
- **Priorities / values:** **Economical** (minimize unnecessary token spend per invocation) and **Effective** (eliminate cross-stage rule ambiguity) while keeping **Agile** and **Efficient** at parity.
- **Key architectural question:** Two rule clusters are genuinely shared by a *subset* of stages on routine runs — (a) the verification evidence table & check discipline (`plan`, `bug`, `code`, `review`) and (b) task branch creation from `origin/<branch>` (`feature`, `bug`). How should the guideline directory and shared-subset files be structured to satisfy both zero leakage and single source of truth?

### Option cards

#### Option A — Flat `guidelines/` with slim `quality.md` and section pointer for branch setup

- **Approach:** Keep a flat `skills/sdlc-lite/guidelines/` directory containing `workflow.md` (compact all-stage core), `quality.md` (slimmed strictly to the shared verification baseline: evidence table, evidence-over-claims, no artificial exclusions — read by `plan`, `bug`, `code`, `review`), 7 per-stage files (`init.md`, `feature.md`, `spec.md` replacing `specification.md`, `plan.md`, `bug.md`, `code.md`, `review.md`), and conditional `poc.md`. Move Code-only and Review-only rules out of `workflow.md` and `quality.md` into `code.md` and `review.md`. Consolidate branch creation into `feature.md` and have `bug.md` point to `feature.md#branch-setup` (not in `bug`'s default read set).
- **Affected components:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/guidelines/*`, `skills/sdlc-lite/commands/*.md`, `skills/sdlc-lite/templates/{spec,plan}.md`, `README.md`, `docs/index.html`.
- **Estimated code impact:** moderate
- **Fit to Feature:** Meets the static map, compact `workflow.md`, 7 per-stage files, and slim `quality.md` requirements. **Partial fit (`⚠`) on zero cross-stage leakage and pointer isolation for `bug`:** because `bug` creates a `fix/NNN-name` branch on every run, pointing from `bug.md` to `feature.md#branch-setup` forces an agent executing `bug` either to open `feature.md` (pulling Feature's backlog-intake rules into `bug`'s context) or to skip the full branch-creation rules if it only reads its static map.
- **Benefits:** Flat directory with 10 files total; preserves existing `guidelines/quality.md` and `guidelines/review.md` paths (fewer changed relative links in templates and commands); minimal structural change.
- **Costs and risks:** Leaves an unresolved tension for `bug` branch creation (either cross-stage leakage into `feature.md` on every `bug` run, or incomplete branch rules if the pointer is not followed). Mixing all-stage, subset-shared, and single-stage files in one flat folder makes ownership less obvious at a glance.
- **Constraints or conditions:** Requires discipline in `bug` runs not to load unrelated sections of `feature.md` when following the branch-setup pointer.
- **Evidence:** `skills/sdlc-lite/commands/feature.md:23` and `skills/sdlc-lite/commands/bug.md:27` currently duplicate the exact branch-setup procedure from `skills/sdlc-lite/guidelines/workflow.md:55`; `skills/sdlc-lite/templates/spec.md:91` and `skills/sdlc-lite/templates/plan.md:18` already link to `quality.md`.

#### Option B — Structured `guidelines/` with `stages/` subfolder and narrow subset-shared modules (`quality.md`, `branching.md`)

- **Approach:** Separate shared guidelines from stage-only guidelines:
  - `skills/sdlc-lite/guidelines/workflow.md` — compact all-stage core (all 7 stages).
  - `skills/sdlc-lite/guidelines/quality.md` — slim verification baseline only (evidence table, evidence-over-claims, no artificial exclusions; read by `plan`, `bug`, `code`, `review`).
  - `skills/sdlc-lite/guidelines/branching.md` — task branch creation from `origin/<branch>` (read by `feature` and `bug` only).
  - `skills/sdlc-lite/guidelines/poc.md` — conditional POC policy (`spec` only, unchanged).
  - `skills/sdlc-lite/guidelines/stages/{init,feature,spec,plan,bug,code,review}.md` — one stage-only rules file per stage (absorbing `specification.md` into `stages/spec.md`, `review.md` + Review-only `quality.md`/`workflow.md` rules into `stages/review.md`, Code-only `quality.md`/`workflow.md` rules into `stages/code.md`, etc.).
  - Producer → consumer references that are not needed in full on routine runs remain explicit non-default pointers.
- **Affected components:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/guidelines/*` (new `stages/` directory and `branching.md`), `skills/sdlc-lite/commands/*.md`, `skills/sdlc-lite/templates/{spec,plan}.md`, `README.md`, `docs/index.html`.
- **Estimated code impact:** moderate
- **Fit to Feature:** Fully meets every Feature requirement and hard constraint: every file in every stage's static read list applies 100% to that stage (zero leakage on routine runs), every rule has a single source of truth with zero duplication, `workflow.md` is a compact all-stage core complemented by one stage-specific file per stage, and `poc.md` remains `spec`'s sole conditional read.
- **Benefits:** Clean visual and structural separation between shared modules (`guidelines/*.md`) and single-stage rules (`guidelines/stages/*.md`); eliminates the `bug` ↔ `feature` branch-setup pointer tension completely; preserves `guidelines/quality.md` and `guidelines/poc.md` paths.
- **Costs and risks:** **Partial fit (`⚠`) on directory simplicity, link compatibility, and update effort:** introduces a `stages/` subdirectory and one additional shared file (`branching.md`, 11 files total); moves `guidelines/review.md` to `guidelines/stages/review.md` (alongside renaming `specification.md` → `stages/spec.md`), requiring link updates in `commands/review.md`, `SKILL.md`, and `README.md`.
- **Constraints or conditions:** Keep `branching.md` strictly limited to branch creation (`feature` and `bug`) so it never accumulates Review publication checks or Code commit rules.
- **Evidence:** `skills/sdlc-lite/guidelines/workflow.md:55`, `commands/feature.md:23`, and `commands/bug.md:27` confirm branch creation is shared exclusively by `feature` and `bug`; `skills/sdlc-lite/guidelines/quality.md` confirms the verification evidence table is shared exclusively by `plan`, `bug`, `code`, and `review`.

#### Option C — Pure 2-tier flat `guidelines/` (dissolve `quality.md`, no `branching.md`)

- **Approach:** Keep only `skills/sdlc-lite/guidelines/workflow.md` (compact all-stage core), 7 per-stage files (`guidelines/{init,feature,spec,plan,bug,code,review}.md`), and conditional `guidelines/poc.md` (9 files total). Retire both `specification.md` and `quality.md`: move Code-only quality rules into `code.md`, Review-only quality rules into `review.md`, place the verification evidence table in one owner (e.g., `code.md`) with section pointers from `plan.md`, `bug.md`, and `review.md`, and place branch setup in `feature.md` with a section pointer from `bug.md`.
- **Affected components:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/guidelines/*` (removes `quality.md` and `specification.md`), `skills/sdlc-lite/commands/*.md`, `skills/sdlc-lite/templates/{spec,plan}.md`, `README.md`, `docs/index.html`.
- **Estimated code impact:** moderate
- **Fit to Feature:** Meets the static map, compact `workflow.md`, and 7 per-stage files requirements. **Partial fit (`⚠`) on zero cross-stage leakage and pointer isolation:** `plan`, `bug`, and `review` need the verification evidence table on routine runs, and `bug` needs branch setup on every run; forcing them to follow pointers into `code.md` and `feature.md` either leaks unrelated Code/Feature rules into their context or risks agents omitting required verification/branching checks when sticking strictly to their static read list. **Failed fit (`✗`) on backward compatibility of existing guideline links:** removes `quality.md`, requiring rewrites in `templates/spec.md` and `templates/plan.md` as well as all commands and docs.
- **Benefits:** Smallest possible file count (9 files) and simplest flat directory layout; literally every non-core, non-POC file maps 1:1 to a single stage.
- **Costs and risks:** High friction on routine runs of `plan`, `bug`, and `review` due to cross-stage pointers for frequently needed rules; breaking removal of `quality.md` across templates and docs.
- **Constraints or conditions:** Requires agents to perform targeted section reads into `code.md` and `feature.md` without loading surrounding rules — an unreliable assumption across different AI agents.
- **Evidence:** `skills/sdlc-lite/commands/{plan,bug,code,review}.md` all read `quality.md` today; `skills/sdlc-lite/templates/spec.md:91` and `skills/sdlc-lite/templates/plan.md:18` explicitly cite `quality.md`.

### Viability matrix

| Criterion | Option A | Option B | Option C |
|---|---:|---:|---:|
| Zero cross-stage rule leakage on routine runs (Economical / Functional fit) | ⚠ | ✓ | ⚠ |
| Single source of truth with pointer isolation (Effective / Rule integrity) | ⚠ | ✓ | ⚠ |
| Directory simplicity & minimal file count (Maintainability) | ✓ | ⚠ | ✓ |
| Compatibility with existing guideline paths (`quality.md`, `review.md`) | ✓ | ⚠ | ✗ |
| Initial migration & link-update effort (Cost and effort) | ✓ | ⚠ | ⚠ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. The option cards explain the evidence and implications behind every ⚠ and ✗. No scores or totals.

**Recommendation:** **Option B** (before user adjustment).

**Decision requested:** Resolved by user on 2026-12-21 (Option B with adjustment below).

## Technical solution

**Technical decision:** User selected **Option B (adjusted)** on 2026-12-21:
- **Shared guidelines (`skills/sdlc-lite/guidelines/`):** exactly 4 files — `workflow.md` (compact all-stage core), `quality.md` (slim verification baseline shared by `plan`, `bug`, `code`, `review`), `branching.md` (task branch creation shared by `feature` and `bug`), and `poc.md` (conditional read for `spec` only).
- **Stage-exclusive rules (`skills/sdlc-lite/commands/<stage>.md`):** every rule exclusive to a single stage lives directly in that stage's `commands/<stage>.md` (which is already read exclusively by that stage). No `guidelines/stages/` subfolder and no separate per-stage guideline files are created.
- **Retired single-stage guideline files:** `skills/sdlc-lite/guidelines/specification.md` is merged into `skills/sdlc-lite/commands/spec.md` and removed; `skills/sdlc-lite/guidelines/review.md` is merged into `skills/sdlc-lite/commands/review.md` and removed.
- **Static map (`skills/sdlc-lite/SKILL.md`):** maps each stage to its `commands/<stage>.md` plus the shared `guidelines/` file(s) it reads (and `guidelines/poc.md` as `spec`'s sole conditional read with its explicit trigger).

**Summary of selected solution vs. alternatives:**
- **Selected — Option B (adjusted):** Moderate code impact across `SKILL.md`, `guidelines/` (4 files total: `workflow.md`, `quality.md`, `branching.md`, `poc.md`), `commands/*.md` (7 files), `README.md`, and `docs/index.html`. Achieves zero cross-stage rule leakage, single source of truth with pointer isolation, fewer total files than unadjusted Option B (eliminates 7 extra files and the `stages/` folder), and removes the redundancy that already existed between `commands/spec.md` ↔ `guidelines/specification.md` and `commands/review.md` ↔ `guidelines/review.md`.
- **Unadjusted Option B (not selected):** Moderate impact; added 7 separate `guidelines/stages/*.md` files alongside `commands/*.md`, splitting a single stage's instructions across two files without improving isolation.
- **Option A / Option C (not selected):** Moderate impact; left `bug` (Option A) or `plan`/`bug`/`review` (Option C) relying on cross-stage pointers into another stage's file for rules needed on every routine run.

**Reason for the decision:** Merging stage-exclusive rules into `commands/<stage>.md` while keeping only genuine multi-stage shared modules (`workflow.md`, `quality.md`, `branching.md`) and conditional `poc.md` in `guidelines/` maximizes **Economical** (fewer file reads per invocation, zero irrelevant rules loaded) and **Effective** (single source of truth per stage, zero duplication between command and guideline files) without sacrificing **Agile** or **Efficient**.

### Feature deviation (requires explicit approval with this Spec)

- **Original Feature statement (`feature.md` — Desired outcome & Included):** "`workflow.md` becomes a compact all-stage core, complemented by one stage-specific rules file per stage."
- **Divergent decision:** Stage-exclusive rules live directly inside each stage's existing `skills/sdlc-lite/commands/<stage>.md` rather than in separate per-stage files under `skills/sdlc-lite/guidelines/`. `skills/sdlc-lite/guidelines/specification.md` and `skills/sdlc-lite/guidelines/review.md` are absorbed into `commands/spec.md` and `commands/review.md` and deleted.
- **Impact and rationale:** Delivers the exact same product goal (every stage loads only the compact all-stage core, its shared subset guidelines, and its own stage rules — with zero leakage and single source of truth) while cutting 7 redundant file reads per workflow and removing existing command/guideline duplication (`spec` and `review`). `feature.md` remains unmodified per SDLC Lite immutability rules; this deviation becomes current only when the user explicitly approves both this deviation and this Spec (`Status: approved`).

## Open product questions

None

## Credentials, permissions, and access

None

## Proofs of concept

None

## Requirements

- **S002-01 — Fixed static stage → files map in `SKILL.md`:** Replace `## Shared rules` in `skills/sdlc-lite/SKILL.md` with a fixed, static stage → files table mapping every stage (`init`, `feature`, `spec`, `plan`, `bug`, `code`, `review`) to its `commands/<stage>.md`, its always-read shared `guidelines/*.md` file(s), its conditional guideline (only `guidelines/poc.md` for `spec`, triggered only when analysis cannot settle a doubt), and its project-knowledge files (`.sdlc/project-context.md` and `.sdlc/implementation.md` where applicable). No script or dynamic agent selection of core rule files is introduced. Affected consumers: `skills/sdlc-lite/SKILL.md`, all 7 commands, `README.md`, `docs/index.html`.
- **S002-02 — Compact all-stage core in `guidelines/workflow.md`:** Reduce `skills/sdlc-lite/guidelines/workflow.md` strictly to rules that apply to all 7 stages: repository path conventions, high-level two-flow overview, `.sdlc/project-context.md` / `.sdlc/implementation.md` contract, multi-agent premise, immutability between steps and divergence recording, `Status: approved` approval contract, user-authorized exceptions, context guidance and request scope, high-level stage write boundaries, and general change policy/economy (with a concise pointer to `commands/code.md` for Code's local task commit exception). Remove all stage-exclusive rules (Init preferences, Feature/Bug branch creation, Spec/Bug readiness gates, Code execution records/subagents/resumption/commit details, and Review publication/PR draft details). Affected consumers: all 7 stages.
- **S002-03 — Slim shared verification baseline in `guidelines/quality.md`:** Reduce `skills/sdlc-lite/guidelines/quality.md` strictly to verification rules shared by `plan`, `bug`, `code`, and `review`: consulting `.sdlc/project-context.md` and `.sdlc/implementation.md`, aggregate vs. focused checks, no artificial exclusions or mirror tests, keeping write-formatters separate from verification gates, binding validated Plan gates, the `Change | Additional expected evidence` table, and evidence-over-claims recording discipline. Remove all Code-only rules (red/green and characterization tests, `## During implementation`, `Code:` stage gate and task review, `execution.md` slot lifecycle) and all Review-only rules (`First Review:` and `Later Reviews:` stage gates). Affected consumers: `plan`, `bug`, `code`, `review`, `templates/spec.md`, `templates/plan.md`.
- **S002-04 — Dedicated task branch creation module in `guidelines/branching.md`:** Create `skills/sdlc-lite/guidelines/branching.md` as the single source of truth for creating task branches from the declared `origin/<branch>` integration branch in `.sdlc/project-context.md` (missing-branch stop, remote refresh, refusal to branch from stale local ref when remote is unreachable, `feature/NNN-name` and `fix/NNN-name` naming, reuse of existing task branch, clean workspace check, recording effective branch in `feature.md` or `bug.md`, preparation-not-task rule). Used exclusively by `feature` and `bug`. Affected consumers: `commands/feature.md`, `commands/bug.md`, `SKILL.md`.
- **S002-05 — Stage-exclusive rules consolidated in `commands/<stage>.md` (single source of truth):** Move every stage-exclusive rule removed from `workflow.md` and `quality.md` into its owning `commands/<stage>.md`, absorb `guidelines/specification.md` into `commands/spec.md` and `guidelines/review.md` into `commands/review.md`, and remove `guidelines/specification.md` and `guidelines/review.md`. Deduplicate any rule that was previously repeated across `workflow.md`, `quality.md`, `specification.md`, `review.md`, and `commands/*.md`. Remove verbatim branch-creation paragraphs from `commands/feature.md` and `commands/bug.md`, replacing them with a reference to `../guidelines/branching.md` and their respective branch prefix (`feature/NNN-name` / `fix/NNN-name`). Affected consumers: all 7 `skills/sdlc-lite/commands/*.md`.
- **S002-06 — Aligned command read headers and isolated cross-stage pointers:** Update the opening read list in every `skills/sdlc-lite/commands/<stage>.md` so it matches the exact static map in `skills/sdlc-lite/SKILL.md` (with `../guidelines/poc.md` and `../templates/poc.md` remaining conditional in `commands/spec.md`). Where one stage references a rule owned by another stage (`init` → `feature`/`review` for preference resolution; `spec` → `plan` for readiness gate and POC non-reuse; `code` → `review` for `execution.md` slot production), use an explicit ownership pointer without adding the producing stage's file to the consuming stage's read list. Affected consumers: `SKILL.md`, all 7 `commands/*.md`.
- **S002-07 — Preserve `guidelines/poc.md`, templates, and workflow semantics without regression:** Keep `skills/sdlc-lite/guidelines/poc.md` intact as `spec`'s sole conditional guideline. Verify all templates under `skills/sdlc-lite/templates/` have valid relative links and zero references to deleted guideline files (`specification.md`, `guidelines/review.md`). Preserve all existing workflow flows (`feature → spec → plan → code → review` and `bug → code → review`), artifact schemas, approval gates, readiness gates, `execution.md` slot semantics, and Review decision-audit/PR-draft behavior with zero semantic regression. Affected consumers: `skills/sdlc-lite/guidelines/poc.md`, `skills/sdlc-lite/templates/*.md`.
- **S002-08 — Align public documentation (`README.md` and `docs/index.html`):** Update `README.md` (including `## Repository layout`) and `docs/index.html` so they accurately describe the 4 shared files in `guidelines/` (`workflow`, `quality`, `branching`, `poc`), stage-exclusive rules living in `commands/`, and the fixed stage → files map in `SKILL.md`. Affected consumers: `README.md`, `docs/index.html`.

## Contracts, data, and security

### Static stage → files map contract (`skills/sdlc-lite/SKILL.md`)

| Stage | Command file (exclusive rules + procedure) | Shared guidelines (always read) | Conditional guideline | Project knowledge |
|---|---|---|---|---|
| `init` | `commands/init.md` | `guidelines/workflow.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` (if present) |
| `feature` | `commands/feature.md` | `guidelines/workflow.md`, `guidelines/branching.md` | — | `.sdlc/project-context.md` |
| `spec` | `commands/spec.md` | `guidelines/workflow.md` | `guidelines/poc.md` (only when analysis cannot settle a doubt) | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `plan` | `commands/plan.md` | `guidelines/workflow.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `bug` | `commands/bug.md` | `guidelines/workflow.md`, `guidelines/branching.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `code` | `commands/code.md` | `guidelines/workflow.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `review` | `commands/review.md` | `guidelines/workflow.md`, `guidelines/quality.md` | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |

### Rule ownership & cross-stage pointer contract

| Rule / topic | Single source of truth | Consuming stage(s) (non-default pointer only) |
|---|---|---|
| Optional project preferences resolution (`backlog`, `PR draft`) | `commands/init.md` | `commands/feature.md` (reads saved backlog preference), `commands/review.md` (reads saved PR preference) |
| Task branch creation from `origin/<branch>` | `guidelines/branching.md` | Always read by `feature` and `bug` via static map |
| Spec readiness gate & POC policy trigger | `commands/spec.md` (+ conditional `guidelines/poc.md`) | `commands/plan.md` (checks Spec readiness gate & never reuses POC code), `commands/review.md` (checks POC reuse in decision audit) |
| Bug readiness gate & triage criteria | `commands/bug.md` | `commands/feature.md` (redirects pinpoint defects to `bug`), `commands/code.md` (requires `bug.md` `Status: approved`) |
| `execution.md` slot lifecycle, `D-NN`, subagents, local commits | `commands/code.md` | `commands/review.md` (audits `execution.md` claims, `D-NN`, and task reviews), `guidelines/workflow.md` (brief pointer to local commit exception) |
| First/later Review gates, decision audit (`P-NN`), PR draft refresh, publication check | `commands/review.md` | `commands/code.md` (runs `corrections` / `R-NN` / `P-NN` from `review.md`) |

### Compatibility and security invariants

- **No broken links:** Every Markdown relative link across `skills/sdlc-lite/`, `README.md`, and `docs/index.html` must resolve to an existing file after `guidelines/specification.md` and `guidelines/review.md` are removed.
- **No agent-specific lock-in:** All rules remain plain Markdown under `skills/sdlc-lite/`; `skills/sdlc-lite/agents/openai.yaml` remains a discovery-only adapter.
- **Security and authorization limits preserved:** No secrets/credentials in artifacts, no unauthorized push/deploy/destructive operations, and explicit `agent=<name>` authorization for Code subagents remain unchanged across `workflow.md` and `commands/code.md`.

## Acceptance and verification criteria

- **S002-01 & S002-06 (Static map & read alignment — Success):** Given `skills/sdlc-lite/SKILL.md` and all 7 `skills/sdlc-lite/commands/*.md`, when comparing each stage's row in `SKILL.md` against the opening read instructions of `commands/<stage>.md`, then both lists match 1:1, no script or dynamic selection exists, and `guidelines/poc.md` is the sole conditional entry (for `spec` only, with its explicit trigger). Test: static consistency inspection + grep verification across `skills/sdlc-lite/`.
- **S002-02, S002-03, S002-04 & S002-05 (Zero leakage & single source of truth — Success & Boundary):** Given the 4 files in `skills/sdlc-lite/guidelines/` (`workflow.md`, `quality.md`, `branching.md`, `poc.md`) and all 7 `skills/sdlc-lite/commands/*.md`, when auditing every section of each file against the stage map, then: (a) `workflow.md` contains zero rules exclusive to a subset of stages; (b) `quality.md` contains zero Code-only or Review-only rules; (c) `branching.md` contains only Feature/Bug branch creation; (d) `guidelines/specification.md` and `guidelines/review.md` no longer exist and no broken links to them remain anywhere in the repo; (e) no stage-specific rule is duplicated across files; and (f) no cross-stage pointer adds a producing stage's file to a consuming stage's read list. Test: link/grep audit + section-by-section content audit.
- **S002-07 (No workflow regression — End-to-end walkthrough):** Given a representative test feature and a representative test bug, when walking through `feature → spec → plan → code → review` and `bug → code → review` loading *only* the files listed in `SKILL.md`'s static map for each stage, then every gate (approval, Spec readiness, Bug readiness, Plan wave audit, Code subagent/slot/task-review/commit, Review decision-audit/PR-draft/publication check), artifact template, and lifecycle state is completely specified and unambiguous with no missing or contradictory rule. Test: documented end-to-end walkthrough of both flows against the updated skill files.
- **S002-08 (Public docs alignment — Integration/compatibility):** Given `README.md` and `docs/index.html`, when compared against `skills/sdlc-lite/`, then the listed guideline files (`workflow`, `quality`, `branching`, `poc`), stage-rule location (`commands/`), and static map description match the actual repository layout with no stale references to `specification` or `guidelines/review.md`. Test: manual consistency and diff review.

**Applicable gate:** Per `.sdlc/project-context.md` and `.sdlc/implementation.md`, this repository has no automated test runner, linter, or CI. The applicable gate is a full manual link audit (grep for `guidelines/`, `specification.md`, `review.md`, `branching.md`, `quality.md`, `workflow.md`, `poc.md`), cross-file consistency check against the `SKILL.md` static map, git diff review, and documented end-to-end walkthroughs for both the feature flow and the bug flow (recording all checks run and repository limits).

## Decisions and history

- 2026-12-21 — Created `spec.md` decision brief (`Status: decision pending`) comparing Options A, B, and C for stage-scoped workflow rules.
- 2026-12-21 — User selected **Option B (adjusted)**: 4 shared files in `guidelines/` (`workflow.md`, `quality.md`, `branching.md`, conditional `poc.md`), stage-exclusive rules consolidated directly into `commands/<stage>.md` (absorbing and removing `guidelines/specification.md` and `guidelines/review.md`), and fixed static map in `SKILL.md`. Recorded the Feature deviation from `feature.md` ("one stage-specific rules file per stage" → stage-exclusive rules in `commands/<stage>.md`) for explicit user approval alongside this Spec. Updated `spec.md` to `Status: proposed`.
