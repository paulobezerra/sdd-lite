# SPEC — Thorough, one-item-at-a-time refine

**ID:** 023-thorough-refine · **Status:** proposed · **Date:** 2026-12-19

**Branch:** `spec/023-thorough-refine` (pre-existing local branch, clean, at `6cdb307` of `release/v2.0`; reused as-is, no fetch or branch operation performed in this unattended run)

## Objective

`refine` (`skills/sdd-lite/commands/refine.md`) is compressed and invites a single summary pass over many backlog items, leaving technical gaps and unverified contracts that stall Autopilot mid-run. Outcome: every item marked `ready`, and the isolated environment, are genuinely ready to run unattended, through structured one-item-at-a-time refinement.

## Users and context

Project owners running `$sdd-lite refine [ID]` before `autopilot`. Source: backlog item `023-thorough-refine` in `.sdd-lite/backlog.md` (status `ready`, depends on `021-unify-feature-and-spec` and `022-generic-cli-and-routing-graph`, both delivered). Current behavior (verified in `refine.md`): "Select and settle" analyzes all selected items together, with no required recommendation format, no required audit of the runner/`delivery.sh` contracts, and no rule about who runs Git setup.

## Scope

- **In:** Rewrite the procedure text of `refine.md` (and the matching one-line summaries in `README.md` and `docs/index.html` only if their wording becomes inaccurate) so that it requires:
  1. Deep, sequential, one-item-at-a-time refinement; no batched superficial approval list. Order: (a) one shared **contract audit** (see 3); (b) the shared isolation, gate, CLI and routing steps, which generate or validate `.autopilot/` files and therefore run only after the audit; (c) each item settled and marked in turn.
  2. For every open point, a concrete recommendation plus selectable alternatives (host interactive choice prompt when supported, otherwise a numbered list), never a bare list of problems.
  3. A shared contract audit, performed first and before any step that generates or validates `.autopilot/` files, reading the real contracts in code, never guessing them. **Governing sources**: the installed skill (`$SDD_SKILL`, mounted as `/skill`) is authoritative for first-time setup when project files do not exist yet: `commands/autopilot.md` (`delivery.sh` hooks and variables, routing file shape), `scripts/host-deliver.sh` (preflight order, `--check`, `--bootstrap-import`, hook invocation), `scripts/deliver.py` (container `--check`, delivery markers), `scripts/routing.py` (`load_config_file` validates the routing file), and the compose recipe in `refine.md`. Existing project files (`.autopilot/delivery.sh`, `compose.yml`, routing JSON) are audited against those sources when present and never override them. No item is `ready` with an unresolved risk.
  4. Researching, analyzing and proposing a bounded POC whenever technical uncertainty remains (existing POC mechanism); item stays `pending` until every gap is closed and the environment is verified end to end.
  5. Never handing manual Git setup commands or manual transition/bootstrap reminders to the owner. Git operations the agent runs directly (branch creation, commits, pushes) require authorization: honor grants that already exist (in `## Definition of Done` "Autopilot may do alone", the owner's current instruction, or earlier recorded decisions in project context); when a needed operation is not covered, ask the owner for it (target branch/remote, exact action) before running it, and record the new grant in project context. Any required mid-run pause or bootstrap checkpoint is codified in `.autopilot/delivery.sh` (existing `BOOTSTRAP_PAUSE` verifier mechanism), not left to memory.
  6. A defined readiness proof (below) executed before an item is marked `ready`.
### Readiness proof (defines "verified end to end")

An item may be marked `ready` only when all of the following pass, in order; any failure keeps it `pending` (and every dependent waiting), with the failing check reported:

1. Contract audit has no unresolved risk (S023-03).
2. Routing file loads: `routing.py` `load_config_file` accepts it (run inside the container so the installed runner is the validator).
3. Isolation: container is up with the `:ro` mounts (`delivery.sh`, `.git/config`, `.git/hooks`, masked `.env.local`), non-root, no Docker socket; `.env.local` ignored, untracked and absent from integration history.
4. Quality gate command from project context exits 0 (for this repository `python3 .autopilot/check.py`, which checks links and command coverage only, plus `python3 .autopilot/test_delivery.py` for runner behavior).
5. Each configured CLI passes the existing probe (subscription login, parser, quota, unattended edit and commit in a disposable clone; HEAD changed) and re-verifies after container recreation.
6. Delivery path: the host dry run `sh "$SDD_SKILL/scripts/host-deliver.sh" --check <ID>[:deps]`, which runs bootstrap import, `check_delivery`, fetch, and the container `--check`. **Authorization first**: `check_delivery` in the project's `delivery.sh` may create the integration branch from the base branch and push it. Before running `--check`, refine reads `delivery.sh` `check_delivery` and the Definition of Done "Autopilot may do alone"; if it creates or pushes a branch that is not already authorized, refine asks the owner for that exact action; with no authorization the dry run is not executed and the item stays `pending`. If the integration branch already exists locally and on `origin`, `check_delivery` performs only a fetch and needs no push grant.

Failure of any of 1–6, an unreachable host bridge for a configured offline node, or a refused authorization keeps the item `pending`.

- **Out:** Changes to `autopilot.md`, runner/delivery scripts, other commands, the backlog format, mapped-legacy logic, the compose recipe, CLI probing steps (kept as-is), and any new script or check.

## Acceptance criteria

- `refine.md` states each of the five points above explicitly and unambiguously.
- Existing refine behavior not named above (legacy mapping, compose recipe, CLI probes, Definition of Done, routing) is preserved.
- `python3 .autopilot/check.py` exits 0; README and docs descriptions of `refine` stay consistent with the new text.

## Constraints

Markdown-only; skill stays project-agnostic; English artifacts; keep the text compact (item 011 favors lighter skill text), reorganizing rather than appending where possible.

## Architecture and approach

Edit `refine.md` only, in two independently deliverable parts: (A) reorder into shared contract audit → shared isolation/gate/CLI/routing → per-item loop (recommend with alternatives → decide → POC if needed → readiness proof → mark), including the readiness proof; (B) the Git-authorization and codified-checkpoint policy.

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

- **S023-01** — `refine` first runs the shared contract audit, then the shared isolation/gate/CLI/routing steps, then processes selected items sequentially, one at a time in depth; it never produces a batched summary approval list.
- **S023-02** — Every unresolved point is presented with a concrete recommendation and selectable alternatives (interactive choice prompt when the host supports it).
- **S023-03** — Before any step that generates or validates `.autopilot/` files, refine audits the contracts in the governing installed runner sources listed above (installed skill authoritative for first-time setup); no item is `ready` with an unresolved risk.
- **S023-04** — Remaining technical uncertainty leads to research and a proposed bounded POC (existing authorization rules); the item stays `pending` until gaps close and the environment is verified end to end.
- **S023-05** — Refine never hands manual Git commands or manual bootstrap/transition reminders to the owner: it runs Git operations directly under existing grants, asks for and records any missing authorization before running, and codifies any mid-run pause or bootstrap checkpoint in `.autopilot/delivery.sh`.
- **S023-07** — The readiness proof above is stated in `refine.md`; `--check` runs only after its `check_delivery` side effects are authorized; any failed check keeps the item `pending`.
- **S023-06** — Unnamed refine behavior is preserved; README and `docs/index.html` descriptions remain accurate.

## Contracts, data, and security

Documentation-only. No secrets introduced; the existing rule that production credentials stay on the host is retained.

## Acceptance and verification criteria

- **Success:** given the edited `refine.md`, when read, then S023-01..05 and S023-07 are each stated explicitly. Test: manual requirement-by-requirement read and diff review.
- **Failure/boundary:** given legacy-mapping, compose, CLI-probe and Definition of Done sections, when diffed, then they are unchanged except for reordering needed by the loop. Test: diff review.
- **Integration/compatibility:** README/docs `refine` rows and links still consistent. Test: `python3 .autopilot/check.py` exits 0.

**Applicable gate:** `python3 .autopilot/check.py` plus manual consistency and diff review (`guidelines/quality.md`, `.sdd-lite/implementation.md`).

## Decisions and history

- 2026-12-19 — Revision after approver feedback: contract audit moved before isolation/routing steps (restoring the backlog order); installed-skill sources made authoritative for first-time setup; readiness proof and `--check` authorization defined; Git grants preserved and missing ones requested; Git policy split from readiness rewrite.
- 2026-12-19 — Edit `refine.md` only (README/docs only if inaccurate); no script changes. Reason: simplest solution meeting the backlog decisions.
