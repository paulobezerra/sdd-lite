# SDD Lite · Code

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

Code implements Plan (`TNNN-XX`), Bug (`BNNN-XX`), or Review (`R-NN`/`P-NN` in `review.md`) work via a **tech-lead orchestrator** and **workers** (one subagent per task). Read `.sdd-lite/project-context.md` (if missing, suggest `$sdd-lite init`), `.sdd-lite/implementation.md`, [workflow](../guidelines/workflow.md), and [quality](../guidelines/quality.md). Spec/Bug defines the target; code and tests show the baseline.

## 1. Parameters and subagent check

1. **Parse:**
   - **Scope:** `<task ID>` (`TNNN-XX`/`BNNN-XX`), `all [target]` (`all` alone when folder is unambiguous), `corrections <target>`, or single `R-NN`/`P-NN` with target.
   - **`agent=<name>`:** worker subagent type/model, or `agent=none` for sequential self-execution.
   - **`reviewer=<name>`** (optional): task-review subagent (default: orchestrator decides).
   - **`commit=no`** (optional): disables all local commits for this run.
2. **Pre-write gates:** If scope or `agent` is missing/ambiguous, ask before writing anything (list eligible items, known subagents if enumerable, and `agent=none` with its cost: no parallelism, growing context). Verify subagent capability and that `<name>` exists before any write: if incapable, stop with options (capable agent or `agent=none`); if unknown, list alternatives and ask. Never fall back silently.
3. **Authorization & `agent=none`:** `agent=<name>` authorizes subagents; `all`/`corrections` authorizes multi-task runs (a single ID authorizes only that ID). On `agent=none` (or user insistence), warn about lost parallelism and growing context, run sequentially as worker (sections 3–5), and record `Agent: none (orchestrator, user-authorized)`.

## 2. Scope resolution and slot setup (orchestrator)

1. **Resolve folder & resume-first:** Use `.sdd-lite/specs/NNN-name/execution.md` (`T…`) or `.sdd-lite/bugs/NNN-name/execution.md` (`B…`; corrections use the `review.md` folder). If an ID's latest entry is `PENDING` due to interruption (`Limits: Interrupted`) or remaining implementation work, resume it first as a new appended attempt. A task `PENDING` for an **Upstream deficiency** does not block unrelated tasks; resume it only after its named artifact is re-approved. Otherwise use the supplied ID or pick the first open eligible task/correction. State the ID, linked IDs, and observable expected result.
2. **Approval & prerequisites:** Require `Status: approved` on both unified `spec.md` and `plan.md` (spec) or on `bug.md` (bug) before the first Code task (not re-asked per iteration). Verify prerequisite completion in `execution.md` **and** in code, diff, and checks (status alone is insufficient); if unready, explain the dependency and stop. Compare the approved contract with code, tests, and consumers; route product/scope/tech/credential gaps to **Upstream deficiency** (section 4), keeping the task `PENDING` while multi-task runs continue.
3. **Write paths & user-work guard:** Identify declared write paths (Plan **Write paths**, or Bug task contract; for legacy tasks without them, derive from Scope and log as `D-NN`). With commits enabled, run `git status --porcelain -- <declared paths>` and stop/ask if any declared path has uncommitted user changes. With `commit=no`, inspect the diff and separate pre-existing changes.
4. **Pre-create slot & brief:** Append a `PENDING` entry to `execution.md` using [the execution template](../templates/execution.md) (`Agent`, `Commit: none`, `Decisions: None`, `Task review: pending`, `Upstream deficiency: None`, linked IDs, `Changed paths: none`, checks not yet run, `Limits: Interrupted` replaced on finish, remaining work; do not copy acceptance text). Delegate one task with a brief containing: artifact paths, task ID and slot, declared write paths, approved credentials/permissions (no secret values), `project-context.md` limits, blocker policy (section 4), and commit rule (section 3).

## 3. Worker mode (one task only)

Workers never ask for parameters, start subagents, or touch other tasks/slots/SDD artifacts.

1. **TDD & conventions:** Write a failing test first for new/corrected behavior; characterize existing behavior before refactoring; make the smallest passing change, then refactor green (for docs/config-only work, use an error-detecting check, not a tautological test). Follow `.sdd-lite/implementation.md` (if a task requires breaking a convention, record an **Upstream deficiency** and leave `PENDING`). Complete the vertical slice and affected consumers; preserve external contracts/existing data (use new migrations; never reset DB, force-rollback, or clean volumes without explicit authorization and target verification); verify integration boundaries (API/auth, persistence/transactions, client, deployment).
2. **Checks & test cleanup:** Run focused checks; distinguish task regressions, pre-existing failures, and environment blocks with evidence. Fix in-scope issues and complete all recoverable work. Before finishing a spec task, delete any passing implementation-only tests added by that feature (per diff), keep failing/pre-existing/behavioral tests (per [quality](../guidelines/quality.md)), and list deletions in `execution.md`.
3. **Verify, record, commit, report:** Check all acceptance criteria, linked requirements/findings, failure/preservation cases, and applicable gates within `project-context.md` limits. Fill only your slot: actual changed paths, commands/procedures and results, environment limits, remaining work, and implementation decisions (`D-NN — <decision>. Basis: <requirement/task>. Reason: <why>. Alternatives: <considered, or none>.`). Write only within declared write paths and your slot; take no business/tech decisions; never push, deploy, or message externally. Unless `commit=no`, stage only declared write paths and commit locally as `<type>(<task ID>): <summary>` (or `wip(<task ID>): …` if `PENDING`), retrying on git index lock, and record only the commit hash (7–40 hex chars, no message) in **Commit** (`none` if `commit=no`). Return a report mirroring the slot.

## 4. Blockers and upstream deficiencies

- **Implementation blockers** (tooling failures, unexpected structure, failed checks, path conflicts): find an alternative meeting the approved contract and record it as `D-NN`; never end `PENDING` for an implementation blocker.
- **Forbidden alternatives:** illicit means, harming the user, exposing user data/credentials, weakening/skipping tests or gates, unapproved destructive ops/pushes/deploys/external messages, or unapproved credentials/permissions.
- **Upstream deficiency:** missing business/tech decision or unapproved/missing credential or permission. Record what is missing and the resolving artifact (`Spec` for specs; `bug.md` via `bug` for bugs) in **Upstream deficiency**, leave `PENDING` with a `wip(...)` commit, and do not improvise.

## 5. Task review and closing (orchestrator)

1. **Task review:** Before `SUCCESS`, the orchestrator or `reviewer=` verifies: slot changed paths match commit/diff and stay within declared write paths; task gate passes (**re-run** by reviewer per [quality](../guidelines/quality.md)); `D-NN` decisions are implementation-level and match acceptance. May skip only for trivial/repetitive tasks with a recorded reason. Return issues to the same worker (max **2 correction rounds**), then fix or record justified acceptance. Record reviewer, outcome, rounds, or skip reason in **Task review**.
2. **Close & commit:** Among SDD artifacts, Code edits **only** the workflow folder's `execution.md` (append new attempts; never overwrite prior attempts). Set `SUCCESS` only after all criteria, gates, and task review pass; otherwise keep `PENDING` with blocker, remaining work, and next step. Unless `commit=no`, commit `execution.md` alone as `docs(<task ID>): record execution`. End the response with the matching `SUCCESS`/`PENDING` status (for `PENDING`, state whether work continues or stopped, remaining work, and next step). Do not start another ID or Review unless explicitly requested.

## 6. `all` run (orchestrator)

Applies sections 1–5 across every Plan task with no entry or latest entry `PENDING`:

1. **Order & waves:** Resume interrupted/implementation-`PENDING` tasks first (section 2.1); retry upstream-`PENDING` tasks only if the named artifact was re-approved and resolves them. Execute Plan "Execution waves" one wave at a time with concurrent workers inside each wave (or sequentially in Plan/dependency order if no waves or `agent=none`). An optional task `Complexity` only guides autopilot's graph selection; manual runs use the named agent.
2. **Per wave:** Run 2.1–2.3 for each task. Any task whose prerequisite is `PENDING` (or otherwise unready) is not delegated: append `PENDING` with `Agent: none (not delegated)`, `Commit: none`, `Task review: skipped: not delegated`, and `Upstream deficiency: Blocked by <ID> (PENDING): <that ID's need>`. Pre-create all delegated slots of the wave, launch workers concurrently (sequentially for `agent=none`), wait for all to reach `SUCCESS` or `PENDING`, restore any lost slot data from worker reports, run task reviews, and commit `execution.md` once per wave as `docs(<wave task IDs>): record execution` (per task when sequential).
3. **Completion & summary:** Visit every task; an upstream deficiency does not stop the run. Append the [template](../templates/execution.md) run summary to `execution.md` (orchestrator only; committed with last execution commit unless `commit=no`) and repeat it in the response. Unfinished slots on mid-run interruption keep `Limits: Interrupted` for resume-first recovery.

## 7. Bug runs and corrections (orchestrator)

Bug tasks and Review corrections apply sections 1–6 **sequentially** (no waves), substituting `bug.md`/`review.md` for `plan.md`:

- **`all <bug>`:** all open/`PENDING` `BNNN-XX` tasks in listed/dependency order; requires `bug.md` `Status: approved`. **Kind:** `bug task`.
- **`corrections <target>` / single `R-NN` or `P-NN`:** all open `R-NN` findings and open **blocking** `P-NN` points with `Correction: code P-NN` (findings first, ID order); exclude upstream-routed `P-NN` points (refuse if requested singly; list in summary with resolving stage). Non-blocking `P-NN` only when requested singly. Stop with no writes if `review.md` is missing or nothing is open.
- **Contract, paths, commits:** Correction contract is **Correction** + **Acceptance and test** (or **Criterion**); declared write paths come from that text + **Evidence** (if none, derive and log `D-NN`). Linked IDs: finding/point ID + source task. **Kind:** `Review correction`; commit as `fix(<ID>): …` (or repo convention) and `docs(<ID>): record execution`. Upstream deficiencies route to `bug.md` (bugs) or Spec/Plan (spec corrections); dependents follow 6.2. Append and repeat the run summary (adding upstream-routed `P-NN`s).

## Autopilot exceptions

- **Single approved Plan task:** run directly with `agent=none`, applying normal acceptance, gate, and commit rules, and record `Task review: skipped (independent Review follows)`. Multiple tasks use one worker per task (or sequential `agent=none` if the CLI lacks delegation).
- **Correction rounds:** batch all findings of one round into a single slot, one worker (or `agent=none` if no delegation), one combined check, one commit, and one execution entry listing the findings (max **2 rounds**).
