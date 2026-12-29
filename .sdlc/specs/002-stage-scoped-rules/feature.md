# FEATURE — Stage-scoped workflow rules

**ID:** 002-stage-scoped-rules · **Status:** approved · **Date:** 2026-12-21

**Branch:** `feature/002-stage-scoped-rules`

## Business need

Today, every SDLC Lite command loads `skills/sdlc-lite/guidelines/workflow.md`, which mixes rules that apply only to specific stages (such as Init project preferences, Feature/Bug branch setup, Spec and Bug readiness gates, Code subagent orchestration and execution slots, and Review PR drafts and publication checks). Likewise, `skills/sdlc-lite/guidelines/quality.md` mixes Code-only rules (red/green tests, task review, `execution.md` slot lifecycle) with Review-only rules (first-audit vs. re-audit gates) while being read across multiple stages.

Because every invocation loads rules meant for other stages, agents spend tokens reading and filtering irrelevant instructions (**Economical**) and face unnecessary risk of applying another stage's rule to the current step (**Effective**).

## Desired outcome

- Every SDLC Lite stage (`init`, `feature`, `spec`, `plan`, `bug`, `code`, `review`) receives only the small shared core that applies to all stages plus the rules that belong to that stage — never rules that serve only another stage.
- `workflow.md` becomes a compact all-stage core, complemented by one stage-specific rules file per stage.
- Each stage-specific rule has a single source of truth; when a rule is produced by one stage and referenced by another, it lives with the producing stage and the consuming stage points to it rather than duplicating it.
- `skills/sdlc-lite/SKILL.md` provides a fixed, static map (stage → files) declaring what each stage reads, with no script and no agent-side choice of which core rule files to load. `guidelines/poc.md` remains on-demand and is declared in that map as `spec`'s sole conditional read, with its explicit trigger (only when analysis cannot settle a doubt).
- Existing workflow flows (`feature → spec → plan → code → review` and `bug → code → review`), artifacts, templates, and lifecycle states behave identically with no regression.
- Public documentation (`README.md` and `docs/index.html`) reflects the updated guideline organization.

## Boundaries and context

- **Source:** Improvement backlog item `002` in [sdlc-lite-backlog-de-melhorias.md](../../../sdlc-lite-backlog-de-melhorias.md).
- **Included:**
  - Restructuring `skills/sdlc-lite/guidelines/workflow.md` into a small cross-stage core and per-stage rule files so no stage loads rules exclusive to another stage.
  - Eliminating cross-stage rule leakage across *every* guideline file read by any stage (including `skills/sdlc-lite/guidelines/quality.md`, which currently mixes Code-only and Review-only rules across `plan`, `bug`, `code`, and `review`), not only `workflow.md`.
  - Consolidating every stage-specific rule into a single source of truth, owned by the producing stage when used by two stages, with an explicit pointer from the consuming stage.
  - Defining the fixed stage → files map in `skills/sdlc-lite/SKILL.md` (without scripts or dynamic agent selection), with `guidelines/poc.md` declared as the sole conditional read in the map (for `spec`, triggered only when analysis cannot settle a doubt), and aligning each command procedure's read instructions with that map.
  - Updating `README.md` and `docs/index.html` where they describe the skill's guideline layout.
  - Validating that a test feature and a test bug traverse their full flows without regression.
- **Out of scope:**
  - Changing workflow stages, flows, artifact formats, or lifecycle states.
  - Merging `feature` and `spec` (deferred to backlog item `003`).
  - Changing state/approval semantics (`004`), removing mandatory subagents in `code` (`005`), changing `review` output (`006`), or introducing scripts/CLI tooling (`007`).
- **Product constraints and value alignment:**
  - Directly improves **Economical** (stops loading irrelevant stage rules on every invocation) and **Effective** (removes cross-stage rule ambiguity) while keeping **Agile** (same steps and approvals) and **Efficient** (deterministic static map, no manual rule selection or rework) at parity.
  - **Conditional `poc.md` preserved for Economical:** `skills/sdlc-lite/guidelines/poc.md` stays on-demand, declared in `SKILL.md`'s static map as `spec`'s sole conditional read with its explicit trigger (only when analysis cannot settle a doubt). This avoids spending tokens on POC rules during routine `spec` runs while keeping the rest of the map strictly static and deterministic.
  - **Value tension — cross-stage pointers vs. rule isolation (**Economical** / **Effective**):** When a consuming stage points to a rule owned by a producing stage, the pointer must avoid pulling the producing stage's unrelated rules into the consuming stage's default read set.
  - **Repository constraint:** This repository has no automated test suite (`.sdlc/project-context.md`); regression validation for the test feature and test bug relies on documented end-to-end walkthroughs.

## Success signals

- Reviewing the fixed stage → files map in `skills/sdlc-lite/SKILL.md` and the contents of every mapped file confirms that no stage receives any rule that serves only another stage, and no stage-specific rule is duplicated across files.
- Every command file's read list matches the static map in `SKILL.md`, with no script, no agent-side selection of core rule files, and `guidelines/poc.md` as the sole conditional entry (for `spec`, with its explicit trigger).
- A test feature completes `feature → spec → plan → code → review` and a test bug completes `bug → code → review` with no regression in gates, artifacts, or lifecycle states.
- `README.md` and `docs/index.html` stay consistent with the updated guideline structure.
