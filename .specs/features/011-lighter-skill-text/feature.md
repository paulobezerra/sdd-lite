# FEATURE — Lighter skill text

**ID:** 011-lighter-skill-text · **Status:** approved · **Date:** 2026-12-12

**Branch:** `feature/011-lighter-skill-text`

## Business need

Every agent session reloads SDD Lite's instruction files before doing any project work. `code.md` and `workflow.md` alone total roughly 37 KB, and the full skill text exceeds 148 KB, so every stage spends time and tokens reading duplicated or low-value instructions before it starts—both in manual use and in `autopilot`.

## Desired outcome

SDD Lite lives up to the "Lite" in its name: each command loads only the instruction text it actually needs, and every stage starts faster and consumes fewer tokens while preserving the exact same workflow behavior, approvals, stage gates, and safety protections.

## Boundaries and context

- **Source backlog item:** [011-lighter-skill-text](../../backlog.md#011-lighter-skill-text--ready).
- **Included:**
  - Analyzing and trimming SDD Lite's skill instruction files, starting with `workflow.md` and `code.md` and extending across the remaining commands, shared guidelines, `SKILL.md`, and verbose template guidance so each stage loads only what it needs.
  - Cutting repetition across and within files, rare/legacy edge-case verbosity, and prose that does not change agent behavior, without imposing an arbitrary size target unless published studies establish one.
  - Preserving all approvals, stage gates, immutability rules, and protection of user work and credentials.
  - Proving that no needed rule was lost through a rule-by-rule review of the new text against the old text by an independent model that did not make the cuts, correcting anything lost by mistake.
- **Out of scope:**
  - Changing SDD Lite commands, workflow flows, stage gates, artifact status markers, or behavioral contracts.
  - Modifying `skills/sdd-lite/scripts/deliver.py`, `.autopilot/check.py`, `README.md`, `docs/index.html`, or `agents/openai.yaml`.
  - Running the link-shortener end-to-end validation (scheduled after this item is delivered).
- **Product constraints:**
  - Completed as a separate piece of work, with care, before the link-shortener run (decided by the user on 2026-12-12).
  - Manual use and `autopilot` delivery must retain identical behavior.
  - CLIs authorized for this run: Claude Code and Antigravity only (Codex is excluded by user decision on 2026-12-12).

## Success signals

- Each command loads less skill text (starting with substantial reductions in `workflow.md` and `code.md`, plus reduced per-stage loaded totals across the workflow) without changing how stages behave.
- Every command reads only the shared guidelines and templates it needs for its own stage.
- Approvals, stage gates, immutability, and protection of user work and credentials remain intact across manual and `autopilot` runs.
- An independent model that did not perform the cuts reviews the new text against the prior text rule by rule and confirms no required rule was lost (with any accidental loss restored).

## Product questions

None.
