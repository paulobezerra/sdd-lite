# SDD Lite workflow

Shared core rules applied by every stage. Paths here are relative to this skill; project artifacts live under `.sdd/` in the user's repository, except an enabled backlog may retain a documented active path elsewhere inside that repository.

## Flows

There are two flows. Each execution performs only the requested step.

- **Feature:** **Spec → Plan (optional) → Code → Review**, followed by **Code → Review** for corrections. A feature folder holds `spec.md`, optional `plan.md` (only for multiple tasks with dependencies or execution waves), `execution.md`, and `review.md`, plus optional `pocs/` records from Spec and optional `pr.md` from feature Review when enabled.
- **Bug:** **Bug → Code → Review**, for a pinpoint defect that needs no product decision, risk trigger, POC, or cross-cutting change. A bug folder holds `bug.md`, `execution.md`, and `review.md`. It exists to save tokens and steps, so do not add spec or plan files to a bug.

`code` and `review` serve both flows. The ID prefix (`T…` = feature task, `B…` = bug task) or the folder tells them which.

## Project knowledge and multi-agent premise

`init` creates two project-level artifacts that hold everything project-specific: `.sdd/project-context.md` (purpose, stack, structure, commands, authorization limits, artifact language), which every command reads first, and `.sdd/implementation.md` (verified implementation conventions: boundaries, contracts, security, data, testing), which `spec`, `plan`, `bug`, `code`, and `review` also read. Conventions marked `assumption` are not enforced. Re-run `init` to refresh them; change a project rule there, never inside a feature or bug artifact. This skill contains no project-specific rules.

The executable procedures and stage-exclusive rules live in [commands](../commands/). [Guidelines](.) define shared rules and [templates](../templates/) define artifacts. Change workflow behavior here and in the relevant command; project-specific adapters must not duplicate rules.

**Multi-agent premise:** SDD Lite must work with any agent that can read repository commands and artifacts. Do not implement workflow rules only through hooks, plugins, session state, or agent-specific commands. Adapters may improve discovery, but cannot be the only way to enforce a rule, record a decision, or verify a gate.

## Frozen artifact contract

Canonical `.sdd/` paths, headers, `Status` values, and transitions are frozen here as the single source of truth (no standalone `CONTRACT.md` is added).

| Artifact / path | `Status` values | Required metadata & valid transitions |
|---|---|---|
| `.sdd/specs/NNN-name/spec.md` | `proposed` \| `decision pending` \| `approved` \| `blocked` \| `cancelled` | `Approved commit: <sha>` when `approved`; `Blocked: <reason> · Return to: <stage>` when `blocked`; optional `## Status history`. `proposed` ↔ `decision pending` → `approved`; active ↔ `blocked`; any → `cancelled`; contract edit reverts `approved` → `proposed`/`decision pending`. |
| `.sdd/specs/NNN-name/plan.md` | `open` \| `approved` \| `blocked` \| `cancelled` | `Approved commit: <sha>` when `approved`; `Blocked: <reason> · Return to: <stage>` when `blocked`; optional `## Status history`. `open` → `approved`; active ↔ `blocked`; any → `cancelled`; contract edit reverts `approved` → `open`. |
| `.sdd/bugs/NNN-name/bug.md` | `open` \| `approved` \| `blocked` \| `cancelled` | `Approved commit: <sha>` when `approved`; `Blocked: <reason> · Return to: <stage>` when `blocked`; optional `## Status history`. `open` → `approved`; active ↔ `blocked`; any → `cancelled`; contract edit reverts `approved` → `open`. |
| `.sdd/specs/NNN-name/review.md`, `.sdd/bugs/NNN-name/review.md` | `open` \| `corrections pending` \| `complete` | Header `Result: pass \| changes_requested \| blocked`, `Self-review: yes \| no \| unknown` (never inferred), and one-line `Verdict`; `R-NN` `Severity: critical \| major \| minor` (item 006). `open` → `corrections pending` ↔ `complete` (or `open` → `complete`). `Result: pass` completes the audit only and awaits final user acceptance. |
| `.sdd/specs/NNN-name/pocs/POC-NN-slug.md` | `proposed` \| `authorized` \| `declined` \| `concluded` | `proposed` → `authorized` → `concluded`, or `proposed` → `declined`. |
| `.sdd/project-context.md`, `.sdd/implementation.md`, `.sdd/backlog.md` | — | Project-level context, conventions, and default backlog path. |
| `.sdd/specs/NNN-name/execution.md`, `.sdd/bugs/NNN-name/execution.md` | `PENDING` \| `SUCCESS` | Header `Mode: direct \| subagent (<name>)` and 5 frozen body sections (item 005): `## References`, `## Checks` (`pass \| fail \| not run`), `## Acceptance criteria`, `## Spec deviations`, `## Pending items`. Append-preserving on `## References` commits and `## Checks` rows; edits here never invalidate approval. |
| `.sdd/specs/NNN-name/pr.md` | — | Optional feature PR draft created by feature Review when enabled. |

- **Return stages:** `<stage>` in `Blocked: <reason> · Return to: <stage>` must be one of `spec | plan | bug | code | review`.
- **Fixed English structural markers:** All artifact section headings, header keys, `Status` values, and structural markers (`Status`, `Approved commit`, `Blocked`, `Return to`, `Mode`, `Result`, `Self-review`, `Verdict`, `Severity`, `References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`, `PENDING`, `SUCCESS`, `pass`, `fail`, `not run`, `changes_requested`, `blocked`, `yes`, `no`, `unknown`, `critical`, `major`, `minor`, `AC-XX`, `Risk triggers`, `Open items`, `Status history`, `TNNN-XX`, `BNNN-XX`, `R-NN`, `P-NN`, `D-NN`, etc.) stay fixed in English across every project for machine readability. Only prose content uses the project's configured artifact language.
- **Planned non-breaking extensions:** item 007 adds tool-generated `.sdd/index.md`; item 009 replaces `.sdd/backlog.md` with `.sdd/backlog/<front>.md`. (Item 005's 5-section `execution.md` body contract and item 006's `review.md` `Result`/`Self-review`/`Severity` contract are now frozen above.)

## Immutable inputs and approval contract

Earlier decisions are not rewritten by later stages: **Plan does not change Spec; Code does not change Spec, Plan, Bug, or Review; Review does not change Spec, Plan, or Bug.**

If the current step finds a conflict, gap, or later decision that contradicts an input, record it **in the current step's artifact**: source, divergence, impact, and rationale. Obtain the user's explicit approval before treating a changed contract as current; represent approval only with that artifact's `Status` and `Approved commit`.

**No self-approval:** For `spec.md`, `plan.md`, and `bug.md`, the header `Status` is the only approval state. Before approval, use a non-approved value (`proposed`, `decision pending`, or `open`). The agent must **never** set `Status: approved` without explicit user approval in the current session. Silence, a technical choice, a clarification, or a request to run a downstream command (`plan`, `code`, `review`) is never approval; refuse to approve and block downstream execution.

**Approval commit protocol (`C1 → C2`):** When the user explicitly approves a completed `spec.md` (with no `Open items`), `plan.md`, or `bug.md` (with `Open decisions: None`) in the current session:
1. If the artifact is untracked or modified, stage and commit **only** that file locally in its pre-approval state as `C1` (`docs(<id>): finalize <artifact>`), never sweeping unrelated changes. If it is already cleanly committed at `C1`, reuse that commit.
2. Update only its header to `Status: approved` and `Approved commit: <C1-short-sha>` (do not add approval prose, name/date, quotation, or separate approval log), then stage and commit **only** that file locally as `C2` (`docs(<id>): approve <artifact>`). Never push. Every commit stays schema-valid and no approved artifact is left untracked or dirty in `git status`.

**Post-approval contract-edit invalidation:** Before `plan`, `code`, or `review` proceeds against an approved `spec.md`, `plan.md`, or `bug.md`, verify `Status: approved`, a valid `Approved commit: <C1-short-sha>`, and `git diff <C1-short-sha> -- <artifact>`. If the diff shows any change outside approval, `Blocked`, or `## Status history` metadata (i.e., any edit in the contract body), revert `Status` to its pre-approval value (`proposed` / `decision pending` / `open`), clear `Approved commit`, and block downstream stages (`plan`, `code`) until the user explicitly re-approves the updated contract. Edits only in `execution.md` do not invalidate approval.

**`blocked` and `cancelled` states:**
- Transitioning an artifact to `Status: blocked` requires a reason and a return stage (`spec | plan | bug | code | review`): add `Blocked: <reason> · Return to: <stage>` to the header and append a permanent entry to optional `## Status history` (omitted unless `blocked` or `cancelled` is used). Downstream stages refuse to proceed while `blocked`. On resume after the blocker clears, remove the active `Blocked` header line, restore the appropriate `Status` (preserving `approved` and `Approved commit` if the contract body did not change, or returning to its pre-approval state if edited), and continue from the recorded return stage without erasing `## Status history`.
- Transitioning an artifact to `Status: cancelled` preserves the cancellation reason in `## Status history` (removing any active `Blocked` header line). Downstream stages (`plan`, `code`, `review`) refuse to execute against a `cancelled` artifact.

Before Plan or the first Code task, require the previous delivery artifact to have `Status: approved` with an intact `Approved commit`: Spec → Plan, Plan → Code (or Spec → Code directly when no `plan.md` exists), and Bug → Code. Do not ask for another approval when `Status` is already `approved` and intact; preserve independent technical prerequisites and dependencies. Spec and Bug start their lifecycles and require no prior approval. **Code does not require approval for every task.**

**User-authorized exceptions:** do not use an SDD Lite preference or stage to block an explicit request. For any request that breaks the workflow, explain the rule, why the recommended path protects quality, and the concrete risk of the exception. If the user explicitly insists, proceed within the authorized scope and state in the delivery that the workflow was broken with their authorization. Do not invent validation, choices, tests, or passed gates; keep unproven items pending and describe the real limitation. This does not authorize destructive operations or waive restrictions outside SDD Lite.

## Context guidance and request scope

The README and public documentation may recommend starting a command in a new chat or after clearing context. This is advice only. Procedures must not inspect whether conversation context is clean, infer it from execution records or other artifacts, warn or ask permission based on it, or record an isolation exception. If conversation history is unclear, proceed using the current request and repository artifacts. Accept a user's correction about their chat without recording an exception. Artifact approval and dependency gates remain independent and must still be enforced.

By default, perform only the command or Code task the user requested. An explicit request may cover multiple commands, multiple Code IDs, or all tasks in a Spec or Plan; then work in dependency order and preserve every stage gate. Completing one step or task alone never authorizes the next.

## Stage write boundaries

- **Init** may write `.sdd/project-context.md` and `.sdd/implementation.md`, and initialize an enabled project backlog at its effective in-project path (default `.sdd/backlog.md`) if needed, preserving existing backlog content and creating no feature PR draft.
- **Spec, Plan, Bug, and Review** may write only their stage-owned artifact(s) within `.sdd/specs/` or `.sdd/bugs/`. Spec also owns `pocs/` records and local `poc/…` branches under its conditional POC policy; only feature Review may write the optional `pr.md` alongside its audit when enabled.
- **Code** may edit implementation files in its approved task scope and may update only its workflow folder's `execution.md` among SDD artifacts.

Preserve each stage's approval and dependency rules.

## Change policy and economy

- Do not create a PR, commit, publish, send messages, change a remote environment, or deploy without an explicit request. The only exceptions are Code's local task commits (see [commands/code.md](../commands/code.md)) and `C1 → C2` local approval commits for `spec.md`, `plan.md`, and `bug.md`; neither ever pushes or sweeps pre-existing user changes into a commit. No destructive operations (database reset, volume cleanup, force operations, file deletion) without authorization and target verification.
- Do not add credentials, a real `.env`, tokens, sensitive logs, or dumps to the repository. Verify need, compatibility, and support and report the decision before adding any dependency. Do not start subagents or automated loops without explicit authorization.
- If a Spec or bug diagnosis conflicts with code, identify the conflict, explain it, and propose the smallest change; do not silently fix everything at once. Do not ask for details already present in the artifacts.
- Work on a bounded task; locate with search tools before opening large files; do not read vendored or generated directories, lock files, or `.git` in full; avoid cosmetic edits outside scope and keep formatting-only diffs separate; do not repeat passed checks without a change; say when a test was not run.
