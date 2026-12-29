# FEATURE — Single proportional spec

**ID:** 003-single-proportional-spec · **Status:** approved · **Date:** 2026-12-21

**Branch:** `feature/003-single-proportional-spec`

## Business need

Today, every non-bug change in SDLC Lite must pass through three separate planning stages before implementation (`feature → spec → plan`), producing three documents and requiring three separate user approvals. In addition, `spec` generates option cards and a viability matrix by default even for low-risk decisions (as observed in items `000`, `001`, and `002`), and treats every technical doubt that needs verification either as pure reading or as a full POC requiring upfront authorization.

This imposes unnecessary tokens (**Economical**) and extra stages, documents, and approval round-trips (**Agile**) on small, low-risk changes without improving delivery quality (**Effective**) or removing rework (**Efficient**).

## Desired outcome

- The `feature` stage ceases to exist. The primary workflow becomes **`spec → plan (optional) → code → review`**, while the pinpoint bug workflow remains **`bug → code → review`**.
- `spec` becomes the single entry point for non-bug work, carrying a concise, proportional template (distributed in English and rendered in each project's configured artifact language):
  - **Fixed sections:** `Origin` (backlog item or short intent), `Need`, `Scope`, `Acceptance criteria` (`AC-01…` in English; rendered in the project's artifact language, e.g., `CA-01…` in Portuguese), and `Impacts and verifications`.
  - **Optional sections (included only when populated, never as empty headings):** `Technical decision`, `Alternatives`, `Tasks`, `Dependencies`, `Rollback`, and `Open items`.
  - **Readiness gate and investigation placement:** `Open items` holds open questions, still-undefined credentials/permissions, and in-progress POCs; a spec cannot be approved while `Open items` exists — once each item is resolved, it moves to its final place and the `Open items` section is removed. Defined credentials/permissions ready for `code` live in `Dependencies`. Quick-verification one-liners and resolved POC links live in `Impacts and verifications`.
  - **Branch naming:** Task branches continue using the `feature/NNN-name` prefix (indicating the type of work, not the retired stage).
- **Risk-proportional alternatives:** Option cards and a viability matrix appear only when explicitly requested by the user, or when the change involves at least one risk trigger: external library swap, data schema change, public contract change, security, or an irreversible operation. The criterion is **risk, not size**. Low-risk changes (such as items `000`, `001`, and `002`) no longer produce option cards or matrices.
- **Optional `plan`:** `plan` is created only when there are multiple tasks with dependencies or execution waves. When `plan` is not needed, tasks live directly in the `Tasks` section of `spec.md`, and the change reaches `code` with a single approval (the approved `spec.md`).
- **Risk-aligned bug triage:** `bug` triage redirects to `spec` any defect that triggers the same risk criteria (external library swap, data schema change, public contract change, security, or irreversible operation), in addition to defects requiring product decisions or a POC.
- **Two-level investigation during `spec`:**
  - **Quick verification:** a local test in a temporary folder, with no external access, no credentials, no cost, and no changes to the project. The agent runs it during analysis without asking for approval and records what was tested and the result in a single line under `Impacts and verifications` in `spec.md`.
  - **POC:** required when verification needs external access, credentials, or cost, or when the result determines whether the spec is viable. While in progress or undecided, it sits in `Open items` (blocking approval), requires explicit user authorization, and follows `guidelines/poc.md`; once resolved, its link and outcome live in `Impacts and verifications`.
  - **Tie-breaker and token discipline:** when in doubt between the two levels, treat it as a POC. `guidelines/poc.md` is read only at the POC level, never during routine specs or quick verifications.
- Public documentation (`README.md`, `docs/index.html`) and agent discovery metadata (`agents/openai.yaml`) reflect the new flow and single proportional spec.

## Boundaries and context

- **Source:** Improvement backlog item `003` in [sdlc-lite-backlog-de-melhorias.md](../../../sdlc-lite-backlog-de-melhorias.md) and explicit user decisions in this session (including the two-level investigation rule).
- **Reference baseline (what must stop happening):** The specs for items `000`, `001`, and `002` generated option cards and viability matrices for low-risk decisions.
- **Included:**
  - Retiring the `feature` stage (removing `feature` as a command, stage, and artifact from the workflow, static map, commands, guidelines, templates, `agents/openai.yaml`, `README.md`, and `docs/index.html`) and moving entry-point responsibilities (backlog intake and `feature/NNN-name` task branch creation) to `spec`.
  - Defining the new proportional English `spec.md` template (5 fixed sections with `AC-01…`, rendered in the project's artifact language; 6 optional sections omitted when empty: `Technical decision`, `Alternatives`, `Tasks`, `Dependencies`, `Rollback`, `Open items`), updating the readiness gate to block approval while `Open items` exists, placing defined credentials in `Dependencies` and quick-verification / POC records in `Impacts and verifications`, and enforcing the risk-based trigger for option cards and viability matrix.
  - Making `plan` optional (multi-task with dependencies or waves) and updating `code` and `review` to consume tasks directly from `spec.md` when no `plan.md` exists, reaching `code` with a single approval on `spec.md`.
  - Aligning `bug` triage with the risk criteria and redirecting failed triage to `spec`.
  - Introducing the two-level investigation policy (quick verification vs. POC, with "when in doubt, POC" and conditional loading of `guidelines/poc.md` at the POC level only), and aligning `guidelines/poc.md` where it currently assumes a POC only compares multiple options already in the spec.
  - Validating all three acceptance scenarios (small test feature, public contract change, and locally resolvable technical doubt).
- **Out of scope:**
  - Changing approval/lifecycle states, commit-bound approval, or `blocked`/`cancelled` states (deferred to backlog item `004`).
  - Removing mandatory subagents or task reviews in `code` (`005`).
  - Changing `review` output schema (`006`).
  - Adding CLI tooling or generated index (`007`).
- **Value alignment and trade-offs (Economical, Agile, Efficient, Effective):**
  - **Economical (gain):** Retiring `feature.md`, omitting empty sections, skipping option cards/matrices on low-risk changes, skipping `plan.md` on simple changes, and keeping `guidelines/poc.md` unread unless POC-level directly reduce token consumption per delivered change.
  - **Agile (gain):** Small features move from three approvals (`feature`, `spec`, `plan`) to a single approval (`spec`), and locally testable technical doubts no longer pause for approval.
  - **Efficient (parity/gain):** Eliminates restating the same need and scope across `feature.md`, `spec.md`, and `plan.md`, reducing mechanical copy and rework.
  - **Effective (tensions to protect):**
    1. *Readiness gate vs. no empty headings:* Resolved by the optional `Open items` section — empty `None` sections disappear (**Economical**), while approval remains strictly blocked whenever `Open items` exists (**Effective**). Defined credentials move to `Dependencies` and quick-verification / POC links to `Impacts and verifications` only when present.
    2. *Unapproved quick verification:* Running local tests without user authorization accelerates **Agile** and **Economical**, but could threaten **Effective** (project safety/isolation) if boundaries blur. Enforcing temp-folder-only, zero external access/credentials/cost, zero project edits, and "when in doubt, POC" protects **Effective**.
    3. *Skipping `plan.md` before item `005`:* Until `005` simplifies `code`, tasks inside `spec.md`'s `Tasks` section must still carry enough structure (ID, acceptance, write paths) for `code` and `review` to stay at parity on **Effective** and **Efficient**.
- **Repository constraint:** This repository has no automated test suite (`.sdlc/project-context.md`); validation of the acceptance scenarios relies on documented walkthroughs and link/consistency audits.

## Success signals

- A small test feature produces a single `spec.md` with no `Alternatives` section and no viability matrix, with tasks inside its `Tasks` section, and reaches `code` with a single approval (`spec.md` approved, no `feature.md` and no `plan.md`).
- A test change affecting a public contract produces the `Alternatives` section with option cards and viability matrix.
- A technical doubt that can be resolved locally (temp folder, no external access, no credentials, no cost, no project changes) is closed via quick verification without requesting user approval, and recorded in a single line in `spec.md` (what was tested and the result), without reading `guidelines/poc.md`.
- A bug report triggering any risk criterion (external library swap, data schema change, public contract change, security, or irreversible operation) is redirected by `bug` triage to `spec`.
- No stale references to a `feature` stage/command remain across `skills/sdlc-lite/`, `README.md`, or `docs/index.html`.
- A spec with an `Open items` section is blocked from approval; once resolved and removed (with defined credentials in `Dependencies` and quick verification / POC links in `Impacts and verifications`), the spec has no empty sections and passes the readiness gate.
