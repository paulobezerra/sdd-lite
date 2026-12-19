# SPEC — Thorough, one-item-at-a-time refine

**ID:** 023-thorough-refine · **Status:** proposed · **Date:** 2026-12-19

**Branch:** `spec/023-thorough-refine` (pre-existing local branch, clean, at `6cdb307` of `release/v2.0`; reused as-is, no fetch or branch operation performed in this unattended run)

## Objective

`refine` (`skills/sdd-lite/commands/refine.md`) is compressed and invites a single summary pass over many backlog items, leaving technical gaps and unverified contracts that stall Autopilot mid-run. Outcome: every item marked `ready`, and the isolated environment, are genuinely ready to run unattended, through structured one-item-at-a-time refinement.

## Users and context

Project owners running `$sdd-lite refine [ID]` before `autopilot`. Source: backlog item `023-thorough-refine` in `.sdd-lite/backlog.md` (status `ready`, depends on `021-unify-feature-and-spec` and `022-generic-cli-and-routing-graph`, both delivered). Current behavior (verified in `refine.md`): "Select and settle" analyzes all selected items together, with no required recommendation format, no required audit of the runner/`delivery.sh` contracts, and no rule about who runs Git setup.

## Scope

- **In:** Rewrite the procedure text of `refine.md` (and the matching one-line summaries in `README.md` and `docs/index.html` only if their wording becomes inaccurate) so that it requires:
  1. Deep, sequential, one-item-at-a-time refinement; no batched superficial approval list. Shared environment checks (Docker, isolation, CLIs, routing) run once, then each item is settled and marked in turn.
  2. For every open point, a concrete recommendation plus selectable alternatives (host interactive choice prompt when supported, otherwise a numbered list), never a bare list of problems.
  3. Before generating or validating `.autopilot/` files, auditing the real contracts in code (`.autopilot/delivery.sh`, the runner scripts under `/skill/scripts`, `compose.yml`, `autopilot.md`), never guessing them; no item `ready` with an unresolved risk.
  4. Researching, analyzing and proposing a bounded POC whenever technical uncertainty remains (existing POC mechanism); item stays `pending` until every gap is closed and the environment is verified end to end.
  5. Never handing manual Git setup commands or manual transition/bootstrap reminders to the owner: ask explicit permission to run branch/commit/push steps directly; any required mid-run pause or bootstrap checkpoint is codified in `.autopilot/delivery.sh` (existing `BOOTSTRAP_PAUSE` verifier mechanism), not left to memory.
- **Out:** Changes to `autopilot.md`, runner/delivery scripts, other commands, the backlog format, mapped-legacy logic, the compose recipe, CLI probing steps (kept as-is), and any new script or check.

## Acceptance criteria

- `refine.md` states each of the five points above explicitly and unambiguously.
- Existing refine behavior not named above (legacy mapping, compose recipe, CLI probes, Definition of Done, routing) is preserved.
- `python3 .autopilot/check.py` exits 0; README and docs descriptions of `refine` stay consistent with the new text.

## Constraints

Markdown-only; skill stays project-agnostic; English artifacts; keep the text compact (item 011 favors lighter skill text), reorganizing rather than appending where possible.

## Architecture and approach

Edit `refine.md` only: restructure "Select and settle" into an ordered per-item loop (select → audit contracts → recommend with alternatives → decide → POC if needed → mark), and add the Git-authorization / codified-checkpoint rule to the delivery paragraph. Environment sections stay shared and run once before the loop.

## Contracts and interfaces

Command interface (`refine [ID]`), file write boundaries in `workflow.md` (`refine` owns backlog, Init artifacts, `.autopilot/`, backlog `pocs/`) and `delivery.sh` hook names are unchanged.

## Data and state

No data. Status transitions (`pending`/`ready`, mapped-legacy overlay) unchanged; only the conditions to reach `ready` become stricter.

## Credentials, permissions, and access

None.

## Open product questions

None.

## Risks

- Overlong text reduces agent compliance: mitigate by replacing, not adding, compressed passages.
- Wording drift between `refine.md`, README and docs: mitigate with a consistency read and the quality gate.

## Proofs of concept

None.

## Decision brief — complete before asking the user to choose

**Verified baseline:** `refine.md` (81 lines) selects all eligible items at once and has no per-item loop, recommendation format, contract-audit rule, or Git-authorization rule; `autopilot.md` and `.autopilot/delivery.sh` already provide the `BOOTSTRAP_PAUSE` mechanism the new rule can point to.

**Decision drivers:** backlog decisions (one item at a time; recommendations with alternatives; audit contracts; POC on uncertainty; no manual Git hand-off); hard constraint: skill-text-only change.

**Recommendation:** Single viable solution: edit `refine.md` in place. Alternatives fail: a new command or validator script is out of scope and adds surface (backlog item defines no such need); changing `autopilot.md` does not change how refine behaves.

**Decision requested:** None — proceed with the only viable solution.

## Technical solution

**Technical decision:** 2026-12-19 — edit `refine.md` in place (single evident solution, simplest; decided unattended by the author under delegated approval).

**Reason for the decision:** The defect lives in refine's instructions; text edits are the minimal change and are verified by the existing gate plus a diff review.

## Requirements

- **S023-01** — `refine` processes selected items sequentially, one at a time in depth, after shared environment checks; it never produces a batched summary approval list.
- **S023-02** — Every unresolved point is presented with a concrete recommendation and selectable alternatives (interactive choice prompt when the host supports it).
- **S023-03** — Before writing or validating `.autopilot/` files, refine audits the actual runner, `delivery.sh`, compose and environment contracts in code; no item is `ready` with an unresolved risk.
- **S023-04** — Remaining technical uncertainty leads to research and a proposed bounded POC (existing authorization rules); the item stays `pending` until gaps close and the environment is verified end to end.
- **S023-05** — Refine never hands manual Git commands or manual bootstrap/transition reminders to the owner: it asks permission to run them, and codifies any mid-run pause or bootstrap checkpoint in `.autopilot/delivery.sh`.
- **S023-06** — Unnamed refine behavior is preserved; README and `docs/index.html` descriptions remain accurate.

## Contracts, data, and security

Documentation-only. No secrets introduced; the existing rule that production credentials stay on the host is retained.

## Acceptance and verification criteria

- **Success:** given the edited `refine.md`, when read, then S023-01..05 are each stated explicitly. Test: manual requirement-by-requirement read and diff review.
- **Failure/boundary:** given legacy-mapping, compose, CLI-probe and Definition of Done sections, when diffed, then they are unchanged except for reordering needed by the loop. Test: diff review.
- **Integration/compatibility:** README/docs `refine` rows and links still consistent. Test: `python3 .autopilot/check.py` exits 0.

**Applicable gate:** `python3 .autopilot/check.py` plus manual consistency and diff review (`guidelines/quality.md`, `.sdd-lite/implementation.md`).

## Decisions and history

- 2026-12-19 — Edit `refine.md` only (README/docs only if inaccurate); no script changes. Reason: simplest solution meeting the backlog decisions.
