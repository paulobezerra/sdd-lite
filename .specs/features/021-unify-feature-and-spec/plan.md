# PLAN — Unify feature and spec

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-18 · **Status:** approved

## Delivery strategy

Retire the feature command and dispatch together. Settle migration, intake and manual gates before switching unattended approval and delivery. Verify direct local, per-item host and end-of-run host finalization independently. The v1 runner keeps its layout through the 021 pause. The separate approver reviews all three proposed artifacts before Code. Guard tests run in isolation until unified fake-agent and ordinary runner paths land; the full suite then runs. Sequence the independent restart, readiness, POC, hook, naming and branch agreement tasks before their consumers.

## Tasks

- **T021-01 — Unify spec intake and retire feature dispatch.**
  - **Requirements:** S021-01, S021-02, S021-08.
  - **Precondition:** approved artifacts.
  - **Scope:** Combine product intake and technical contract in spec, including the shared technical-decision guidance. Delete the feature command and template and remove all links to them in the same change.
  - **Write paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/commands/feature.md`, `skills/sdd-lite/templates/spec.md`, `skills/sdd-lite/templates/feature.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/agents/openai.yaml`, `skills/sdd-lite/guidelines/specification.md`.
  - **Acceptance:** A new item yields one proposed spec and a spec branch. New intake and retries leave the backlog intact. Ambiguous intake stops. Dispatch and link gates pass after deletion.
  - **TDD/characterization:** Trace free-text and backlog intake and inspect links after deletion.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** None.

- **T021-02 — Make Init migration recoverable.**
  - **Requirements:** S021-03, S021-04, S021-05.
  - **Precondition:** unified layout.
  - **Scope:** Move both roots with resumable marker; retarget configured symlink chains inside or outside the legacy root, update active paths and atomically revise only live backlog command instructions and status legend.
  - **Write paths:** `skills/sdd-lite/commands/init.md`, `skills/sdd-lite/templates/project-context.md`.
  - **Acceptance:** Retries preserve historical item entries including 020 and historical artifacts; the live backlog uses `spec` and `spec created`; both inside-root and outside-root symlinks resolve after migration.
  - **TDD/characterization:** Interrupt after each move, retarget, backlog replacement and config write; test `.specs/backlog.md -> features/backlog.md`, collisions and repeated Init.
  - **Gate:** manual migration fixtures and consistency review.
  - **Dependencies:** T021-01.

- **T021-03 — Restart a legacy backlog item and register its replacement.**
  - **Requirements:** S021-02, S021-05.
  - **Precondition:** migration contract.
  - **Scope:** From the migrated checkout, read matching historical folders and committed retained branch artifacts. Commit a proposed spec on the replacement branch and register its pinned seed and pending readiness in a separate integration context commit.
  - **Write paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/templates/spec.md`, `skills/sdd-lite/templates/project-context.md`.
  - **Acceptance:** A branch-only legacy item still marked `ready` gets a new proposed spec and a registered seed. A retry registers a matching seed once. Conflicts stop and historical records and both source branches are preserved.
  - **TDD/characterization:** Trace exact refs, explicit backlog backlinks, ambiguous matches and an interruption between the seed and registration commits.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-02.

- **T021-04 — Reject legacy layouts in manual commands.**
  - **Requirements:** S021-04.
  - **Precondition:** marker defined.
  - **Scope:** Apply the migration guard at every non-Init command before writes, branching or setup.
  - **Write paths:** `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/commands/bug.md`, `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/guidelines/workflow.md`.
  - **Acceptance:** Legacy-only, marked and unmarked dual-root checkouts stop before side effects with Init or collision-recovery guidance.
  - **TDD/characterization:** Walk both states through all commands and verify no branch or setup step precedes the guard.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-02.

- **T021-05 — Guard direct runner entry.**
  - **Requirements:** S021-04, S021-07.
  - **Precondition:** marker defined.
  - **Scope:** Guard Python and host entry before config, locks, hooks and Git; add isolated guard fixtures that do not execute the old fake agent.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Legacy-only, marked and unmarked dual-root invocations and helper modes stop before side effects.
  - **TDD/characterization:** Run focused guard cases with spies for config, hooks, locks and fetch; defer the complete suite until unified fixtures and ordinary paths land in T021-14.
  - **Gate:** focused guard tests only; full runner suite in T021-14.
  - **Dependencies:** T021-02.

- **T021-06 — Plan from one approved spec.**
  - **Requirements:** S021-01, S021-05.
  - **Precondition:** unified spec.
  - **Scope:** Update Plan, its template and staging rules to require one approved ready spec and preserve its bytes.
  - **Write paths:** `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/templates/plan.md`, `skills/sdd-lite/guidelines/workflow.md`.
  - **Acceptance:** One valid spec enables task planning. An unapproved or unready spec blocks manual Plan.
  - **TDD/characterization:** Trace manual proposed and approved examples and joint draft exception.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-01, T021-04.

- **T021-07 — Code from the unified plan.**
  - **Requirements:** S021-05, S021-08.
  - **Precondition:** unified Plan.
  - **Scope:** Update Code, execution guidance and the implementation template to use the unified spec as contract. Preserve approval checks, task dependencies and immutable input files.
  - **Write paths:** `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/templates/execution.md`, `skills/sdd-lite/templates/implementation.md`, `skills/sdd-lite/guidelines/quality.md`, `skills/sdd-lite/guidelines/workflow.md`.
  - **Acceptance:** Approved unified artifacts allow Code and blocked prerequisites stop it. The implementation template names the unified spec.
  - **TDD/characterization:** Walk approved and unapproved task scenarios and inspect the shipped template.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-06.

- **T021-08 — Review unified specs.**
  - **Requirements:** S021-05, S021-08.
  - **Precondition:** unified Code output.
  - **Scope:** Resolve current Review inputs and audit evidence using new spec paths across Review and its template.
  - **Write paths:** `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/templates/review.md`, `skills/sdd-lite/guidelines/review.md`.
  - **Acceptance:** Review audits against the unified contract and preserves approved inputs.
  - **TDD/characterization:** Trace complete and correction cases.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-07.

- **T021-09 — Preserve the separate bug flow.**
  - **Requirements:** S021-02, S021-03, S021-05.
  - **Precondition:** unified intake.
  - **Scope:** Update Bug path and template and align its Plan/Code/Review references with its short flow and fix branch.
  - **Write paths:** `skills/sdd-lite/commands/bug.md`, `skills/sdd-lite/templates/bug.md`, `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/review.md`.
  - **Acceptance:** A pinpoint bug uses the new folder and fix branch. A contract change is sent to spec intake.
  - **TDD/characterization:** Trace both cases through Bug.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-08.

- **T021-10 — Update backlog intake and status wording.**
  - **Requirements:** S021-02, S021-05.
  - **Precondition:** migration contract.
  - **Scope:** Update Backlog and its template to document `spec` and the `spec created` label. Keep existing intake status writes unchanged and preserve historical entries.
  - **Write paths:** `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/templates/backlog.md`.
  - **Acceptance:** Live instructions and the legend use the new wording. Intake, unattended authoring and retries leave current statuses untouched, and historical entries including 020 stay intact.
  - **TDD/characterization:** Trace a new entry and compare migrated item entries.
  - **Gate:** manual fixture and consistency review.
  - **Dependencies:** T021-02.

- **T021-11 — Refine mapped replacement readiness.**
  - **Requirements:** S021-03, S021-05.
  - **Precondition:** new backlog and replacement contracts.
  - **Scope:** Accept mapped legacy originals in Refine whether the historical status is `ready` or `feature created`. Apply normal checks and commit the ready overlay on integration.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`.
  - **Acceptance:** Refine recognizes both historical statuses and blocks unfinished unmapped or invalid work while ordinary untouched items follow existing rules.
  - **TDD/characterization:** Trace pending, ready, invalid mapping and existing local/PR preferences.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-03, T021-10.

- **T021-12 — Honor the manual PR draft preference.**
  - **Requirements:** S021-05, S021-06.
  - **Precondition:** unified Review.
  - **Scope:** Retain optional manual PR drafts and read the unchanged preference from migrated context.
  - **Write paths:** `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/templates/pr.md`, `skills/sdd-lite/guidelines/review.md`.
  - **Acceptance:** Enabled manual preference yields a spec draft and disabled preference does not.
  - **TDD/characterization:** Exercise both migrated preferences.
  - **Gate:** manual fixture and consistency review.
  - **Dependencies:** T021-02, T021-08.

- **T021-13 — Draft and jointly approve unified unattended artifacts.**
  - **Requirements:** S021-05, S021-07.
  - **Precondition:** unified Plan and Code contracts.
  - **Scope:** Update author prompts, independent approval, snapshots and fake-agent fixture to use Spec and Plan under new paths.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Author leaves both artifacts proposed; only independent approval enables Code; fake author never creates the legacy root.
  - **TDD/characterization:** Focused fake-author and approval cases, including changed snapshot rejection.
  - **Gate:** focused author/approval tests; full runner suite in T021-14.
  - **Dependencies:** T021-03, T021-05, T021-07.

- **T021-14 — Cut over ordinary unified runner paths.**
  - **Requirements:** S021-05, S021-07.
  - **Precondition:** unified author and fixture.
  - **Scope:** Update ordinary branch, folder, checkpoint and existing resume resolution to unified paths without changing request selection or resume policy.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Migrated fixtures run the ordinary runner without recreating `.specs/`; existing explicit requests and resume behavior remain available.
  - **TDD/characterization:** Run complete runner suite including guarded repeat invocation and normal resume.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-13.

- **T021-15 — Suppress unattended per-spec PR drafts.**
  - **Requirements:** S021-06.
  - **Precondition:** unified Review.
  - **Scope:** Have unattended Review commit its summary in Review without creating per-spec `pr.md`; retain manual preference.
  - **Write paths:** `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/guidelines/review.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Unattended Review provides a committed summary and no persistent per-spec draft; manual enabled and disabled settings still work.
  - **TDD/characterization:** Exercise unattended and both manual preferences.
  - **Gate:** focused Review fixtures and `python3 .autopilot/check.py`.
  - **Dependencies:** T021-08, T021-12.

- **T021-16 — Derive the release draft name.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** unified runner entry.
  - **Scope:** Validate and normalize JSON `integration_branch` to the draft slug in a shared naming routine.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_delivery.py`.
  - **Acceptance:** `release/v2.0` yields `release-v2.0` and invalid or empty normalized names fail.
  - **TDD/characterization:** Exercise normalization, invalid branch names and slug length.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-14.

- **T021-17 — Render the first successful direct local draft.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** release name defined.
  - **Scope:** Render one untracked consolidated draft from reviewed commits and private delivery evidence after successful direct local completion, refusing an existing destination.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/templates/pr.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A successful local run creates the correct draft without touching public integration; failure or a destination collision does not overwrite anything.
  - **TDD/characterization:** Test first success, missing evidence, failed item and existing destination.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-16.

- **T021-18 — Finalize after verified per-item host delivery.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** shared draft writer, ownership and hook inputs.
  - **Scope:** Record successful hooks against the exact item, branch and reviewed head. Include a verified integration SHA only from existing verifier evidence bound to that invocation.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A successful exit-only verifier permits finalization with the reviewed head and hook outcome. A later fetch or private marker supplies no verified integration SHA. Hook failure suppresses finalization.
  - **TDD/characterization:** Exercise merge and squash with and without verifier-bound SHA evidence, advancement between verification and fetch, unchanged integration and failed hooks.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-26, T021-30, T021-31.

- **T021-19 — Finalize after verified end-of-run host delivery.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** shared draft writer, ownership and hook inputs.
  - **Scope:** Keep batch, partial hook and resume behavior; finalize only with full requested-batch host proof, treating private markers as readiness.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Full verified batch including legacy PR produces one draft; partial or failed hook does not.
  - **TDD/characterization:** Exercise partial retry, delivery and verification failures and legacy PR.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-24, T021-26, T021-30, T021-31.

- **T021-20 — Use existing evidence when rendering resumed drafts.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** host completion paths.
  - **Scope:** Collect only reviewed commits and existing per-item delivery evidence needed for the current draft, without adding a request manifest, limiting explicit requests or changing interrupted-hook behavior.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Resumed draft includes verifiable requested items once; missing evidence suppresses the draft without changing existing delivery or resume behavior.
  - **TDD/characterization:** Test an existing resume with available and unavailable proof and different explicit requests.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-18, T021-19.

- **T021-21 — Import the v1 bootstrap checkpoint before selection.**
  - **Requirements:** S021-07.
  - **Precondition:** existing v1 proof and migrated release checkout.
  - **Scope:** Provide a shared bootstrap validation/import routine; have normal Autopilot preflight invoke it before backlog selection and dependencies and direct entry use the same proof; do not require a v2 manifest.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Real v1 proof and committed migration let normal and direct paths skip 021 and select 022; missing or contradictory proof and pre-Init resume stop with guidance.
  - **TDD/characterization:** Seed actual v1 marker, hook log, Review and private/public history with a marker distinct from reviewed head; exercise both entry paths.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-20.

- **T021-22 — Align public workflow documentation.**
  - **Requirements:** S021-01, S021-03, S021-08.
  - **Precondition:** unified paths and commands.
  - **Scope:** Update README and site for spec intake, paths, migration and draft behavior. Audit shipped labels and links.
  - **Write paths:** `README.md`, `docs/index.html`.
  - **Acceptance:** Published directions describe the same command set and paths as the skill.
  - **TDD/characterization:** Check examples, links and retired stage references.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-09, T021-11, T021-12, T021-19, T021-28, T021-29.

- **T021-23 — Document the release bootstrap handoff.**
  - **Requirements:** S021-07, S021-08.
  - **Precondition:** bootstrap validation, later pauses and public docs.
  - **Scope:** Document verified 021 pause, selecting v2, running Init and the existing migration commit and push before 022; keep this repository legacy tree and item 020 on the 021 branch.
  - **Write paths:** `skills/sdd-lite/commands/autopilot.md`, `README.md`.
  - **Acceptance:** Handoff matches tested v1-to-v2 transition and 021 remains compatible with v1.
  - **TDD/characterization:** Compare documentation to bootstrap fixtures and inspect worktree layout.
  - **Gate:** `python3 .autopilot/check.py`, `python3 .autopilot/test_delivery.py` and diff review.
  - **Dependencies:** T021-21, T021-22, T021-27.

- **T021-24 — Resolve mapped replacements in unattended delivery.**
  - **Requirements:** S021-05, S021-07.
  - **Precondition:** mapped intake, Refine overlay and unified runner paths.
  - **Scope:** Classify retained legacy work for explicit and automatic selection, apply the integration overlay and claim only a matching clean pinned replacement seed. Start fresh independent approval and keep v2 checkpoints distinct from legacy files. Resolve artifacts by replacement and dependencies, hooks and delivery by original ID.
  - **Write paths:** `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** An unlinked branch-only `ready` original blocks while an untouched `ready` item proceeds normally. A registered seed is adopted and freshly approved, and changed or unregistered heads and legacy checkpoint reuse are rejected. Batch dependents may build on private readiness, with original-ID host delivery recorded only after proof.
  - **TDD/characterization:** Exercise both legacy statuses, pending or missing mapping, matching seed and retry, altered head, old original-ID checkpoint, and per-item and batch dependency transitions.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-11, T021-14.

- **T021-25 — Provide the generated hook summary interface.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** committed unattended Review summary and unified runner paths.
  - **Scope:** Expose immutable summary input from committed Review under `SDD_LITE_DELIVERY_SUMMARY` for the exact hook batch, and update the generated PR hook to use it.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A generated hook reads the exact ordered committed Review summary through the exported absolute path and uses the existing publication contract.
  - **TDD/characterization:** Test summary contents, lifetime and hook argument compatibility.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-14, T021-15.

- **T021-26 — Preserve and reuse owned release drafts.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** first local draft renderer.
  - **Scope:** Add hash-bound ownership receipt and safe parking, restoration and replacement; restore after successful standalone `--check` as well as failure, pause and restart.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** An untouched draft is restored after `--check` and can be replaced on a later successful run; edited, tracked and colliding files are preserved and reported.
  - **TDD/characterization:** Exercise successful check, failure, interruption around replacement, mode switch and edited draft.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-17.

- **T021-27 — Preserve later bootstrap pauses.**
  - **Requirements:** S021-07.
  - **Precondition:** v1 import and hook compatibility.
  - **Scope:** Capture a later verified mark and bootstrap pause from the v2 host wrapper, including a verifier that exits from inside the hook; persist the verified item and stop before draft finalization.
  - **Write paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** The real 022-style verifier marks once, leaves no projections, reports the pause and resumes with the verified item; no draft is finalized at the pause.
  - **TDD/characterization:** Run a verifier calling `run_deliver --mark-delivered` and `exit 0`; test interrupted and collision cleanup.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-21, T021-31.

- **T021-28 — Restart a standalone legacy feature.**
  - **Requirements:** S021-02, S021-05.
  - **Precondition:** legacy source discovery.
  - **Scope:** Allow explicit standalone legacy IDs to seed a new proposed spec carrying a source commit and folder backlink.
  - **Write paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/templates/spec.md`.
  - **Acceptance:** A retained branch without a backlog entry restarts from a migrated checkout and remains a manual spec with no backlog mapping.
  - **TDD/characterization:** Trace a standalone branch and an ambiguous ID.
  - **Gate:** manual intake fixtures and `python3 .autopilot/check.py`.
  - **Dependencies:** T021-03.

- **T021-29 — Move Refine POC paths to the unified layout.**
  - **Requirements:** S021-03, S021-08.
  - **Precondition:** unified layout.
  - **Scope:** Align Refine, the POC guideline and its template with the configured backlog location and new default root.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/guidelines/poc.md`, `skills/sdd-lite/templates/poc.md`.
  - **Acceptance:** Refine locates and records POCs under the new default or preserved custom backlog location.
  - **TDD/characterization:** Trace default and custom backlog paths.
  - **Gate:** manual path review and `python3 .autopilot/check.py`.
  - **Dependencies:** T021-02.

- **T021-30 — Enforce host integration branch agreement.**
  - **Requirements:** S021-07.
  - **Precondition:** shared integration branch validation.
  - **Scope:** Require the declared hook branch to match JSON before hook calls, fetch, container startup or preparation of private refs.
  - **Write paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Mismatched host configuration stops before delivery side effects and matching declarations proceed.
  - **TDD/characterization:** Use hook, fetch and container spies for mismatch and match.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-16.

- **T021-31 — Project legacy inputs for installed hooks.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** generated summary and committed unattended Review.
  - **Scope:** Project legacy Review and PR paths for installed hooks. Hold a single canonical checkout lock across projection use, helper suspension and recovery, including when host log directories differ. Handle verifier exit, collisions and stale-lock diagnostics.
  - **Write paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Legacy hooks read both inputs and their guarded helper runs without projections present. A concurrent contender preserves live inputs. An interrupted run reports the stale lock and cleans only owned unchanged projections after operator-confirmed unlock.
  - **TDD/characterization:** Exercise helper return, verifier exit, overlapping host invocations with different log directories, stale lock retry and edited or unrelated paths.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-25.

## Execution waves

- **Wave 1:** T021-01.
- **Wave 2:** T021-02.
- **Wave 3:** T021-03.
- **Wave 4:** T021-28.
- **Wave 5:** T021-04.
- **Wave 6:** T021-05.
- **Wave 7:** T021-06.
- **Wave 8:** T021-07.
- **Wave 9:** T021-08.
- **Wave 10:** T021-09.
- **Wave 11:** T021-10.
- **Wave 12:** T021-11.
- **Wave 13:** T021-29.
- **Wave 14:** T021-12.
- **Wave 15:** T021-13.
- **Wave 16:** T021-14.
- **Wave 17:** T021-24.
- **Wave 18:** T021-15.
- **Wave 19:** T021-25.
- **Wave 20:** T021-31.
- **Wave 21:** T021-16.
- **Wave 22:** T021-30.
- **Wave 23:** T021-17.
- **Wave 24:** T021-26.
- **Wave 25:** T021-18.
- **Wave 26:** T021-19.
- **Wave 27:** T021-20.
- **Wave 28:** T021-21.
- **Wave 29:** T021-27.
- **Wave 30:** T021-22.
- **Wave 31:** T021-23.

## Risks and final verification

Run both repository checks after integration. Inspect the v1 handoff fixture and confirm the new runner never counts private readiness as host completion. Compare migrated artifact bytes, verify custom backlog links and original-item dependency resolution, and confirm later runs can reuse an untouched draft without hiding user changes and successful standalone checks restore it. Check original and replacement IDs across readiness, batch dependency and host proof boundaries. Preserve existing delivery and resume policy. The 021 branch itself retains the legacy layout. These drafting artifacts record planned checks.
