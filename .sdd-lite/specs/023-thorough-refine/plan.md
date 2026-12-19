# PLAN — Thorough, one-item-at-a-time refine

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** open

## Delivery strategy

One vertical task: the change is a single-file procedure rewrite plus consistency check of two summary descriptions. Splitting it would be artificial.

## Tasks

- **T023-01 — `refine` runs thorough, per-item, contract-audited refinement without manual Git hand-offs.**
  - **Requirements:** S023-01, S023-02, S023-03, S023-04, S023-05, S023-06.
  - **Precondition:** Spec and Plan jointly approved; branch `spec/023-thorough-refine` clean.
  - **Scope:** In `skills/sdd-lite/commands/refine.md`, restructure "Select and settle" into shared checks once, then a sequential per-item loop (audit runner/`delivery.sh`/compose/environment contracts in code → recommendation with selectable alternatives → decisions → bounded POC if uncertainty remains → mark `ready` only with no unresolved risk and environment verified end to end); add the rule that Git setup is run directly after explicit owner permission and that mid-run pause/bootstrap checkpoints are codified in `.autopilot/delivery.sh`. Replace compressed text rather than appending; preserve all other behavior. Update the `refine` rows in `README.md` and `docs/index.html` only if their wording becomes inaccurate.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** given the edited files, when read, then S023-01..05 are each explicit, legacy/compose/CLI/DoD/routing behavior is preserved, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Characterize first: record the current `refine.md` section headings and preserved rules (legacy mapping, compose recipe, CLI probes, DoD, routing); a requirement checklist (S023-01..05) fails against the current text and passes after.
  - **Gate:** `python3 .autopilot/check.py`; manual requirement-by-requirement read and diff review (documentation gate in `quality.md`).
  - **Dependencies:** none.

## Execution waves

- **Wave 1:** T023-01.

## Risks and final verification

Wording drift across `refine.md`, README and docs; covered by the task's consistency read and the gate.
