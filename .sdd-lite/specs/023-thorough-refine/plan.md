# PLAN — Thorough, one-item-at-a-time refine

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** approved

## Delivery strategy

One proportional documentation task implements the complete ordered refine flow, including its authorization rules and independently scoped checkpoint completion requirements. The Spec remains proposed; independent joint approval of both artifacts is required before Code.

## Tasks

- **T023-01 — Refine one item at a time using an authorized, executable readiness proof.**
  - **Requirements:** S023-01, S023-02, S023-03, S023-04, S023-05, S023-06, S023-07.
  - **Precondition:** Spec and Plan independently approved together; inspect the current command, governing installed runner contracts, project context and existing diff.
  - **Scope:** In `skills/sdd-lite/commands/refine.md`, replace the compressed sequence with the Spec's shared contract audit, shared decision and setup sequence, then deep sequential item loop. State recommendations and alternatives, uncertainty/POC handling, and the full authorization rule where the setup and proof invoke host code: audit the entire sourced hook and transitive preflight helpers and their effects; reuse applicable grants, obtain and record missing grants, enforce the Telegram prohibition on `origin` mutations and inline confirmation for every local commit even through wrappers. Specify a runnable hook and authorized integration branch creation/publication before host bootstrap, clean setup and decisions, isolation before container routing validation, gate and mode-appropriate CLI probes. Specify actual host preflight for host delivery, existing container-only preflight for legacy `local` without a hook, and the isolated ready-overlay rehearsal for mapped originals with preserved seed and separately verified real host prerequisites. Require transition automation and verified completion for each applicable checkpoint independently of the authorization wording; a pause or printed reminder alone is insufficient. Preserve existing contracts and update the `refine` descriptions in `README.md` or `docs/index.html` only if inaccurate. Do not add a mandatory runner test suite.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** Given first-time setup, branch establishment precedes bootstrap fetch and isolation precedes container validation; uncommitted decisions or setup are settled with authorization and a clean checkout without discarding unrelated changes. Given a pending mapped overlay, the rehearsal passes only with a matching clean copy and unchanged pinned seed, real prerequisites independently verified, and no real readiness change until success. Legacy `local` without a hook uses container preflight. Unauthorized source-time/helper effects, forbidden Telegram origin mutations, missing commit confirmation, unavailable offline bridge, or incomplete checkpoint transitions block readiness. Subscription and offline proofs have their distinct criteria. Each selected item is settled and proved before marking it ready; existing behavior remains compatible.
  - **TDD/characterization:** Before editing, review existing section order and preserve legacy mapping, delivery modes, compose isolation, dependency, POC and CLI contracts. Use a requirements checklist and the Spec's first-time, pending-overlay, dirty-checkout, missing-remote, bridge, source-time authorization, Telegram and reminder-only checkpoint scenarios; verify the existing text fails the new requirements and the result addresses each without changing runner contracts.
  - **Gate:** `python3 .autopilot/check.py`; manual scenario, requirement coverage, documentation consistency and diff review. This gate checks links and command coverage, not semantics.
  - **Dependencies:** none.

## Execution waves

- **Wave 1:** T023-01.

## Risks and final verification

A disposable rehearsal must not be confused with proof of the actual remote or hook effects, and must not change the pinned seed; review both boundaries explicitly. Check that each S023 requirement and each failure scenario is covered and that unrelated instructions are preserved. No Code work is authorized until independent joint approval.
