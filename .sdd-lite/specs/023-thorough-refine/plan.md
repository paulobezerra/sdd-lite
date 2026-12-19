# PLAN — Thorough, one-item-at-a-time refine

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** open

## Delivery strategy

Two tasks, sequenced because both write `skills/sdd-lite/commands/refine.md`: T023-01 restructures the readiness flow; T023-02 adds the independently deliverable Git authorization and checkpoint policy on top. Each leaves `refine.md` coherent and the gate passing.

## Tasks

- **T023-01 — `refine` audits contracts first, then refines one item at a time with a defined readiness proof.**
  - **Requirements:** S023-01, S023-02, S023-03, S023-04, S023-06, S023-07.
  - **Precondition:** Spec and Plan jointly approved; branch `spec/023-thorough-refine` clean.
  - **Scope:** In `skills/sdd-lite/commands/refine.md`: (1) put a shared contract audit first, before any step that generates or validates `.autopilot/` files, naming the governing installed sources (`commands/autopilot.md`, `scripts/host-deliver.sh`, `scripts/deliver.py`, `scripts/routing.py`, the compose recipe) as authoritative for first-time setup, with existing project files audited against them; (2) keep the shared isolation, gate, CLI and routing steps after the audit; (3) turn item handling into a sequential per-item loop with a recommendation plus selectable alternatives (interactive choice prompt when supported) for each open point and bounded POC proposals on remaining uncertainty; (4) state the readiness proof (routing loads via `routing.py`, isolation checks, quality gate, CLI probes, host `--check` dry run) and that any failure keeps the item `pending`; `--check` runs only after reading `check_delivery` and obtaining authorization for any branch creation or push it performs. Replace compressed text rather than appending; preserve other behavior. Update `README.md` / `docs/index.html` `refine` rows only if inaccurate.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** given the edited files, when read, then the audit precedes every `.autopilot/` generate/validate step, the proof and its `pending` failure rules are explicit, the per-item loop and recommendation format are explicit, other refine behavior is unchanged, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Record current section order and preserved rules (legacy mapping, compose recipe, CLI probes, Definition of Done, routing); a checklist of the points above fails on the current text and passes after.
  - **Gate:** `python3 .autopilot/check.py`; manual requirement-by-requirement read and diff review.
  - **Dependencies:** none.

- **T023-02 — `refine` obtains missing Git authorization and codifies checkpoints instead of handing manual steps to the owner.**
  - **Requirements:** S023-05.
  - **Precondition:** T023-01 delivered and its diff verified (same file).
  - **Scope:** In `skills/sdd-lite/commands/refine.md`: refine runs Git setup (branch creation, commits, pushes) directly; existing grants (Definition of Done "Autopilot may do alone", the owner's current instruction, recorded project-context decisions) are preserved and reused without re-asking; when an operation is not covered, ask the owner for that exact action (branch/remote) before running it and record the grant in project context; never hand manual Git commands or bootstrap/transition reminders to the owner; any required mid-run pause or bootstrap checkpoint is codified in `.autopilot/delivery.sh` using the existing `BOOTSTRAP_PAUSE` verifier mechanism.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`.
  - **Acceptance:** given the edited file, when read, then the grant-reuse, ask-when-missing, record, no-manual-hand-off and codified-checkpoint rules are explicit, T023-01 content is intact, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** A checklist of those rules fails on the post-T023-01 text and passes after; T023-01 sections diff-unchanged.
  - **Gate:** `python3 .autopilot/check.py`; manual read and diff review.
  - **Dependencies:** T023-01.

## Execution waves

- **Wave 1:** T023-01.
- **Wave 2:** T023-02 (depends on T023-01; both write `refine.md`).

## Risks and final verification

Wording drift across `refine.md`, README and docs, and the two tasks contradicting each other in the same file; covered by the diff review and the gate after each task.
