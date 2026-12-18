# SPEC — Unify feature and spec

**ID:** 021-unify-feature-and-spec · **Status:** proposed · **Date:** 2026-12-18

## Problem, baseline, and goal

The current skill routes `feature` and `spec` separately (`skills/sdd-lite/SKILL.md`); its workflow and templates require two artifacts under `.specs/features/`. The runner (`skills/sdd-lite/scripts/deliver.py`) drafts and approves three artifacts and assumes `feature/` branches. The desired single spec carries both the product need and technical contract, followed by plan, code and review.

## Scope and constraints

- **Included:** All command procedures, shared guidelines, templates, adapter, public docs, runner and deterministic tests affected by the new workflow, paths, migration and PR drafts.
- **Out of scope:** Migrating this repository on the 021 branch; generic CLI routing (022); implementing 020; publishing or pushing.
- **Constraints:** Preserve completed legacy artifact contents. Keep manual use possible with Markdown alone. The current runner must finish 021 before the release bootstrap. Preserve approval independence and all remaining gates.

## Decision brief

**Verified baseline:** `commands/feature.md` owns intake and branch creation; `commands/spec.md` owns technical decisions; the runner uses `.specs/features`, `feature/`, three approval inputs and per-feature review draft paths. `init` and project context hold backlog configuration. `.autopilot/test_delivery.py` exercises runner delivery; `.autopilot/check.py` checks links and command coverage.

**Feature decision drivers:** The backlog explicitly selects one `spec` command, new paths and migration, and requires 021 to remain on the old repository layout until after release merge.

### Option A — Combined spec and explicit init migration

- **Approach:** Merge intake and product intent into spec, migrate legacy layout only in init, and update consumers to the new contract.
- **Affected components:** Skill procedures, guidelines, templates, adapter, documentation, runner and tests.
- **Estimated code impact:** high.
- **Fit to Feature:** Meets all stated boundaries and backlog decisions.
- **Benefits:** One consistent workflow and a clear migration boundary.
- **Costs and risks:** Broad coordinated changes; migration and release handoff need careful failure handling.
- **Constraints or conditions:** Bootstrap 021 using the old runner and layout.
- **Evidence:** `.specs/backlog.md` item 021 and the baseline files above.

**Recommendation:** Adopt A. Keeping a feature command or silently falling back to legacy paths conflicts with explicit backlog decisions; a second viable product option is unnecessary. No POC is needed for these file and instruction changes.

**Decision requested:** None — the user delegated remaining technical details.

## Technical solution

**Technical decision:** 2026-12-18 — use the combined spec and explicit init migration. Select conservative collision handling and a post-delivery release draft to avoid overwriting data or implying unfinished work was delivered.

## Open product questions

None.

## Credentials, permissions, and access

None required to write or verify the change locally. The existing separately authorized release process supplies its own host-only Git access; this item grants no push authorization.

## Proofs of concept

None.

## Requirements

- **S021-01** — Replace feature and spec with `spec` intake and a single `.sdd-lite/specs/NNN-name/spec.md`. Its template contains Objective, Users/context, Scope in/out, Acceptance criteria and Constraints followed by Architecture/approach, Contracts/interfaces, Data/state, Credentials/permissions/access, Open product questions, Risks and POCs. Preserve technical decision analysis, readiness, and one English `Status: proposed → approved` gate. The main flow is spec → plan → code → review; retire feature command and template, including dispatch and links.
- **S021-02** — Spec resolves backlog IDs and collisions, creates or reuses `spec/NNN-name` from the declared freshly fetched integration branch under existing safety rules, and records the branch. Backlog status is `spec created`. Bug remains a separate flow at `.sdd-lite/bugs/NNN-name/bug.md` on `fix/NNN-name`.
- **S021-03** — Default project context, implementation, backlog, POCs and workflow artifacts use `.sdd-lite/`; specs use `.sdd-lite/specs/`. Preserve configured in-project custom backlog paths unless they are inside the migrated legacy root, in which case update the configured path to its new equivalent.
- **S021-04** — Init migrates legacy-only `.specs/` to `.sdd-lite/` and `features/` to `specs/`, preserving all historical and in-progress artifact bytes. Before any move, create `.sdd-lite-migration.json` at the project root recording source, destination and phases; preflight both roots and nested destination for collisions before creating it. Resume idempotently on init from the recorded phase, inspecting actual paths after interruption, including interruption between a move and phase update. Atomically replace active configuration after preparing it, record completion only after verifying every step, then remove the marker. On ambiguity, unexpected edits, or failure, keep the marker and files, stop with recovery instructions; never overwrite or guess. Other commands and both direct runner entry points reject either the marker or legacy-only root before setup, locks, hooks, fetching, branch operations or writes, and direct init. Both roots without a valid marker are a collision; new-only without a marker is initialized normally. A fresh project with neither root initializes normally.
- **S021-05** — Update Plan, Code, Review, Bug, Backlog, Refine and Autopilot for the unified paths and contract. Preserve manual approval, readiness and immutability, and independent joint approval of Spec and Plan in Autopilot. Preserve completed and unfinished legacy records byte for byte. An unfinished legacy feature restarts under a free spec ID with fresh approval. During `spec` intake, record the original full backlog ID in the replacement spec and a one-to-one original-ID → replacement-ID mapping in active project context. The mapping must be committed on the integration branch before unattended use. If an unfinished legacy item lacks a replacement link, stop that item with explicit restart guidance and leave its dependents waiting. Reject ambiguous, colliding or inconsistent links before branch work. Resolve artifact folder and branch by replacement ID, but keep selection, ready/delivered markers and dependencies keyed by the original backlog ID. Completing the replacement satisfies the original item and its dependents only after normal verified delivery. Preserve the original entry and its historical wording. Use `spec` and `spec created` for new intake and updates. Preserve the manual PR-draft preference.
- **S021-06** — Retain optional per-spec `pr.md` in manual Review. Unattended Review records the summary in its committed Review and creates no persistent per-spec draft. Before a host delivery call, expose a read-only Markdown summary for the exact items and reviewed commits passed to that hook. The built-in legacy PR hook uses that summary for its existing authorized PR. Keep hook signatures, timing, verification and authority. For installed hooks that read literal v1 paths, expose scratch projections under `.specs/features/<item>/{pr,review}.md` for the duration of that hook only. Render the PR summary from committed Review, copy the Review bytes, and use the original item ID expected by the hook. Create projections only at absent paths, outside the Git index. Clean them up after the hook or on resume using a recorded file list and hashes. Leave changed or pre-existing paths alone and report collisions before calling the hook. No projection is a workflow artifact or a source of approval.
- **S021-07** — Use unified runner paths, spec branches, approvals and evidence. Preserve the 021 checkout under v1 and its post-delivery pause. V2 imports the evidence produced by the unmodified v1 hook as described below. Route direct local, per-item host and end-of-run host completion through the same draft renderer and distinct verification rules.
- **S021-08** — Align `SKILL.md`, agent adapter, all affected commands, guidelines, templates, README and site with the contract; remove live references to the retired feature stage. Keep item 020 at the end of the backlog without editing it as part of this bootstrap.

## Contracts, data, and security

**Migration and intake.** Resolve the configured backlog path and link chain before moving the tree. For an external-to-root but in-project symlink whose target moves with the legacy tree, leave the configured link path in place and atomically retarget the affected in-project link to the mapped destination, preserving relative versus absolute form. Include original and expected link targets and active configuration digests in the migration marker before moving. Resume accepts each recorded before or after state and blocks on any other value. Reject escaping paths and collisions before mutation. Preserve custom paths with unmoved targets, the manual PR preference, backlog entries and legacy artifact bytes. With the marker present, only Init can continue. Both direct entry points check it before locks, config loading, hook sourcing, Git activity or preflight. Ordinary command guards run before setup or writes.

**Release name and preflight.** The existing JSON `integration_branch` supplies the name. Validate it as a Git branch and, in host mode, require exact agreement with `INTEGRATION_BRANCH` after loading the authorized hook declarations and before invoking any hook, fetching, starting the container or preparing private refs. Hook files declare configuration and functions at load time. Recheck the loaded hook digest as today. Remove a leading `release/`, lowercase, replace runs outside `[a-z0-9._-]` with `-`, trim leading/trailing dots and hyphens, and reject empty slugs or slugs over 100 characters. Thus `release/v2.0` gives `release-v2.0`, with no new configuration field. Direct local uses JSON alone. Determine host versus direct local explicitly so the host's Python calls never finalize a local draft.

**Completion evidence by mode.** Use the full reviewed branch commit where Review is finalized, the Review outcome, and the successful quality gate. Keep this distinct from the commit or ref affected by delivery.

| Mode | Evidence required before finalization |
|---|---|
| Direct legacy local | Each requested item's reviewed commit is reachable from the private integration ref, with its local delivery marker and validated Review/gate. No remote ref or hook result is required. Leave public integration untouched. |
| Host per-item (`per-feature` config) | `deliver_item` and `verify_item` returned successfully for every requested item. Record the reviewed head, the independently verified target and commit when delivery updates integration, and the delivery marker after the host confirms delivery. When integration advances by a squash, use the verified integration commit from the fetched target and the private marker, without requiring reviewed-head equality or ancestry on the target. For a hook that leaves integration unchanged, record the verified hook outcome and the reviewed commit from the private marker, with no claim of public integration. |
| Host end-of-run, including legacy PR | Private markers and ancestry establish which reviewed commits were ready for the hook. They do not establish host completion. Record success of `deliver_run` for that exact ordered batch and last branch/head, and `verify_run` when configured. Otherwise record that delivery returned successfully and no separate verifier was configured. Capture a remote integration ref and commit only when that is part of the authorized proof. A legacy PR keeps integration untouched and records its published branch/head and PR reference when available from the existing hook or its proof. Never infer a merge from private markers. |

Preserve existing partial end-of-run hook calls and `on_failure` behavior. A partial hook receipt lists only the items it actually covered. Finalize only after a successful full request and mode-appropriate proof for every item. The draft lists each requested item once in request order, including items already verified on resume, with original backlog ID, replacement spec ID when applicable, branch, reviewed commit, Review result and actual delivery evidence.

**Resume and interrupted hooks.** Before the first item or hook, persist the run identity, original ordered full item IDs and dependency arguments, integration branch, mode and hook digest (host) in existing checkout-specific run storage. Keep one unfinished request per target and resume that saved selection when ready selection changes. A conflicting explicit request reports the saved selection and stops. Journal intent for each hook before calling it, including the exact item(s), reviewed heads and target, then save its result and verification proof before marking the host phase complete. Validate saved evidence against the private ref/markers and the originally verified target where the mode requires one. If a hook can have succeeded before its result was saved, use existing read-only delivery proof when it identifies the exact recorded operation and result (including a PR or squash commit). Otherwise stop with the pending phase and require operator reconciliation. A private marker alone never clears uncertainty and the runner never automatically repeats an ambiguous publication. A recorded success can proceed to verification or finalization without repeating that hook. Local resume uses private evidence only.

**V1 handoff.** For 021 on `release/v2.0`, v1 already emits a verified 021 log entry and `BOOTSTRAP_PAUSE` after marking delivery. V2 must validate those entries for the exact 021 ID/branch in the existing host log, `021.delivered` from the existing container run storage, and the v1 Review on the recorded `feature/021-unify-feature-and-spec` branch or its merged history. Verify the reviewed branch commit is an ancestor of the marked commit and that the marked commit is reachable from both the private integration ref and the freshly fetched public `release/v2.0`. The marked commit can be the integration tip. Also verify that both the local release checkout and fetched public release contain the committed Init migration, with the new layout and no migration marker, before resuming. Import this proof before filtering eligible items or checking the requested dependencies. Import that proof as verified 021 delivery and skip 021 in selection, including explicit requests and dependency checks. If evidence is missing or disagrees, stop the bootstrap with a diagnostic instead of rebuilding or republishing 021. V1 has no request manifest. Begin a new v2 request using the remaining eligible items or the explicitly selected 022 and later items. No v2 receipt is required from v1. Preserve later bootstrap hook exits, including 022, by capturing the matching post-verification mark and pause event through the new host wrapper, saving the verified item for resume and returning before finalization.

**Draft ownership and finalization.** Write the consolidated `.sdd-lite/specs/release-<name>/pr.md` in the shared checkout after verified host completion or direct local completion. Leave it untracked and unstaged. Store its original branch, run identity and content hash in worktree-specific Git metadata that both entry points can access. Use that same location for the parking journal so switching delivery modes does not lose ownership evidence. Before normal dirty-tree checks, park a prior generated draft only if it is a regular untracked and unstaged file at the exact path and matches that receipt. Save the bytes and pending move there before removing the file. Leave tracked, edited, symlinked, unrelated or colliding paths alone and report the conflict. No other changes bypass the dirty-tree guard. On failure, pause or restart, restore the parked draft if the path is free, or retain the saved copy and report the conflict. On success, atomically write the new draft at the same path and update the receipt. Record the expected new hash before writing so an interruption can reconcile either version without overwriting edits. An unchanged draft can be replaced by the same run or a later successful run on the same branch. Never switch branches, stage, commit, push or open a PR to publish the draft.

## Acceptance and verification criteria

- **Manual workflow:** Verify unified spec intake and separate Plan, Code, Review and Bug gates, template consistency, and enabled and disabled migrated manual PR preferences.
- **Migration:** Exercise interruption after each move, symlink retarget and config replacement, repeated Init, collisions and fresh setup. Compare saved artifact/backlog bytes. Verify a configured outside-root in-project link still reaches the migrated backlog. Restart an unfinished backlog item under a new spec ID, deliver it against the original ID, and unblock a dependent item only afterward.
- **Entry guards:** Exercise every manual command and both direct runners against legacy-only and migration-marker checkouts. Prove early rejection before config, locks, setup, sourcing, hook calls, fetch or branch activity.
- **Delivery:** Simulate direct local, host per-item merge and squash, host batch including partial retry, and legacy PR consuming both old summary paths. Exercise invalid names and config disagreement, item and hook failures, a hook interrupted after its side effect, changed ready selection, and draft ownership across a successful second run and an interrupted same-run retry. Confirm no tracked or edited files are suppressed.
- **Bootstrap:** Seed the actual v1 marker, Review and log evidence with integration-tip SHA different from the reviewed head. Reject missing or contradictory proof and pre-migration resume. After a simulated migration commit and push to a fixture remote, prove that v2 skips 021 and starts 022, and that the 022 pause suppresses finalization. Leave this repository on the v1 layout until the real handoff.
- **Applicable gate:** `python3 .autopilot/check.py`, `python3 .autopilot/test_delivery.py`, and manual link, example and diff review during implementation.

## Decisions and history

- 2026-12-18 — Backlog 021 supplies the product decisions; remaining collision and release-draft handling are specified above. The user explicitly requested joint drafting with all three artifacts proposed for a separate approver, bypassing the normal inter-stage approval gates for this drafting session only.

- 2026-12-18 — Approver-requested revisions specify recoverable migration, guard ordering, release naming, verified host finalization and independently testable tasks.

- 2026-12-18 — Define the v1 evidence import, each delivery mode and its recovery, ownership of the release draft, and migration links for backlog work.
