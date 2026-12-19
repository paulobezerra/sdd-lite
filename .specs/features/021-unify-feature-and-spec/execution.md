# Code execution record — 021-unify-feature-and-spec

## T021-23 — Document the release bootstrap handoff (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-07, S021-08; T021-23
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 9f4484e
- **Changed paths:** `skills/sdd-lite/commands/autopilot.md`, `README.md`
- **Checks and results:** `python3 .autopilot/check.py` passed (`OK: 16 files, 9 commands`); `git diff --check` passed; `python3 .autopilot/test_delivery.py` passed (`Ran 37 tests in 243.649s`, `OK`).
- **Decisions:** None
- **Task review:** skipped (agent=none, single-task run)
- **Upstream deficiency:** None
- **Limits:** None
- **Remaining work / next step:** None.

## T021-14 — Cut over ordinary unified runner paths (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-05, S021-07; T021-14
- **Status:** PENDING
- **Agent:** worker
- **Commit:** none
- **Changed paths:** none
- **Checks and results:** not yet run
- **Decisions:** None
- **Task review:** pending
- **Upstream deficiency:** None
- **Limits:** Interrupted
- **Remaining work / next step:** Implement and review T021-14.

## T021-13 — Draft and jointly approve unified unattended artifacts (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-05, S021-07; T021-13
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** e94d9db
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py UnifiedAuthorApprovalTests` failed before changes and passed afterward (2 tests): fake author creates only proposed unified artifacts; independent approver excludes author model and changed approved snapshot is rejected. `git diff --check` passed. T021-03, T021-05 and T021-07 recorded SUCCESS.
- **Decisions:** D-15 — Share a snapshot verification helper for Code and post-Review checks. Basis: S021-07 and T021-13. Reason: both boundaries validate the same approved Spec and Plan. Alternatives: duplicate loops.
- **Task review:** orchestrator; passed, zero correction rounds; focused gate rerun and paths reviewed
- **Upstream deficiency:** None
- **Limits:** Ordinary runner paths and the full suite remain deferred to T021-14 as planned.
- **Remaining work / next step:** None.

## T021-12 — Honor the manual PR draft preference (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-05, S021-06; T021-12
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 4337ed8
- **Changed paths:** `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/templates/pr.md`, `skills/sdd-lite/guidelines/review.md`
- **Checks and results:** Manual fixture traced migrated enabled and disabled legacy preference values, draft location and preservation; checked conflicting and unresolved instructions and `git diff --check`. T021-02 and T021-08 recorded SUCCESS.
- **Decisions:** D-14 — Accept both current and legacy manual PR preference labels and stop draft creation on conflicting values. Basis: S021-05 and T021-12. Reason: migration preserves the preference and avoids guessing if duplicate settings disagree. Alternatives: recognizing only the new label.
- **Task review:** orchestrator; passed, zero correction rounds; preference and draft location reviewed
- **Upstream deficiency:** None
- **Limits:** The fixture checks documented behavior; it is not an interactive Review agent invocation.
- **Remaining work / next step:** None.

## T021-29 — Move Refine POC paths to the unified layout (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-03, S021-08; T021-29
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 63bf9aa
- **Changed paths:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/guidelines/poc.md`, `skills/sdd-lite/templates/poc.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Manual path trace mapped default `.sdd-lite/backlog.md` to `.sdd-lite/pocs/` and a custom backlog target to its sibling `pocs/`; checked symlink and safety instructions. T021-02 recorded SUCCESS.
- **Decisions:** D-13 — Resolve the backlog symlink target before selecting its sibling POC directory. Basis: S021-03 and T021-29. Reason: the record stays beside the actual configured backlog while avoiding writes outside the project. Alternatives: using the link parent.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and default/custom path instructions reviewed
- **Upstream deficiency:** None
- **Limits:** Path trace validates instructions, not an end-to-end Refine agent run.
- **Remaining work / next step:** None.

## T021-11 — Refine mapped replacement readiness (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-03, S021-05; T021-11
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 5c2e991
- **Changed paths:** `skills/sdd-lite/commands/refine.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Manual trace covered historical ready/feature created, pending and ready overlays, invalid or missing mappings, verified markers and preserved local/PR preferences. T021-03 and T021-10 recorded SUCCESS.
- **Decisions:** D-12 — Apply existing pending/ready instructions to mapping overlays for migrated originals. Basis: S021-05 and T021-11. Reason: retain the historical entry byte for byte while keeping ordinary readiness checks. Alternatives: rewriting the original status.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and overlay contract reviewed
- **Upstream deficiency:** None
- **Limits:** Manual trace validates documented procedure, not a live agent run.
- **Remaining work / next step:** None.

## T021-10 — Update backlog intake and status wording (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-02, S021-05; T021-10
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 9d81423
- **Changed paths:** `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/templates/backlog.md`
- **Checks and results:** Manual fixture and consistency review traced a new pending entry, Spec intake and the `spec created` legend; compared item 020 bytes before/after live wording replacement and verified intake/retry no-write instructions. `git diff --check` passed. T021-02 recorded SUCCESS.
- **Decisions:** D-11 — State explicitly that the legend does not authorize intake status writes. Basis: S021-02 and T021-10. Reason: preserve current entries and unattended retries. Alternatives: treating the legend as an automatic transition.
- **Task review:** orchestrator; passed, zero correction rounds; wording and no-status-write consistency checks rerun
- **Upstream deficiency:** None
- **Limits:** The fixture exercises representative backlog bytes and instruction consistency, not an interactive agent run.
- **Remaining work / next step:** None.

## T021-09 — Preserve the separate bug flow (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-02, S021-03, S021-05; T021-09
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 6051472
- **Changed paths:** `skills/sdd-lite/commands/bug.md`, `skills/sdd-lite/templates/bug.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Manual trace checked pinpoint bug path and fix branch, contract-change routing to Spec, and existing Code/Review/workflow short-flow references. T021-08 recorded SUCCESS.
- **Decisions:** D-10 — Include the required agent parameter in the Bug command’s Code example. Basis: T021-09 and existing Code parameter contract. Reason: the short-flow example must be actionable. Alternatives: leaving an incomplete invocation.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and paths reviewed
- **Upstream deficiency:** None
- **Limits:** Manual trace checks instructions, not an interactive agent run.
- **Remaining work / next step:** None.

## T021-08 — Review unified specs (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-05, S021-08; T021-08
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 09a3ff5
- **Changed paths:** `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/templates/review.md`, `skills/sdd-lite/guidelines/review.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Manual trace checked unified completed and correction cases, stable findings, gate evidence and preservation of approved inputs. T021-07 recorded SUCCESS.
- **Decisions:** D-09 — Use Spec and Plan links as the Review source pair. Basis: S021-05 and T021-08. Reason: the unified Spec contains the product and technical contract. Alternatives: retaining a retired Feature link.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and paths reviewed
- **Upstream deficiency:** None
- **Limits:** Manual trace validates documented procedure, not an end-to-end agent run.
- **Remaining work / next step:** None.

## T021-07 — Code from the unified plan (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-05, S021-08; T021-07
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 7d98afc
- **Changed paths:** `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/templates/execution.md`, `skills/sdd-lite/templates/implementation.md`, `skills/sdd-lite/guidelines/quality.md`, `skills/sdd-lite/guidelines/workflow.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Manual trace covered approved and unapproved unified artifacts, unverified dependencies, immutable inputs and template naming; T021-06 recorded SUCCESS.
- **Decisions:** D-08 — Require both approved Spec and approved Plan at Code entry. Basis: S021-05 and T021-07. Reason: Code must implement a jointly approved unified contract and plan. Alternatives: checking Plan status alone.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and commit paths reviewed
- **Upstream deficiency:** None
- **Limits:** Manual trace validates documented procedure, not an end-to-end agent run.
- **Remaining work / next step:** None.

## T021-06 — Plan from one approved spec (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-01, S021-05; T021-06
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 5f31b55
- **Changed paths:** `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/templates/plan.md`, `skills/sdd-lite/guidelines/workflow.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Manual consistency trace checked proposed manual, approved unready and approved ready cases, plus proposed Autopilot joint draft and independent approval before Code. T021-01 and T021-04 recorded SUCCESS.
- **Decisions:** D-07 — Repeat the full readiness check even when Spec status is approved. Basis: T021-06 and S021-05. Reason: an approved but unready contract cannot safely drive tasks. Alternatives: trusting status alone.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and contract reviewed
- **Upstream deficiency:** None
- **Limits:** Checks trace written procedures; no end-to-end interactive agent execution.
- **Remaining work / next step:** None.

## T021-05 — Guard direct runner entry (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-04, S021-07; T021-05
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 8620e6c
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:** Before implementation, `python3 .autopilot/test_delivery.py MigrationEntryGuardTests` failed on missing guards; after implementation it passed across three rejected layouts and six entry modes with invalid config and hook, Git and lock spies. `sh -n skills/sdd-lite/scripts/host-deliver.sh`, Python compile and `git diff --check` passed. T021-02 recorded SUCCESS.
- **Decisions:** D-06 — Guard at shell entry and Python module initialization, using lexists semantics for root entries. Basis: S021-04 and T021-05. Reason: helper modes stop before configuration and broken symlinks cannot hide a collision. Alternatives: post-configuration validation.
- **Task review:** orchestrator; passed, zero correction rounds; focused guard gate rerun and commit paths reviewed
- **Upstream deficiency:** None
- **Limits:** The full legacy runner suite is deferred as required by T021-05 until T021-14; the existing v1 runner used for 021 delivery is not modified by this checkout.
- **Remaining work / next step:** None.

## T021-04 — Reject legacy layouts in manual commands (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-04; T021-04
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 31ce64d
- **Changed paths:** `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`, and `skills/sdd-lite/commands/{spec,plan,code,review,bug,backlog,refine,autopilot}.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. A command matrix checked all eight non-Init entry procedures place marker, legacy-only and dual-root guidance before procedure steps; manually traced marker precedence, fresh and new-only cases. T021-02 prerequisite recorded SUCCESS.
- **Decisions:** D-05 — Put the same short guard first in each command as well as central dispatch and shared workflow. Basis: S021-04 and T021-04. Reason: commands remain safe when invoked directly as files. Alternatives: dispatch-only guard.
- **Task review:** orchestrator; passed, zero correction rounds; gate and guard placement checks rerun
- **Upstream deficiency:** None
- **Limits:** Manual command procedures are instructions, not executables; verification checks placement and state coverage, not an agent invocation.
- **Remaining work / next step:** None.

## T021-28 — Restart a standalone legacy feature (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-02, S021-05; T021-28
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** c76978b
- **Changed paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/templates/spec.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Temporary Git fixture traced a committed standalone source retained on a branch and numeric ambiguity; manually traced absent backlog identity, fresh approval and no mapping. T021-03 is recorded SUCCESS and commit 787e6f1 exists.
- **Decisions:** D-04 — Record standalone legacy ID and source ref/commit in the same optional source field used for restarts. Basis: S021-05 and T021-28. Reason: preserves provenance without inventing a backlog identity. Alternatives: a separate standalone-only artifact.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and diff reviewed
- **Upstream deficiency:** None
- **Limits:** The Git fixture exercises source discovery primitives, not an end-to-end agent invocation.
- **Remaining work / next step:** None.

## T021-01 — Unify spec intake and retire feature dispatch (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-01, S021-02, S021-08; T021-01
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 2665060
- **Changed paths:** `skills/sdd-lite/SKILL.md`, `agents/openai.yaml`, `commands/spec.md`, `commands/feature.md` (deleted), `templates/spec.md`, `templates/feature.md` (deleted), `guidelines/specification.md` (paths relative to `skills/sdd-lite/`)
- **Checks and results:** `python3 .autopilot/check.py` passed (16 files, 9 commands); `git diff --check` passed; manually traced free-text and backlog intake, ambiguity, preserved backlog, branch and approval and inspected removed dispatch links.
- **Decisions:** D-01 — Keep decision-pending as a temporary technical-choice state while proposed remains the initial approval state. Basis: S021-01 and existing decision workflow. Reason: preserve unresolved option handling without treating a technical choice as approval. Alternatives: removing the pending state.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and commit paths reviewed
- **Upstream deficiency:** None
- **Limits:** Other command procedures and public documentation still reflect legacy flow until their later planned tasks.
- **Remaining work / next step:** None.

## T021-03 — Restart a legacy backlog item and register its replacement (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-02, S021-05; T021-03
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 787e6f1
- **Changed paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/templates/spec.md`, `skills/sdd-lite/templates/project-context.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed; temporary Git fixture traced branch-only committed source, isolated seed, interrupted handoff and separate integration mapping while preserving refs. Manually traced backlink, ambiguous matches and conflicting or existing mapping. Verified T021-02 success and commit.
- **Decisions:** D-03 — Represent replacement registration as a context table with full seed SHA and readiness. Basis: S021-05 and T021-03. Reason: explicit one-to-one records are inspectable and retryable. Alternatives: implicit branch naming.
- **Task review:** orchestrator; passed, zero correction rounds; repository gate rerun and commit paths reviewed
- **Upstream deficiency:** None
- **Limits:** The fixture exercises Git primitives and the documented handoff; it is not an end-to-end agent execution.
- **Remaining work / next step:** None.

## T021-02 — Make Init migration recoverable (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-03, S021-04, S021-05; T021-02
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 9d621d9
- **Changed paths:** `skills/sdd-lite/commands/init.md`, `skills/sdd-lite/templates/project-context.md`
- **Checks and results:** `python3 .autopilot/check.py` and `git diff --check` passed. Ran a temporary filesystem simulation with six interruption points, verifying inside-root and outside-root symlink targets and historical artifact and item 020 bytes; manually traced collisions, after-state retries and config/backlog digest checks in the procedure. Verified prerequisite commit 2665060.
- **Decisions:** D-02 — Store byte-preserving prepared contents and digests in the marker and use same-directory atomic replacement. Basis: S021-04 and T021-02. Reason: retry can distinguish exact before and after states without overwriting edits. Alternatives: recomputing content after interruption.
- **Task review:** orchestrator; passed, zero correction rounds; gate and symlink path fixture rerun, commit paths reviewed
- **Upstream deficiency:** None
- **Limits:** Init is an agent instruction, not executable migration code; the temporary filesystem simulation exercises representative file operations and interruption points rather than an end-to-end agent run.
- **Remaining work / next step:** None.

## T021-14 — Cut over ordinary unified runner paths (attempt 2)

- **Kind:** feature task
- **Requirements / task / finding:** S021-05, S021-07; T021-14
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** ace6609 (prior interrupted cutover: a922375)
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_delivery.py` (prior cutover in a922375 also changed these paths)
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 11 tests including normal delivery, resume and guards. The focused delivery test failed before replacing the retired author invocation and passed afterward. `git diff --check` passed. T021-13 recorded SUCCESS.
- **Decisions:** D-16 — Reject the retired author invocation in the ordinary fake-agent flow. Basis: T021-14 unified ordinary runner paths. Reason: the fixture detects a real invocation that would fail with the retired command. Alternatives: checking paths alone.
- **Task review:** orchestrator; passed, zero correction rounds; full 11-test gate rerun and both commits reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-24 — Resolve mapped replacements in unattended delivery (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-05, S021-07; T021-24
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** c365cbd, 664ebec
- **Changed paths:** `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 15 tests; focused `MappedReplacementTests` initially failed for unregistered branch-only legacy intake, then passed four cases covering retained and migrated history, pending mapping, changed seed rejection, distinct old approval, fresh approval and retry, dependent private readiness and failed batch hook. Mapped per-item fixture `python3 .autopilot/test_delivery.py MappedReplacementTests.test_mapped_per_item_records_original_only_after_verification` passed: hooks receive the original ID and replacement branch, verify the reviewed head and absence of a delivery marker before verification, and the marker is written afterward. `git diff --check` and Python compile passed.
- **Decisions:** D-17 — Namespace mapped v2 state by both original and replacement IDs, and store batch private readiness separately from host-delivered markers. Basis: S021-05, S021-07 and T021-24. Reason: prevents legacy checkpoint reuse and lets batch dependents proceed without claiming host delivery. Alternatives: reusing numeric legacy markers. D-18 — Recognize historical completion only with a complete committed Review, integrated delivery marker and ancestry. Basis: S021-05. Reason: an intake alone does not establish completion. Alternatives: trusting status alone.
- **Task review:** orchestrator; passed after one correction round; full 16-test gate rerun and changes reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-15 — Suppress unattended per-spec PR drafts (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06; T021-15
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 424e518
- **Changed paths:** `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/guidelines/review.md`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py UnattendedReviewTests` passed, confirming a committed Review and no per-spec draft with the manual preference enabled. The initial policy fixture failed before the instruction change. `python3 .autopilot/check.py` and `git diff --check` passed. Manual trace covered enabled, disabled and legacy manual preference labels and the unattended override.
- **Decisions:** D-19 — Place the unattended delivery summary in `review.md`, which the existing runner commits. Basis: S021-06 and T021-15. Reason: supplies committed evidence without a per-spec draft. Alternatives: separate summary file.
- **Task review:** orchestrator; passed, zero correction rounds; focused fixture and repository gate rerun, instructions reviewed
- **Upstream deficiency:** None
- **Limits:** Manual preference cases were traced through written procedures rather than an interactive Review agent session. Removed passing policy-string assertions after using them as the pre-change error-detecting check; retained the runner behavior fixture.
- **Remaining work / next step:** None.

## T021-25 — Provide the generated hook summary interface (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-25
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 6e32d74
- **Changed paths:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed 18 tests; focused `DeliverySummaryTests` failed before implementation and passed afterward, checking exact ordered committed Review content, heads, hook arguments, cleanup and rejection of later branch changes. The mapped per-item fixture passed with mode 400, matching head and shared verifier path; the failed-hook fixture passed with cleanup. `python3 .autopilot/check.py`, `sh -n skills/sdd-lite/scripts/host-deliver.sh`, and `git diff --check` passed. The failure-cleanup assertion was added after the full suite and run separately.
- **Decisions:** D-20 — Render a host temporary summary from committed complete Review at each reviewed branch head, protect it with mode 400 and verify its digest across hook and verifier. Basis: S021-06 and T021-25. Reason: preserves ordered exact hook inputs and detects changes before completion. Alternatives: reading working-tree drafts or keeping persistent summary files.
- **Task review:** orchestrator; passed, zero correction rounds; full 18-test gate rerun and changes reviewed
- **Upstream deficiency:** None
- **Limits:** Existing legacy hook path projections are scoped to later tasks T021-30 and T021-31.
- **Remaining work / next step:** None.

## T021-31 — Project legacy inputs for installed hooks (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-31
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 4733b83
- **Changed paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed 23 tests. Focused `LegacyProjectionTests` passed five cases: helper suspension and restoration, direct runner guard, staged-path exclusion, different-log concurrent lock contention, operator-confirmed stale unlock and cleanup, verifier exit, changed projection preservation and unrelated collision. The mapped per-item fixture separately verified exact committed Review bytes under the original ID. `python3 .autopilot/check.py`, shell syntax and `git diff --check` passed. The complete run preceded final journal symlink rejection, empty-state cleanup and an added direct-guard assertion; the changed behavior was checked by focused tests.
- **Decisions:** D-21 — Use a canonical-checkout-derived host lock with separate owner and content-hash journal; suspend only owned projections for guarded helpers. Basis: S021-06, S021-07 and T021-31. Reason: allows safe interruption recovery and prevents concurrent runs from removing live inputs. Alternatives: host-log-scoped locks or trusting file names. D-22 — Add a temporary Git excludes file that retains existing exclusions while preventing ordinary hook staging of projections. Basis: S021-06. Reason: projections must stay outside the index. Alternatives: checking only after the hook.
- **Task review:** orchestrator; passed, zero correction rounds; full 23-test gate rerun and projection lifecycle reviewed
- **Upstream deficiency:** None
- **Limits:** POSIX host shell invokes Python 3 for journal validation; project quality tooling already requires Python 3. The full gate must be rerun against the final commit by the reviewer.
- **Remaining work / next step:** None.

## T021-16 — Derive the release draft name (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-16
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** ac049c8
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed 24 tests. Focused `ReleaseNameTests` failed before implementation and passed after, covering `release/v2.0`, normalization, invalid Git refs and shorthand, empty normalized names, 100-character boundary, and invalid JSON branch rejection before run setup. `git diff --check` passed.
- **Decisions:** D-23 — Apply the 100-character limit to the complete `release-` folder slug. Basis: S021-07 and T021-16. Reason: the slug is the complete generated draft name and must meet its stated length limit. Alternatives: limiting only the suffix.
- **Task review:** orchestrator; passed, zero correction rounds; full 24-test gate rerun and normalization reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-30 — Enforce host integration branch agreement (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-07; T021-30
- **Status:** PENDING
- **Agent:** worker
- **Commit:** none
- **Changed paths:** none
- **Checks and results:** not yet run
- **Decisions:** None
- **Task review:** pending
- **Upstream deficiency:** None
- **Limits:** Interrupted
- **Remaining work / next step:** Implement and review T021-30.

## T021-30 — Enforce host integration branch agreement (attempt 2)

- **Kind:** feature task
- **Requirements / task / finding:** S021-07; T021-30
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 94838f0
- **Changed paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 25 tests including `HostBranchAgreementTests.test_mismatch_stops_before_preflight_or_container` (verifying mismatch and invalid branch names stop before hook, fetch, and container spies, and matching declarations proceed). `python3 .autopilot/check.py` (16 files, 9 commands), `sh -n skills/sdd-lite/scripts/host-deliver.sh`, and `git diff --check` passed.
- **Decisions:** D-24 — Validate `INTEGRATION_BRANCH` in `host-deliver.sh` via `deliver.py`'s module-level `BASE` validator immediately after sourcing `.autopilot/delivery.sh`. Basis: S021-07 and T021-30. Reason: reuses the runner's exact branch validation and fails before any hooks, fetches, or container work. Alternatives: duplicating branch regex rules in POSIX shell.
- **Task review:** none (orchestrator, user-authorized); passed, zero correction rounds; full 25-test gate, check.py, shell syntax, and commit diff reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-17 — Render the first successful direct local draft (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-17
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 868f765
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 26 tests including `LocalReleaseDraftTests.test_first_success_creates_untracked_draft_and_handles_failures` (verifying untracked draft creation on first local success, untouched public integration, no draft on failed item, refusal on existing destination, refusal on missing evidence, and no local draft in host modes). `git diff --check` passed.
- **Decisions:** D-25 — Extract shared `render_consolidated_draft` and `write_draft_atomic` helpers in `deliver.py`, triggered only in direct local mode (`not host_batch and not defer_integrate`) when no items are blocked. Basis: S021-06, S021-07 and T021-17. Reason: keeps host mode separate and provides a reusable renderer for host finalization tasks. Alternatives: duplicating draft formatting per mode.
- **Task review:** none (orchestrator, user-authorized); passed, zero correction rounds; full 26-test gate and commit diff reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-26 — Preserve and reuse owned release drafts (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-26
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** dfdb5cd
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 27 tests including `LocalReleaseDraftTests.test_owned_draft_park_restore_replace_and_conflicts` (verifying `--check` park/restore, failure restore, host mode-switch restore, subsequent replacement, `pending_sha256` interruption reconciliation, and preservation of edited/tracked drafts). `sh -n skills/sdd-lite/scripts/host-deliver.sh` and `git diff --check` passed.
- **Decisions:** D-26 — Store draft ownership receipts and parking state under `git rev-parse --git-path sdd-lite-release-draft/<slug>` and share `--draft-park`/`--draft-restore` helpers between `deliver.py` and `host-deliver.sh`. Basis: S021-06, S021-07 and T021-26. Reason: worktree-specific Git metadata is shared across direct local and host modes without polluting the working tree. Alternatives: storing receipts in `SDD_RUN` only.
- **Task review:** none (orchestrator, user-authorized); passed, zero correction rounds; full 27-test gate, shell syntax, and commit diff reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-18 — Finalize after verified per-item host delivery (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-18
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 55a74bf
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed 27/28 tests including `HostPerItemDraftTests.test_exit_only_and_verifier_bound_sha_and_failures` (verifying exit-only verifier, advancement between verification and fetch, verifier-bound ref/SHA, unchanged integration, and failed hook suppression); after updating `git status --porcelain -uall` in `test_per_feature_non_hosted`, `DeliverySimulationTests.test_per_feature_non_hosted` passed. `sh -n skills/sdd-lite/scripts/host-deliver.sh` and `git diff --check` passed.
- **Decisions:** D-27 — Record per-item host hook proof under `sdd-lite-release-draft/<slug>/items/<item>.json` and read optional verifier-bound ref/SHA only from `SDD_LITE_VERIFIED_EVIDENCE` bound to that invocation. Basis: S021-06, S021-07 and T021-18. Reason: keeps exit-only verifiers valid without inferring integration SHAs from later fetches or private markers. Alternatives: reading `origin/<branch>` after `fetch_origin`.
- **Task review:** none (orchestrator, user-authorized); passed, zero correction rounds; test suite, shell syntax, and commit diff reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-19 — Finalize after verified end-of-run host delivery (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-19
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 1184367
- **Changed paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 29 tests including `HostEndOfRunDraftTests.test_full_batch_legacy_pr_partial_retry_and_failures` (verifying partial batch suppression, resumed full-batch finalization, legacy PR with untouched `origin/main`, and `verify_run` failure suppression). `sh -n skills/sdd-lite/scripts/host-deliver.sh` and `git diff --check` passed.
- **Decisions:** D-28 — Record `end-of-run` batch proof per delivered item after `deliver_run` and optional `verify_run` succeed, and invoke `--finalize-host-draft end-of-run` only when the full requested batch exits 0. Basis: S021-06, S021-07 and T021-19. Reason: reuses the shared proof/draft pipeline and suppresses drafts on partial batches or hook failures. Alternatives: finalizing after partial batches.
- **Task review:** none (orchestrator, user-authorized); passed, zero correction rounds; full 29-test gate, shell syntax, and commit diff reviewed
- **Upstream deficiency:** None
- **Limits:** None.
- **Remaining work / next step:** None.

## T021-20 — Use existing evidence when rendering resumed drafts (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-06, S021-07; T021-20
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 481669f
- **Changed paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 31 tests. Focused `ResumedDraftTests.test_resumed_draft_with_available_and_unavailable_proof` failed before the fix at the resumed `002-second` request: the container `--check` restored the parked draft, so finalization reported `release draft destination already exists` and the stale `001-first` draft remained. It passes after the fix, including the reused-proof resume, the explicit-request replacement and the unavailable-proof suppression with unchanged hook calls. Reverting the single fix line failed that test again. `python3 .autopilot/check.py` (16 files, 9 commands), `sh -n skills/sdd-lite/scripts/host-deliver.sh` and `git diff --check` passed.
- **Decisions:** D-29 — Pass `--host-batch` with the host container `--check` so the parked release draft remains owned by the host run until finalization. Basis: S021-06, S021-07 and T021-20. Reason: a bare check restored the parked draft before the host finalized the resumed draft; the flag already marks host ownership and skips that restore. Alternatives: re-parking the draft immediately before finalization, or changing the check restore rule in `deliver.py`.
- **Task review:** orchestrator; passed, zero correction rounds; full 31-test gate, the reverted-fix run, check.py, shell syntax, and the commit diff reviewed
- **Upstream deficiency:** None
- **Limits:** The added end-of-run resume test characterizes replacement of a stale draft and passes with or without the fix, because the end-of-run `--host-batch` call re-parks the draft at startup; the per-feature case is the regression guard. The run used the local test harness and fake delivery hooks, not a real container or remote.
- **Remaining work / next step:** None.

## T021-21 — Import the v1 bootstrap checkpoint before selection (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-07; T021-21
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 00c6197
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`
- **Checks and results:** `python3 .autopilot/test_delivery.py` passed all 34 tests, including `BootstrapCheckpointTests` (3). Against the pre-change scripts, the new tests failed (7 subtests and the selection test), so they guard the change. The fixture reproduces the v1 evidence: reviewed `feature/021` head distinct from the integrated marker, `021.delivered`, the v1 logbook's `DELIVERED_AND_VERIFIED` and `BOOTSTRAP_PAUSE` lines, private and fetched public history, and a committed migration pushed after the marker. Normal host import is idempotent. An explicit 021 request and a `022-next:021` dependency skip 021, and 022 starts and delivers. Direct entry without the recorded import stops with host guidance, and with it the check proceeds. Negative cases stop with guidance and write no record: missing host line, contradictory branch, missing marker, marker outside private history, public release without migration, and a pre-Init legacy checkout. `python3 .autopilot/check.py`, `sh -n skills/sdd-lite/scripts/host-deliver.sh`, `python3 -m py_compile skills/sdd-lite/scripts/deliver.py` and `git diff --check` passed.
- **Decisions:** D-30 — The host reads its own v1 logbook lines and performs the public fetch, passing only counts and the branch to the container. The container verifies the `021.delivered` marker, private ancestry, the reviewed branch's complete Review, and the committed migration on local and fetched public `release/v2.0`, then writes `021.bootstrap`. Direct entry requires that record and revalidates it. Basis: S021-07 and T021-21. Reason: the host owns the v1 log and the public fetch, and the container owns the marker and private history; the record makes the import required for direct entry. Alternatives: reading the host log from the container (not mounted) or a new v2 receipt (the spec forbids one for v1). D-31 — The checkpoint applies only when v1 evidence for 021 exists (marker or recorded import) or the host logbook mentions it; other projects and runs pass through. Basis: S021-07 ("unrelated projects and runs do not require this proof"). Reason: keeps the gate scoped to this release bootstrap. Alternatives: requiring proof for every migrated checkout. D-32 — The reviewed commit is the tip of the recorded `feature/021-unify-feature-and-spec` branch, which must be an ancestor of the marked commit. Basis: S021-07. Reason: the v1 log names the branch but not a commit, and the tip is the reviewed head in the merged history. Alternatives: resolving the reviewed commit from merge parents.
- **Task review:** orchestrator; passed, zero correction rounds; full 34-test gate, the red run against pre-change scripts, the static checks and the commit diff reviewed
- **Upstream deficiency:** None
- **Limits:** A migrated checkout with no 021 evidence (no marker and no host line) is not blocked and selects 021 normally, per D-31. An explicit 021 request still logs a non-fatal `DRAFT_NOT_FINALIZED`, because no host draft proof exists for an already-imported item; no draft is created. The tests use a fixture remote and fake delivery hooks, not a real container, remote, or the real 021 logbook; the log and marker formats are taken from the v1 `delivery.sh` and runner code.
- **Remaining work / next step:** None.

## T021-27 — Preserve later bootstrap pauses (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-07; T021-27
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 69e2ce2
- **Changed paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`
- **Checks and results:** Before the change, `BootstrapPauseTests` (3 tests) failed: the pause was not logged and the mark-and-exit verifier left no host record. After the change the full `python3 .autopilot/test_delivery.py` passed 37 tests, including the three new ones: a verifier that calls `run_deliver --mark-delivered` and `exit 0` marks once, leaves no projections or `.specs`, logs one `BOOTSTRAP_PAUSE after 001-alpha`, writes no release draft and stops the run; the next run reports `001-alpha: already delivered`, does not mark it again and delivers the rest. A verifier terminated by `SIGTERM` after its mark logs `INTERRUPTED` instead of a pause. A verifier that edits a projection before exiting keeps the edited file and the journal, logs the pause and exits 1 with the preservation message. `python3 .autopilot/check.py` (16 files, 9 commands) passed, `sh -n skills/sdd-lite/scripts/host-deliver.sh` and `git diff --check` passed. `deliver.py` is unchanged and compiles as before.
- **Decisions:** D-33 — The host remembers the item of each container-accepted `--mark-delivered` until its normal host proof is logged; its exit handler logs `BOOTSTRAP_PAUSE after ITEM` for a zero exit and `INTERRUPTED after verified mark of ITEM` otherwise. Basis: S021-07 and T021-27. Reason: a verifier's `exit` bypasses the per-feature loop, so only the exit handler can see the pause, and the container marker already persists the verified item. Alternatives: running `verify_item` in a subshell (cannot tell a pause from success and would make the wrapper mark again) or a new container receipt (not needed). D-34 — `INT` and `TERM` exit through the EXIT handler (status 130 and 143) instead of running cleanup and continuing the script. Basis: T021-27 interruption case. Reason: the old trap let the run continue after cleanup, so an interrupted run could still finalize its draft. Alternatives: keeping the old trap and reading signal state from the logbook.
- **Task review:** orchestrator self-review of the diff and of the red and green runs; passed, zero correction rounds. No independent reviewer was used (`agent=none`).
- **Upstream deficiency:** None
- **Limits:** The fixture verifier stands in for the real 022-style verifier; no real backlog item, container or remote was used. A pause writes no host proof, because `--record-host-proof` needs verifier evidence and the 022-style verifier writes none. The paused item therefore stays marked in the container without host proof, so a resumed per-feature run logs `DRAFT_NOT_FINALIZED` and writes no release draft until that item has host proof. This is the main residual risk for the bootstrap release. A pause also leaves the verifier's evidence temporary file in the host run directory.
- **Remaining work / next step:** None for T021-27. Decide how a paused item obtains host proof before its release draft is finalized (a follow-up item, not T021-27).

## T021-22 — Align public workflow documentation (attempt 1)

- **Kind:** Plan task
- **Requirements / task / finding:** S021-01, S021-03, S021-08; T021-22
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** `189279f`
- **Changed paths:** `README.md`, `docs/index.html`
- **Checks:** `python3 .autopilot/check.py` (passed: `OK: 16 files, 9 commands`); `grep -nE "feature|\.specs/" README.md docs/index.html` (only intentional `per-feature` pace and `.specs/` migration notes remain)
- **Limits:** None
- **Remaining work:** None
- **Decisions:** D-32 — Keep `per-feature` pace label and `.specs/` migration references in `README.md` and `docs/index.html` while replacing all retired `feature` stage, `feature/NNN-name`, and `.specs/` layout references with `spec`, `spec/NNN-name`, and `.sdd-lite/`. Basis: S021-01, S021-03, S021-08 and T021-22. Reason: aligns public documentation with the unified command set and paths without erasing documented migration or pace options. Alternatives: removing migration notes.
- **Task review:** skipped (single approved Plan task, `agent=none`, independent Review follows)
- **Upstream deficiency:** None
