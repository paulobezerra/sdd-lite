# PLAN — Unify feature and spec

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-18 · **Status:** proposed

## Delivery strategy

Retire the feature command and dispatch together. Settle migration, intake and manual gates before switching unattended approval and delivery. Verify direct local, per-item host and end-of-run host finalization independently. The v1 runner keeps its layout through the 021 pause. The separate approver reviews all three proposed artifacts before Code.

## Tasks

- **T021-01 — Unify spec intake and retire feature dispatch.**
  - **Requirements:** S021-01, S021-02, S021-08.
  - **Precondition:** approved artifacts.
  - **Scope:** Combine product intake and technical contract in spec. Delete the feature command and template and remove all links to them in the same change.
  - **Write paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/commands/feature.md`, `skills/sdd-lite/templates/spec.md`, `skills/sdd-lite/templates/feature.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/agents/openai.yaml`.
  - **Acceptance:** A new item yields one proposed spec and a spec branch. Ambiguous intake stops. Dispatch and link gates pass immediately after deletion.
  - **TDD/characterization:** Trace free-text and backlog intake and inspect links after deletion.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** None.

- **T021-02 — Make Init migration recoverable.**
  - **Requirements:** S021-03, S021-04, S021-05.
  - **Precondition:** unified layout.
  - **Scope:** Move the root and nested folder with a resumable marker. Retarget affected custom backlog symlinks and update active paths while preserving artifact bytes and preferences.
  - **Write paths:** `skills/sdd-lite/commands/init.md`, `skills/sdd-lite/templates/project-context.md`.
  - **Acceptance:** Retry completes partial migration and preserves historical bytes, a custom in-project symlink and the manual PR setting.
  - **TDD/characterization:** Interrupt after each move, config write and retarget. Retry twice and check collisions and fresh init.
  - **Gate:** manual fixture and consistency review.
  - **Dependencies:** T021-01.

- **T021-03 — Restart unfinished legacy backlog work.**
  - **Requirements:** S021-02, S021-05, S021-07.
  - **Precondition:** migration contract.
  - **Scope:** Implement spec intake for a fresh ID and committed one-to-one replacement mapping. Resolve the replacement folder and branch while keeping selection, markers and dependencies on the original backlog item.
  - **Write paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/templates/spec.md`, `skills/sdd-lite/templates/project-context.md`, `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A restarted item earns fresh approval and its verified delivery satisfies the original ID and dependents. Invalid mappings stop before branch work.
  - **TDD/characterization:** Trace legacy intake and test distinct IDs, unchanged old entries, invalid mappings and dependent selection.
  - **Gate:** `python3 .autopilot/check.py`, `python3 .autopilot/test_delivery.py` and diff review.
  - **Dependencies:** T021-02.

- **T021-04 — Reject legacy layouts in manual commands.**
  - **Requirements:** S021-04.
  - **Precondition:** marker defined.
  - **Scope:** Apply the migration guard at every non-Init command before writes, branching or setup.
  - **Write paths:** `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/commands/bug.md`, `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/guidelines/workflow.md`.
  - **Acceptance:** Legacy-only and marked checkouts receive Init guidance consistently.
  - **TDD/characterization:** Walk both states through all commands and verify no branch or setup step precedes the guard.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-02.

- **T021-05 — Reject legacy layouts at direct runner entry.**
  - **Requirements:** S021-04, S021-07.
  - **Precondition:** marker defined.
  - **Scope:** Apply the guard at Python and host entry before config loading, locks, hooks and Git. Use a migrated fixture for the non-guard runner cases.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Neither direct invocation nor check or helper modes can reach setup on legacy-only or incomplete checkouts.
  - **TDD/characterization:** Spy on config reads, locks, hook source and execution, fetch and branch actions, including a host check that would otherwise push.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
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
  - **Precondition:** migration and replacement mapping.
  - **Scope:** Use spec and spec created in active backlog, Init defaults and backlog templates. Preserve existing item records verbatim.
  - **Write paths:** `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/commands/init.md`, `skills/sdd-lite/templates/backlog.md`.
  - **Acceptance:** Migrated backlogs, including custom links, keep history and direct new intake to spec.
  - **TDD/characterization:** Compare original entries and follow intake through a migrated custom link.
  - **Gate:** manual fixture and consistency review.
  - **Dependencies:** T021-02, T021-03.

- **T021-11 — Update refinement for spec intake.**
  - **Requirements:** S021-03, S021-05.
  - **Precondition:** new backlog contract.
  - **Scope:** Align Refine vocabulary, dependency readiness, POC paths and template links with unified intake. Preserve supported delivery settings.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/guidelines/poc.md`, `skills/sdd-lite/templates/poc.md`.
  - **Acceptance:** Refine prepares ready specs, respects replacement IDs and keeps local/PR settings.
  - **TDD/characterization:** Trace legacy preferences and dependency readiness.
  - **Gate:** `python3 .autopilot/check.py` and manual consistency review.
  - **Dependencies:** T021-10.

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
  - **Scope:** Update authoring prompts, independent approval and immutable snapshots to cover only Spec and Plan. Preserve task verification.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** The author leaves both proposed. Only independent approval enables Code, and changed snapshots block it.
  - **TDD/characterization:** Adapt fake-agent fixtures to assert input files, stages and unchanged snapshots.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-03, T021-05, T021-07.

- **T021-14 — Resolve unified delivery state on resume.**
  - **Requirements:** S021-05, S021-07.
  - **Precondition:** replacement mapping and joint approval.
  - **Scope:** Use unified branch and folder resolution in ready/delivered helpers, checkpoint and resume. Persist and reuse original item and dependency arguments before execution.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A changing backlog retains the original selection, and mismatched branches or a conflicting request block.
  - **TDD/characterization:** Resume after ready selection changes and cover marker/branch mismatch and conflicting explicit requests.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-13.

- **T021-15 — Suppress unattended item drafts while supplying legacy hook inputs.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** unified unattended Review.
  - **Scope:** Render summaries from committed Review before the host hook. Supply the stock PR hook and project conventional v1 paths for installed hooks for the call only. Preserve hook arguments and publication authority.
  - **Write paths:** `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Legacy PR hooks get both old file inputs with no persistent per-item draft. User files and manual preference are preserved.
  - **TDD/characterization:** Test old-path hooks, stock summary input, interruption cleanup and a projection collision.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-08, T021-12, T021-14.

- **T021-16 — Resolve the release name and enforce branch agreement.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** unified runner entry.
  - **Scope:** Derive the draft slug from integration_branch and validate JSON and host agreement before delivery checks or hooks.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Existing release/v2.0 configuration yields release-v2.0. Invalid names or disagreeing branches cannot direct delivery.
  - **TDD/characterization:** Exercise legacy config, normalization, and mismatch with a hook/fetch spy.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-05, T021-14.

- **T021-17 — Write and manage an owned draft for direct local runs.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** release name defined.
  - **Scope:** Use private markers and reviewed commits for direct local success. Implement shared draft rendering, ownership checks, parking, restoration and replacement against the recorded hash.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/templates/pr.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Direct local success writes an untracked draft without public integration updates. Same-run retry and later success preserve edited or unrelated files and can reuse an unchanged draft path.
  - **TDD/characterization:** Test failure and restoration, same-run and second-run replacement, dirty-tree rejection and interruption around replacement.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-16.

- **T021-18 — Finalize after verified per-item host delivery.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** shared draft writer and compatible hook inputs.
  - **Scope:** Record per-item host proof after delivery and verification and finalize only when every requested item has verified evidence.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** Merge and squash evidence distinguish reviewed and integration commits. Item, host delivery or verification failure suppresses finalization.
  - **TDD/characterization:** Exercise merge, squash, no integration update and failure in both hooks, with prior draft preserved.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-15, T021-17.

- **T021-19 — Finalize after verified end-of-run host delivery.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** shared draft writer and compatible hook inputs.
  - **Scope:** Keep batch and partial hook behavior. Require full-batch proof to finalize, treating private markers as readiness. Record optional verification and legacy PR branch evidence.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A full batch, including a legacy PR targeting an unchanged integration branch, produces one draft. A partial batch or failed host hook does not.
  - **TDD/characterization:** Exercise partial retry, failed deliver and verify hooks and successful PR with legacy read paths.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-15, T021-17.

- **T021-20 — Recover interrupted host delivery safely.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** both host completion modes.
  - **Scope:** Journal exact hook intent and results. Recover a missing receipt from matching read-only proof or block with the pending phase and no duplicate publication.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A hook already proved complete is not replayed, and an ambiguous interrupted hook blocks. Resume keeps the original requested items even after ready selection changes.
  - **TDD/characterization:** Interrupt after hook side effect and before the receipt, with and without exact proof, for both host paces.
  - **Gate:** `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T021-18, T021-19.

- **T021-21 — Import the v1 bootstrap checkpoint and preserve pauses.**
  - **Requirements:** S021-06, S021-07.
  - **Precondition:** resume evidence contract.
  - **Scope:** Validate the v1 021 marker, hook log and Review against private and public history, and require the migrated release commit. Capture later bootstrap pauses under v2.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.
  - **Acceptance:** With the real v1 evidence shape and a migration fixture commit and push, 021 is skipped and 022 runs. Missing proof or a pre-Init resume stops. A later verified pause leaves no new draft.
  - **TDD/characterization:** Seed v1 evidence with an integration-tip marker distinct from the reviewed head and no v2 receipt. Simulate stale evidence and the 022 pause.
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
  - **Dependencies:** T021-09, T021-11, T021-12, T021-19.

- **T021-23 — Document the release bootstrap handoff.**
  - **Requirements:** S021-07, S021-08.
  - **Precondition:** bootstrap validation and public docs.
  - **Scope:** Document the verified 021 pause, selecting v2, running Init and the existing migration commit and push before 022. Keep this repository’s legacy tree and item 020 in place on the 021 branch.
  - **Write paths:** `skills/sdd-lite/commands/autopilot.md`, `README.md`.
  - **Acceptance:** Handoff matches the tested v1→v2 transition and 021 remains compatible with v1.
  - **TDD/characterization:** Compare documentation to the bootstrap fixture and inspect the worktree layout.
  - **Gate:** `python3 .autopilot/check.py`, `python3 .autopilot/test_delivery.py` and diff review.
  - **Dependencies:** T021-21, T021-22.

## Execution waves

- **Wave 1:** T021-01.
- **Wave 2:** T021-02.
- **Wave 3:** T021-03.
- **Wave 4:** T021-04.
- **Wave 5:** T021-05.
- **Wave 6:** T021-06.
- **Wave 7:** T021-07.
- **Wave 8:** T021-08.
- **Wave 9:** T021-09.
- **Wave 10:** T021-10.
- **Wave 11:** T021-11.
- **Wave 12:** T021-12.
- **Wave 13:** T021-13.
- **Wave 14:** T021-14.
- **Wave 15:** T021-15.
- **Wave 16:** T021-16.
- **Wave 17:** T021-17.
- **Wave 18:** T021-18.
- **Wave 19:** T021-19.
- **Wave 20:** T021-20.
- **Wave 21:** T021-21.
- **Wave 22:** T021-22.
- **Wave 23:** T021-23.

## Risks and final verification

Run both repository checks after integration. Inspect the v1 handoff fixture and confirm the new runner never counts private readiness as host completion. Compare migrated artifact bytes, verify custom backlog links and original-item dependency resolution, and confirm later runs can reuse an untouched draft without hiding user changes. The 021 branch itself retains the legacy layout. These drafting artifacts record planned checks.
