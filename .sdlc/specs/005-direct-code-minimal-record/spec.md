# SPEC — Direct `code` execution with minimal execution record

**ID:** 005-direct-code-minimal-record · **Status:** approved · **Approved commit:** 5215814 · **Date:** 2026-12-22
**Branch:** `feature/005-direct-code-minimal-record`

## Origin

[Item 005 — `code` direto com registro mínimo](../../../sdlc-lite-backlog-de-melhorias.md) from `sdlc-lite-backlog-de-melhorias.md`.

## Need

The current `code` stage (`skills/sdlc-lite/commands/code.md`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/templates/execution.md`) imposes three layers of mandatory overhead that cost more than implementing small or medium tasks:

1. **Mandatory subagent orchestration:** `code` requires `agent=<name>`, asks before acting when omitted, and refuses to run when the agent lacks subagent support unless the user explicitly overrides with `agent=none` after a warning.
2. **Mandatory per-task review inside `code`:** `code` runs a per-task review (by the orchestrator or a `reviewer=<name>` subagent) that re-runs gates and runs up to two correction rounds before marking a task `SUCCESS`, duplicating quality control that belongs to `review`.
3. **Verbose 12-field execution record:** `execution.md` tracks orchestrator/worker slots (`Agent`, `Changed paths`, `Task review`, `Limits`, `Remaining work / next step`, `Run summary`, etc.), duplicating information already tracked by Git and inflating token cost for both `code` and `review`.

Desired outcome: the session agent implements directly by default with zero subagent ceremony and no per-task review inside `code`, recording only a minimal 5-field `execution.md` anchored to Git commits that gives `review` everything it needs to run immediately without asking questions.

## Scope

- **Included (locked decisions):**
  - **Direct execution by default; optional subagents:** the session agent implements tasks directly. Subagents are started **only** when explicitly requested by the user (e.g., `agent=<name>`). `agent=` is no longer mandatory, and the `agent=none` override/warning flow is removed. When `agent=<name>` is explicitly provided, `code` still verifies subagent capability and agent availability (refusing or asking rather than silently falling back).
  - **No per-task review inside `code`:** remove the per-task review step (gate re-run, up to two correction rounds) and the `reviewer=<name>` parameter from `code`, `SKILL.md`, `execution.md`, `README.md`, and `docs/index.html`. Quality auditing belongs to `review`.
  - **Minimal 5-field `execution.md` (fixed English structural headings and markers per `workflow.md`):**
    1. **References:** approved spec/contract commit (`Approved commit` from `spec.md`, `plan.md`, or `bug.md`), starting commit (`Base commit`), and delivery commits (task commit SHAs, `wip(...)` commit when `PENDING`, or `none` with `commit=no`).
    2. **Checks:** each check actually run — command, result (`pass | fail | not run`), exit code (`<int>` or `n/a` when `not run`), and a short failure summary **only on `fail`** (omitted on `pass`).
    3. **Acceptance criteria:** covered (`AC-XX`…) and pending (`AC-XX`… or `None`).
    4. **Spec deviations:** concrete deviations from the approved contract (including implementation-level `D-NN` decisions if any), or `None`.
    5. **Pending items:** remaining work, blockers, or upstream deficiencies (naming the target upstream stage), or `None`.
  - **Point to Git, never copy diffs or full command output:** `execution.md` references commit hashes and never embeds diffs or full command logs.
  - **Never fabricate checks:** never record a check that did not run as `pass`; if a required check could not run, record it explicitly as `not run` with exit code `n/a`.
  - **Respect the frozen contract in `skills/sdlc-lite/guidelines/workflow.md`:** keep all canonical `.sdlc/` paths, `Status` values, `C1 → C2` approval verification, post-approval contract-edit invalidation, `blocked`/`cancelled` refusals, and fixed English structural markers intact; document the 5 frozen `execution.md` body fields in `workflow.md`'s frozen contract section (completing the extension reserved to item 005).
  - **Minimal `review` consumer alignment:** update `skills/sdlc-lite/commands/review.md` and `skills/sdlc-lite/templates/review.md` so `review` reads the new 5-field `execution.md` (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`) and drops references to removed V1 fields (`Task review`, `Changed paths`, separate `Decisions` / `Upstream deficiency` fields), enabling `review` to run right after `code` without asking anything.
  - **Documentation alignment:** update `skills/sdlc-lite/SKILL.md`, `README.md`, and `docs/index.html` to reflect direct `code` execution, optional `agent=<name>`, removal of `reviewer=<name>` and task review, and the 5-field `execution.md`.
- **Out of scope:**
  - Automated Git evidence collection (`sdlc evidence` CLI — deferred to item 007).
  - Adding `review.md`'s separate `Result: pass | changes_requested | blocked` field, out-of-scope diff detection, and self-review disclosure (deferred to item 006).
  - Rules against leftover tests (deferred to item 011).
  - Changing upstream approval states, `C1 → C2` approval commits, or `.sdlc/` paths frozen in item 004.
- **Constraints and baseline:**
  - Must remain project-agnostic and multi-agent compatible (Markdown instructions and Git only; see `.sdlc/implementation.md`).
  - Must preserve the static stage-to-files map in `skills/sdlc-lite/SKILL.md` (item 002) and local-only task commits (`commit=no` disables them; `code` never pushes and never sweeps pre-existing user changes).
  - **Alignment with SDLC Lite's four values (explicit tradeoffs):**
    - *Agile (gain):* eliminates the mandatory `agent=` prompt/refusal, removes per-task review rounds, and lets a single `code` invocation implement directly.
    - *Economical (gain):* removes subagent briefing/duplication overhead on routine tasks, removes redundant gate re-runs during task review, and shrinks `execution.md` to 5 compact Git-anchored fields.
    - *Efficient (gain):* avoids copying diffs or command logs into Markdown and gives `review` a concise, structured handoff that needs zero follow-up questions.
    - *Effective (tradeoff — temporary gap until item 006):* removing per-task review inside `code` shifts all independent verification (including out-of-scope change detection and self-review visibility) to `review`. Because item 006 (`review` with objective result, out-of-scope check, and self-review label) immediately follows item 005, this temporary gap is accepted and explicitly bounded; `code` still enforces its upstream contract gate, TDD/verification checks, write-path boundaries, and honest reporting of `fail` / `not run` checks.

## Acceptance criteria

- **AC-01 (Direct execution default and optional subagents):** given an approved `spec.md` (with inline `Tasks` or `plan.md`) or `bug.md`, when the user runs `code <scope>` without `agent=<name>`, then the session agent implements the scope directly without asking for an agent, without refusing for lack of subagent support, and without emitting an `agent=none` warning. When the user explicitly passes `agent=<name>`, `code` verifies subagent capability and agent existence (refusing or asking if unavailable/unknown) and delegates to workers.
- **AC-02 (No per-task review inside `code`):** given `skills/sdlc-lite/commands/code.md`, `SKILL.md`, `templates/execution.md`, `README.md`, and `docs/index.html`, when inspecting the `code` procedure and parameters, then `reviewer=<name>`, per-task review gate re-runs, and per-task correction rounds are completely removed.
- **AC-03 (Minimal 5-field `execution.md` contract):** given a `code` execution (feature task, `all`, bug task, or Review correction), when `execution.md` is written, then it uses fixed English structural headings and markers containing exactly the 5 required fields: (1) `References` (approved spec/contract commit, base commit, delivery commits), (2) `Checks` (command, `pass | fail | not run`, exit code, failure summary only on `fail`), (3) `Acceptance criteria` (covered and pending), (4) `Spec deviations` (or `None`), and (5) `Pending items` (or `None`). No diff or full command output is copied into `execution.md`, and no unrun check is ever recorded as `pass`.
- **AC-04 (Frozen contract preservation):** given `skills/sdlc-lite/guidelines/workflow.md`, when inspecting the frozen contract table, then all canonical `.sdlc/` paths, `Status` values, `C1 → C2` approval rules, post-approval invalidation, `blocked`/`cancelled` handling, and fixed English structural markers from item 004 remain intact, and the 5 `execution.md` body fields are documented as item 005's completed extension.
- **AC-05 (Review runs immediately without asking):** given a test feature implemented directly via `code` without subagents, when `review` runs immediately afterward using only the approved `spec.md`, `execution.md`, and Git history, then `review` has all references, check results, criteria coverage, deviations, and pending items needed to complete the audit without asking the user any clarifying questions and without referencing removed V1 fields (`Task review`, `Changed paths`, separate `Decisions`/`Upstream deficiency`).
- **AC-06 (Preserved safety invariants & security gate):** given the updated skill instructions, when running `python3 tools/skill-security-gate.py`, then the SkillSpector `2.14.0` gate passes with zero unapproved findings, and all preserved invariants hold (upstream `Status: approved` + `Approved commit` + post-approval diff verification, local-only task commits with `commit=no` support, no sweeping pre-existing user changes, no editing upstream SDLC artifacts, and static `SKILL.md` stage-to-files map).
- **AC-07 (Append-preserving updates across subsequent runs):** given an existing `execution.md` from a prior run, when a subsequent `code` run executes (a new task, a retry attempt, or a Review correction), then previously recorded rows in `Checks` and previously listed commits in `References` are preserved intact, while `Acceptance criteria`, `Spec deviations`, and `Pending items` are updated to reflect the current state.

## Impacts and verifications

- **Risk triggers:** public contract change (changes `code` CLI parameter contract by making `agent=<name>` optional and removing `reviewer=<name>`/`agent=none`, and freezes the 5-field `execution.md` body schema consumed by `review` and item 007's `sdlc evidence`).
- **Affected files, consumers, and contracts:**
  - `skills/sdlc-lite/commands/code.md` (direct execution default, optional `agent=<name>` delegation, removal of `reviewer=<name>` and task review, new 5-field `execution.md` recording).
  - `skills/sdlc-lite/templates/execution.md` (5-field minimal execution record template with fixed English structural markers).
  - `skills/sdlc-lite/guidelines/workflow.md` (update frozen contract table to document the 5 `execution.md` body fields owned by item 005).
  - `skills/sdlc-lite/SKILL.md` (update `code` invocation syntax, dispatch table, and Flows summary).
  - `skills/sdlc-lite/commands/review.md` and `skills/sdlc-lite/templates/review.md` (align consumer references to the 5-field `execution.md`, removing `Task review` / `Changed paths` / old V1 field names).
  - `README.md` and `docs/index.html` (align public documentation with direct `code` execution and 5-field `execution.md`).
  - Consumers: every project using SDLC Lite, plus upcoming items 006 (`review` objective result) and 007 (`sdlc evidence`).
- **Applicable verification gate:** `python3 tools/skill-security-gate.py` (mandatory SkillSpector `2.14.0` static security gate per `.sdlc/project-context.md` and `.sdlc/implementation.md`), manual consistency, link, and diff review across all modified files, plus an end-to-end walkthrough implementing a test feature directly without subagents and running `review` immediately afterward against the resulting `execution.md` and Git commits.

## Technical decision

- **Decision (2026-12-22):** **Option A — Unified 5-section `execution.md` per workflow folder (Git history preserves earlier attempts).**
  - `execution.md` uses a compact header (`ID`, `Mode: direct | subagent (<name>)`, `Status: PENDING | SUCCESS`) and the 5 fixed English top-level sections once per feature/bug folder: `## References`, `## Checks`, `## Acceptance criteria`, `## Spec deviations`, and `## Pending items`.
  - On subsequent runs (new task, retry attempt, or Review correction), previously listed delivery commits in `## References` and previously recorded rows in `## Checks` are preserved (append-only); `## Acceptance criteria`, `## Spec deviations`, and `## Pending items` are updated in place to reflect the current state (AC-07).
  - When optional subagents (`agent=<name>`) are explicitly requested, workers write only within their declared implementation write paths and return a structured report; only the session agent updates `execution.md`.
- **Rationale and accepted tradeoffs:** Aligns with "registro mínimo" and "aponta para o Git", minimizes token spend across multi-task and correction runs (Economical), gives `review` a single authoritative handoff without reconciling repeated blocks (Efficient), avoids concurrent write conflicts on `execution.md`, and provides a clean target schema for item 007's `sdlc evidence`. Accepted tradeoff: earlier superseded snapshots of `Acceptance criteria`, `Spec deviations`, and `Pending items` live in Git commit history rather than duplicated inline in Markdown.

## Alternatives

All primary product decisions for item 005 are locked. Because this item changes the public `execution.md` contract consumed by `review` (item 006) and `sdlc evidence` (item 007), two materially different, viable layouts exist for organizing the 5 fields in `execution.md` across multi-task runs, retries, and Review corrections.

### Option cards

#### Option A — Unified 5-section `execution.md` per workflow folder (Git history preserves earlier attempts)

- **Approach:** `execution.md` has a compact header (`**ID:** NNN-name · **Mode:** direct | subagent (<name>) · **Status:** PENDING | SUCCESS`) and the 5 top-level English sections **once** per feature/bug folder:
  - `## References` (`Approved commit`, `Base commit`, `Delivery commits` listing `<ID>: <short-sha | wip <short-sha> | none> (<SUCCESS | PENDING>)`)
  - `## Checks` (Markdown table: `Task | Command | Result | Exit code | Failure summary`, with `Result` in `pass | fail | not run` and `Failure summary` filled only on `fail`; new runs append rows)
  - `## Acceptance criteria` (`Covered: AC-XX, ... | None` and `Pending: AC-XX, ... | None`)
  - `## Spec deviations` (`None` or concise bullets, including any `D-NN` implementation decisions)
  - `## Pending items` (`None` or concise bullets of open tasks, blockers, or upstream deficiencies)
  When optional subagents (`agent=<name>`) run in parallel waves, workers edit only their declared implementation paths and return a structured report; only the session agent updates `execution.md`, avoiding concurrent write conflicts.
- **Affected components:** `skills/sdlc-lite/commands/code.md`, `templates/execution.md`, `guidelines/workflow.md`, `SKILL.md`, `commands/review.md`, `templates/review.md`, `README.md`, `docs/index.html`.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-01 through AC-06. Gives `review` a single authoritative view of all 5 fields with zero reconciliation across entries, and matches item 007's `sdlc evidence` design directly.
- **Benefits:** lowest token footprint per feature (Economical); zero repetition of `Approved commit`, `Base commit`, or `Acceptance criteria` across tasks/retries; `review` reads one unified state without merging multiple blocks (Efficient); eliminates parallel worker write contention on `execution.md`; clean target for `sdlc evidence` (item 007).
- **Costs and risks:** updating sections in-place relies on Git commit history (`docs(<id>): record execution`) rather than inline append-only blocks to inspect earlier superseded attempts.
- **Constraints or conditions:** on subsequent tasks or correction rounds, `code` must preserve earlier task delivery commits and check rows rather than silently erasing them.
- **Evidence:** `skills/sdlc-lite/guidelines/workflow.md` (Frozen artifact contract), `sdlc-lite-backlog-de-melhorias.md` (items 005, 006, 007).

#### Option B — Append-only per-task attempt entries, each repeating the 5 fields

- **Approach:** Preserve V1's append-only attempt layout (`## TNNN-01 — <title> (attempt 1)`), replacing each entry's 12 V1 fields with the 5 new fields (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`) plus a `Run summary` for `all` runs.
- **Affected components:** same files as Option A.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-01, AC-02, AC-04, AC-06; partial fit on AC-03/AC-05 and SDLC Lite's Economical/Efficient values because repeating all 5 fields per task and per retry duplicates `Approved commit`, `Base commit`, and `Acceptance criteria` across entries and forces `review` to reconcile multiple entries to determine the active state.
- **Benefits:** full attempt-by-attempt history remains inline inside `execution.md` without consulting `git log`; structurally closer to V1's slot model.
- **Costs and risks:** grows linearly with tasks and retries (weighs against Economical); `review` must reconcile multiple `Acceptance criteria` and `Pending items` lists (weighs against Efficient); harder for item 007's `sdlc evidence` to populate deterministically.
- **Constraints or conditions:** requires an explicit precedence rule that later entries supersede earlier `Acceptance criteria` and `Pending items` lists.
- **Evidence:** `skills/sdlc-lite/templates/execution.md` (current V1 layout), `skills/sdlc-lite/commands/review.md`.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| Minimal token footprint across multi-task / retry runs (Economical) | ✓ | ⚠ |
| Single authoritative handoff for `review` without reconciliation (AC-05, Efficient) | ✓ | ⚠ |
| Clean target schema for `sdlc evidence` in item 007 (Efficient) | ✓ | ⚠ |
| Inline attempt history inside `execution.md` without `git log` | ⚠ | ✓ |
| Zero concurrent write conflicts when optional subagents run in waves | ✓ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** **Option A** (nonbinding). It aligns directly with "registro mínimo" and "aponta para o Git", minimizes token spend (Economical), gives `review` a single authoritative 5-field handoff without reconciling repeated entries (Efficient), and provides a deterministic single-document structure for item 007's `sdlc evidence`. The accepted tradeoff is relying on Git history for earlier superseded attempts instead of duplicating blocks inline in Markdown.

**Decision requested:** Resolved on 2026-12-22 — **Option A** chosen (with `AC-07` added to guarantee preservation of prior `References` commits and `Checks` rows across subsequent runs); see `## Technical decision`.

## Tasks

- **T005-01 — Redesign `code`, `execution.md`, `workflow.md`, and `SKILL.md` for direct execution and the 5-field minimal record.**
  - **Criteria:** AC-01, AC-02, AC-03, AC-04, AC-06, AC-07
  - **Write paths:** `skills/sdlc-lite/commands/code.md`, `skills/sdlc-lite/templates/execution.md`, `skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/SKILL.md`
  - **Acceptance:** given the updated core skill files, when inspecting `code.md`, `templates/execution.md`, `workflow.md`, and `SKILL.md`, then direct execution by the session agent is the default, `agent=<name>` is optional (still validating capability/existence when explicitly passed), `agent=none` override and `reviewer=<name>` / per-task review are removed, `execution.md` uses Option A's unified 5-section English structure (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`) preserving prior `References` commits and `Checks` rows across subsequent runs while updating `Acceptance criteria`, `Spec deviations`, and `Pending items` to the current state, no diffs or full command outputs are copied, unrun checks are never marked `pass`, and all item 004 frozen contract invariants remain intact.
  - **Test:** grep check verifying zero residual references to mandatory `agent=`, `agent=none`, `reviewer=`, or per-task `Task review` in `skills/sdlc-lite/{SKILL.md,commands/code.md,templates/execution.md,guidelines/workflow.md}`, and verifying all 5 frozen section headings (`## References`, `## Checks`, `## Acceptance criteria`, `## Spec deviations`, `## Pending items`) and `pass | fail | not run` markers are defined.
  - **Gate:** `python3 tools/skill-security-gate.py` plus manual diff and cross-file consistency check.

- **T005-02 — Align `review`, `README.md`, and `docs/index.html` with direct `code` and the 5-field `execution.md`.**
  - **Criteria:** AC-02, AC-05, AC-06
  - **Write paths:** `skills/sdlc-lite/commands/review.md`, `skills/sdlc-lite/templates/review.md`, `README.md`, `docs/index.html`
  - **Acceptance:** given the updated review instructions and public documentation, when inspecting `commands/review.md`, `templates/review.md`, `README.md`, and `docs/index.html`, then `review` consumes the 5-field `execution.md` (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`) without referencing removed V1 fields (`Task review`, `Changed paths`, separate `Decisions`/`Upstream deficiency`), public docs accurately reflect direct `code` execution, optional `agent=<name>`, removal of `reviewer=` and per-task review, and the 5-field `execution.md`, and no item 006 features (`Result: pass | changes_requested | blocked`, out-of-scope diff check, self-review label) are prematurely added.
  - **Test:** grep check verifying zero residual references to `Task review`, `reviewer=`, `agent=none`, or mandatory `agent=` across `skills/sdlc-lite/commands/review.md`, `skills/sdlc-lite/templates/review.md`, `README.md`, and `docs/index.html`.
  - **Gate:** `python3 tools/skill-security-gate.py` plus manual diff and link/consistency check across all modified files.

- **T005-03 — Validate end-to-end direct `code` → `review` handoff on an isolated test feature.**
  - **Criteria:** AC-01, AC-03, AC-05, AC-06, AC-07
  - **Write paths:** none in repository (isolated temporary Git repo outside the workspace; evidence recorded in `.sdlc/specs/005-direct-code-minimal-record/execution.md`)
  - **Acceptance:** given an isolated temporary Git project with an approved `spec.md` (`C1 → C2` committed), when running direct `code` without subagents across an initial task and a subsequent task/retry (or Review correction) and then running `review` immediately afterward, then `execution.md` contains the 5 frozen fields with Git commit references, preserves prior `References` commits and `Checks` rows while updating `Acceptance criteria`, `Spec deviations`, and `Pending items` to the current state, never copies diffs or full command outputs, never marks an unrun check as `pass`, and gives `review` everything needed to complete the audit without asking the user any questions.
  - **Test:** end-to-end walkthrough in a temporary Git repository outside the workspace verifying `git log`, `git diff`, `execution.md` before and after a subsequent run, and `review.md` completion without clarifying questions.
  - **Gate:** `python3 tools/skill-security-gate.py` and verification that the repository working tree has no leftover temporary files.
