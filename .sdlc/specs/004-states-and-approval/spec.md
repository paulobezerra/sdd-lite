# SPEC — Reliable states, approval commit binding, and resumption

**ID:** 004-states-and-approval · **Status:** approved · **Date:** 2026-12-22
**Branch:** `feature/004-states-and-approval`

## Origin

[Item 004 — Estados e aprovação](../../../sdlc-lite-backlog-de-melhorias.md) from `sdlc-lite-backlog-de-melhorias.md`.

## Need

Users and agents running SDLC Lite currently rely on a bare `Status: approved` header (`skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/templates/{spec,plan,bug}.md`) with three verified gaps:

1. **No version binding and untracked approved artifacts:** `Status: approved` does not record which Git commit was approved, and because `workflow.md` only allows local commits during `code`, approved `spec.md`, `plan.md`, and `bug.md` files were left outside Git in items 000, 002, and 003. Editing a contract after approval is undetectable.
2. **No explicit guard against agent self-approval:** `workflow.md` states that silence or a technical choice is not approval, but does not state that an agent must never transition an artifact to `approved` without explicit user approval in the current session, nor how to invalidate approval if the contract changes afterward.
3. **No pause/resume or cancellation lifecycle:** artifacts have no `blocked` state (with reason, return stage, and preserved history on resume) and no `cancelled` state, leaving no structured way to pause, handle upstream rejections from Review, or resume work cleanly.

Desired outcome: reliable, Git-anchored artifact states and approval rules with lossless pause/resume, and a **frozen, documented contract** for state names, artifact headers, and `.sdlc/` paths that items 007 (`sdlc` CLI) and 012 (extension contract) can build on.

## Scope

- **Included (locked decisions):**
  - Keep all current `Status` values and add `blocked` and `cancelled`.
  - Approving an artifact (`spec.md`, `plan.md`, or `bug.md`) records the commit hash of the approved version in the artifact header and commits the artifact locally so no approved artifact is left outside Git (never pushing, never sweeping unrelated user changes).
  - The agent never changes an artifact's `Status` to `approved` without explicit user approval in the current session.
  - If the contract body of an approved artifact changes after its approved commit, `Status` reverts to its pre-approval state (`proposed`, `decision pending`, or `open`), the approved commit reference is cleared, and explicit re-approval is required before downstream stages proceed. Changes only in `execution.md` do not invalidate approval.
  - `blocked` requires a reason and a return stage; resuming restores the appropriate status and continues from the return stage without erasing history.
  - Freeze state names, artifact headers, structural markers, and `.sdlc/` paths at the end of this item and document them as a compact contract table inside `skills/sdlc-lite/guidelines/workflow.md` (no standalone `CONTRACT.md` now; a dedicated contract file belongs to item 012's `contract/` package):
    - Frozen paths: all `.sdlc/` folder and file paths (`.sdlc/project-context.md`, `.sdlc/implementation.md`, `.sdlc/backlog.md`, `.sdlc/specs/NNN-name/{spec,plan,execution,review,pr}.md`, `.sdlc/specs/NNN-name/pocs/POC-NN-slug.md`, `.sdlc/bugs/NNN-name/{bug,execution,review}.md`).
    - Frozen approval-artifact headers and `Status` values: `spec.md` (`proposed | decision pending | approved | blocked | cancelled`), `plan.md` (`open | approved | blocked | cancelled`), and `bug.md` (`open | approved | blocked | cancelled`), plus `Approved commit: <sha>` (required when `approved`) and `Blocked: <reason> · Return to: <stage>` (required when `blocked`).
    - Frozen current `Status` values for `review.md` (`open | corrections pending | complete`) and `pocs/` (`proposed | authorized | declined | concluded`), explicitly documenting planned non-breaking extensions: item 005 owns `execution.md` body fields, item 006 adds a separate `Result: pass | changes_requested | blocked` field to `review.md`, item 007 adds tool-generated `.sdlc/index.md`, and item 009 replaces `.sdlc/backlog.md` with `.sdlc/backlog/<front>.md`.
    - Fixed English structural markers: all artifact section headings, header labels, `Status` values, and structural markers (`Status`, `Approved commit`, `Blocked`, `Return to`, `AC-XX`, `Risk triggers`, `Open items`, `Status history`, `TNNN-XX`, `BNNN-XX`, `R-NN`, `P-NN`, etc.) stay fixed in English in every project for automated reading; only prose content follows the project's configured artifact language. This revises item 003's decision to render template headings and criterion IDs in the project's artifact language (e.g. `CA-01`).
  - Align `skills/sdlc-lite/guidelines/workflow.md`, affected commands (`init`, `spec`, `plan`, `bug`, `code`, `review`), affected templates (`spec`, `plan`, `bug`, `project-context`, `backlog`, `review`, `poc`), `README.md`, and `docs/index.html`.
- **Out of scope:**
  - Creating a standalone `CONTRACT.md` or `contract/` package (deferred to item 012).
  - Automating state transitions, header validation, or index generation (deferred to item 007).
  - Redesigning `execution.md` body fields or direct `code` execution without subagents (deferred to item 005).
  - Adding `review.md`'s separate `Result: pass | changes_requested | blocked` field and out-of-scope diff check (deferred to item 006).
  - Retroactively migrating existing historical artifacts in consuming projects or pre-004 `.sdlc/specs/` folders.
- **Constraints and baseline:**
  - Must remain project-agnostic and multi-agent compatible (enforced via repository Markdown instructions and Git, not hooks or agent-only state; see `.sdlc/implementation.md`).
  - Must preserve the static stage-to-files map in `skills/sdlc-lite/SKILL.md` (item 002) and the proportional spec + `Open items` readiness gate (item 003).
  - **Alignment with SDLC Lite's four values (explicit tradeoffs):**
    - *Effective (gain):* anchors approval to an immutable Git commit, prevents self-approval, detects post-approval contract edits, and preserves block/resume history.
    - *Economical (minor cost):* adding the compact frozen contract table and approval-commit rules adds ~25–30 lines (~300 tokens) to `workflow.md` and 1–2 local `git commit` calls per approval. Keeping the table terse and making `Status history` an optional section (0 tokens on unblocked items) minimizes token overhead.
    - *Agile (neutral):* committing on approval runs inside the same approval turn with zero extra user prompts; `blocked` adds a step only when work is actually blocked.
    - *Efficient (temporary cost until 007):* verifying `Approved commit` via `git diff` and updating state headers remain manual agent steps until item 007's `sdlc` script automates them. Freezing the contract now is the prerequisite that eliminates rework in 007.

## Acceptance criteria

- **AC-01 (Frozen contract documented):** given the updated skill instructions and templates, when inspecting `skills/sdlc-lite/guidelines/workflow.md`, then a compact frozen contract table defines without ambiguity: (a) all `.sdlc/` paths, (b) headers, `Status` values (existing values preserved plus `blocked` and `cancelled`), and valid transitions for `spec.md`, `plan.md`, and `bug.md`, (c) current `Status` values for `review.md` and `pocs/`, (d) explicit non-breaking extension notes covering item 005 (`execution.md` body fields), item 006 (separate `Result` field in `review.md`), item 007 (tool-generated `.sdlc/index.md`), and item 009 (replacing `.sdlc/backlog.md` with `.sdlc/backlog/<front>.md`), and (e) no standalone `CONTRACT.md` is added; all commands, templates, `README.md`, and `docs/index.html` remain consistent with this table.
- **AC-02 (In-session approval and `C1 → C2` Git commit):** given a completed `spec.md` (with no `Open items`), `plan.md`, or `bug.md` (with `Open decisions: None`), when the user explicitly approves it in the current session, then if the artifact is untracked or modified it is first committed locally as `C1` (in its pre-approval state, never sweeping unrelated changes), and then its header is updated to `Status: approved` and `Approved commit: <C1-short-sha>` and committed locally as `C2` (never pushed), leaving every commit schema-valid and no approved artifact untracked or dirty in `git status`.
- **AC-03 (No agent self-approval):** given any non-approved artifact, when the user has not explicitly approved it in the current session (including silence, technical choice, clarification, or a request to run a downstream command), then the agent refuses to set `Status: approved` and blocks downstream execution.
- **AC-04 (Contract change invalidates approval):** given an approved `spec.md`, `plan.md`, or `bug.md` with `Approved commit: <C1-short-sha>`, when `git diff <C1-short-sha> -- <artifact>` shows any change outside the approval/`Blocked`/`Status history` metadata (i.e., in the contract body), then its `Status` reverts to its pre-approval value (`proposed` / `decision pending` / `open`), `Approved commit` is removed, and downstream stages (`plan`, `code`) refuse to proceed until the user explicitly re-approves the updated contract. Conversely, when only `execution.md` changes, approval remains valid.
- **AC-05 (Interruption and resumption via `blocked`):** given an artifact in progress, when it is transitioned to `Status: blocked`, then a reason and a return stage (`spec | plan | bug | code | review`) are required and recorded (`Blocked: <reason> · Return to: <stage>` in the header plus a permanent entry in optional `## Status history`); when resumed after the blocker is cleared, the active `Blocked` header line is removed, `Status` returns to the appropriate state, and work resumes at the recorded return stage without erasing `## Status history`.
- **AC-06 (`cancelled` state):** given an artifact transitioned to `Status: cancelled`, then the cancellation reason is preserved in `## Status history` and downstream stages (`plan`, `code`, `review`) refuse to execute against it.
- **AC-07 (Review rejection handling):** given a delivery rejected in `review.md`, (a) for implementation findings (`R-NN` or code-routed `P-NN`), `review.md` stays `corrections pending` while the approved contract remains `approved` and unchanged so `code` → `review` can close the findings; (b) for upstream contract defects (`P-NN` routed to `spec`, `plan`, or `bug`), the upstream artifact is blocked or reopened (reverting `Status` and clearing `Approved commit` on contract edit) and requires explicit re-approval before `code` resumes and `review` re-audits.
- **AC-08 (Three scenarios verified & existing invariants preserved):** given the updated instructions, when walking through (1) interruption and resumption, (2) spec altered after approval, and (3) rejection in review, then all three scenarios succeed with zero approved artifacts outside Git, while preserving the static `SKILL.md` stage-to-files map, the `Open items` readiness gate, local-only commit safety, and passing `python3 tools/skill-security-gate.py`.
- **AC-09 (Fixed English section headings and structural markers):** given any consuming project regardless of its configured artifact language (e.g., Portuguese, Spanish, English), when creating or reading SDLC artifacts, then all section headings, header keys, `Status` values, and structural markers (`Status`, `Approved commit`, `Blocked`, `Return to`, `AC-XX`, `Risk triggers`, `Open items`, `Status history`, `TNNN-XX`, `BNNN-XX`, `R-NN`, `P-NN`, etc.) stay fixed in English for machine readability, while only prose content uses the project's configured artifact language; all templates and commands consistently replace item 003's localized-template/criterion-ID guidance (e.g., `CA-01`) with this rule.

## Impacts and verifications

- **Risk triggers:** public contract change (freezes state names, artifact headers, English structural markers, and `.sdlc/` paths as the public workflow contract for users, agents, item 007 `sdlc` CLI, and item 012 `contract/` package).
- **Affected files, consumers, and contracts:**
  - `skills/sdlc-lite/guidelines/workflow.md` (approval-commit `C1 → C2` exception, self-approval ban, post-approval invalidation, `blocked`/`cancelled` rules, compact frozen contract table including English structural-marker rule and 005/006/007/009 planned extension boundaries).
  - `skills/sdlc-lite/commands/spec.md`, `plan.md`, `bug.md` (approval-commit steps, contract-edit invalidation, `blocked`/`cancelled` transitions, fixed English headings/markers replacing `CA-01`/localized-template rules).
  - `skills/sdlc-lite/commands/code.md`, `review.md` (verify `Approved commit` and absence of post-approval contract diff; honor `blocked`/`cancelled`; review rejection routing; English structural markers).
  - `skills/sdlc-lite/commands/init.md` (align artifact-language guidance so prose uses the project language while structural headings/markers/status keys stay fixed in English).
  - `skills/sdlc-lite/templates/spec.md`, `plan.md`, `bug.md`, `project-context.md`, `backlog.md`, `review.md`, `poc.md` (frozen headers, optional `## Status history` section on approval artifacts, fixed English headings/markers removing localized-ID examples such as `CA-01`).
  - `README.md` and `docs/index.html` (align documented rules, states, `C1 → C2` approval-commit behavior, and English structural markers).
  - Consumers: every project using SDLC Lite, plus upcoming items 005, 006, 007, 009, and 012.
- **Applicable verification gate:** `python3 tools/skill-security-gate.py` (mandatory SkillSpector `2.14.0` static security gate per `.sdlc/project-context.md` and `.sdlc/implementation.md`), manual consistency, link, and diff review (no general automated test runner is defined), plus end-to-end walkthrough of the 3 acceptance scenarios (interruption/resumption, post-approval spec edit, review rejection) verifying Git commit state (`git status`, `git log`, `git diff <C1-short-sha>`).

## Technical decision

- **Decision (2026-12-22):**
  1. **Option A (`C1 → C2` approval protocol + inline frozen contract in `workflow.md`):** commit the finalized non-approved artifact locally as `C1` (if untracked or modified), then stamp `Status: approved` and `Approved commit: <C1-short-sha>` and commit only that file as `C2`. Document the frozen contract in a compact table inside `skills/sdlc-lite/guidelines/workflow.md`; do not add a standalone `CONTRACT.md` now (dedicated contract files belong to item 012's `contract/` package).
  2. **Frozen contract boundary (resolved Open item — Option 1):** freeze all `.sdlc/` paths, headers and `Status` values of `spec.md`, `plan.md`, and `bug.md`, and current `Status` values of `review.md` (`open | corrections pending | complete`) and `pocs/` (`proposed | authorized | declined | concluded`). Document explicitly the planned non-breaking extensions: item 005 owns `execution.md` body fields, item 006 adds a separate `Result: pass | changes_requested | blocked` field to `review.md`, item 007 adds tool-generated `.sdlc/index.md`, and item 009 replaces `.sdlc/backlog.md` with `.sdlc/backlog/<front>.md`.
  3. **Fixed English structural markers (revising item 003):** freeze all artifact section headings, header keys, `Status` values, and structural markers (`Status`, `Approved commit`, `Blocked`, `Return to`, `AC-XX`, `Risk triggers`, `Open items`, `Status history`, etc.) in English across all projects for automated parsing; only prose content uses the project's configured artifact language. This supersedes item 003's decision to render template headings and criterion IDs (`CA-01`) in the project's language.
- **Rationale and accepted tradeoffs:** `C1 → C2` ensures every commit in Git history is schema-valid and `git show <C1>:<path>` is the exact text the user reviewed. Keeping the frozen contract inline in `workflow.md` maintains a single source of truth without altering `SKILL.md`'s static map, at the accepted cost of ~25–30 lines (~300 tokens) per stage. Fixing structural markers in English guarantees deterministic machine parsing for items 007 and 012 across multilingual projects, at the accepted cost of English headings and markers inside non-English artifacts.

## Alternatives

Because Git commit hashes are cryptographic digests of tree content, a commit cannot contain its own SHA inside a file it commits. Two materially different, viable designs satisfy all locked decisions (recording the approved commit inside the artifact, keeping no approved artifact outside Git, and documenting the frozen contract).

### Option cards

#### Option A — Commit-candidate-then-stamp + inline frozen contract in `workflow.md`

- **Approach:**
  - **Approval commit protocol:** when the user approves in-session, if the artifact (`spec.md`, `plan.md`, or `bug.md`) is untracked or modified, commit only that file first as `C1` (`docs(<id>): finalize <artifact>`, still in its pre-approval status). Then update its header to `Status: approved` and `Approved commit: <C1-short-sha>` and commit only that file as `C2` (`docs(<id>): approve <artifact>`). If the artifact was already cleanly committed at `C1`, only `C2` is needed.
  - **Post-approval change check:** `git diff <C1> -- <artifact>` must touch only the approval header line (`Status` / `Approved commit`, plus `Blocked` / `## Status history` if blocked/resumed); any diff in the contract body invalidates approval.
  - **`blocked` / `cancelled` history:** active block adds `**Blocked:** <reason> · **Return to:** <stage>` to the header (removed on resume) and appends a permanent line to optional `## Status history` (omitted unless `blocked` or `cancelled` is used).
  - **Contract location:** a compact (~25–30 line) "Frozen artifact contract" table directly inside `skills/sdlc-lite/guidelines/workflow.md`.
- **Affected components:** `skills/sdlc-lite/guidelines/workflow.md`, `commands/{spec,plan,bug,code,review}.md`, `templates/{spec,plan,bug}.md`, `README.md`, `docs/index.html`.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-01 through AC-08. Every commit in Git history is schema-valid (`C1` is non-approved without `Approved commit`; `C2` is `approved` with `Approved commit: <C1>`), and `git show <C1>:<path>` is literally the exact text the user reviewed.
- **Benefits:** zero invalid intermediate commits; single source of truth in `workflow.md` (no drift between operational rules and contract doc); no new file to wire into `SKILL.md`'s stage map.
- **Costs and risks:** up to 2 local commits per approval (inside one turn); ~300 extra tokens per stage because `workflow.md` is always loaded.
- **Constraints or conditions:** keep the contract table in `workflow.md` terse so token overhead stays small.
- **Evidence:** `skills/sdlc-lite/SKILL.md` (static stage-to-files map), `skills/sdlc-lite/guidelines/workflow.md`.

#### Option B — Approve-then-stamp + standalone `skills/sdlc-lite/CONTRACT.md`

- **Approach:**
  - **Approval commit protocol:** when the user approves in-session, change `Status` to `approved` and commit the artifact as `C1` (`docs(<id>): approve <artifact>`), then immediately add `Approved commit: <C1-short-sha>` and commit as `C2` (`docs(<id>): record approved commit for <artifact>`).
  - **Post-approval change check:** `git diff <C1> -- <artifact>` touches only the `Approved commit` field (plus `Status history` if blocked/resumed).
  - **`blocked` / `cancelled` history:** same optional `## Status history` section as Option A.
  - **Contract location:** keep only short operational rules in `workflow.md` and place the full frozen contract (states, headers, transitions, paths) in a new standalone `skills/sdlc-lite/CONTRACT.md` not loaded by default in every stage.
- **Affected components:** same as Option A plus new `skills/sdlc-lite/CONTRACT.md`.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-01, AC-03, AC-05–AC-08; partial fit on AC-02/AC-04 because `C1` transiently commits `Status: approved` *without* `Approved commit`, creating a commit in history that violates the approved-artifact schema invariant.
- **Benefits:** slightly lower per-stage token load in `workflow.md`; clean standalone reference file for items 007 and 012.
- **Costs and risks:** `C1` is schema-invalid (`Status: approved` without `Approved commit`); two files (`workflow.md` and `CONTRACT.md`) can drift over time; agents running stages may miss an edge-case header rule if `CONTRACT.md` is not loaded.
- **Constraints or conditions:** requires discipline in every future change to keep `workflow.md` and `CONTRACT.md` synchronized.
- **Evidence:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/guidelines/workflow.md`.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| Every Git commit satisfies header invariants (AC-02) | ✓ | ⚠ |
| Single source of truth / zero contract drift (AC-01, Effective) | ✓ | ⚠ |
| Per-stage token economy (Economical) | ⚠ | ✓ |
| Clean post-approval contract diff check (AC-04) | ✓ | ✓ |
| Fits static `SKILL.md` stage-to-files map (AC-08) | ✓ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** **Option A** (nonbinding). It guarantees every commit in Git history is schema-valid, preserves `C1` as the exact text the user reviewed, and keeps one authoritative contract in `workflow.md` (preventing drift). The accepted tradeoff is ~25–30 extra lines (~300 tokens) in `workflow.md`, which is small compared to the risk of contract drift or an invalid intermediate commit. (Hybrid note: if you prefer Option A's `C1→C2` commit protocol paired with Option B's standalone `CONTRACT.md`, say so and we can combine them.)

**Decision requested:** Resolved on 2026-12-22 — **Option A** chosen; see `## Technical decision`.
