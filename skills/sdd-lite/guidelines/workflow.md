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

## Immutable inputs and approval contract

Earlier decisions are not rewritten by later stages: **Plan does not change Spec; Code does not change Spec, Plan, Bug, or Review; Review does not change Spec, Plan, or Bug.**

If the current step finds a conflict, gap, or later decision that contradicts an input, record it **in the current step's artifact**: source, divergence, impact, and rationale. Obtain the user's explicit approval before treating a changed contract as current; represent approval only with that artifact's `Status`.

For Spec, Plan, and Bug, the artifact header `Status` is the only approval state. Before approval, use a non-approved value (`proposed`, `decision pending`, or `open`). When the user explicitly approves the completed artifact, change only its `Status` to `approved`; do not add approval prose, a separate field, name/date, quotation, history, or log. A technical choice, silence, clarification, or request for the next command is not approval.

Before Plan or the first Code task, require the previous delivery artifact to have `Status: approved`: Spec → Plan, Plan → Code (or Spec → Code directly when no `plan.md` exists), and Bug → Code. Do not ask for another approval when `Status` is already `approved`; preserve independent technical prerequisites and dependencies. Spec and Bug start their lifecycles and require no prior approval. **Code does not require approval for every task.**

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

- Do not create a PR, commit, publish, send messages, change a remote environment, or deploy without an explicit request. The one exception is Code's local task commits (see [commands/code.md](../commands/code.md)); Code never pushes. Never sweep pre-existing user changes into a commit. No destructive operations (database reset, volume cleanup, force operations, file deletion) without authorization and target verification.
- Do not add credentials, a real `.env`, tokens, sensitive logs, or dumps to the repository. Do not add dependencies without checking need, compatibility, and support, and reporting the decision. Do not start subagents or autonomous loops without explicit authorization.
- If a Spec or bug diagnosis conflicts with code, identify the conflict, explain it, and propose the smallest change; do not silently fix everything at once. Do not ask for details already present in the artifacts.
- Work on a bounded task; locate with search tools before opening large files; do not read vendored or generated directories, lock files, or `.git` in full; avoid cosmetic edits outside scope and keep formatting-only diffs separate; do not repeat passed checks without a change; say when a test was not run.
