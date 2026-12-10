# PLAN — Plan execution with subagents and reviewed decisions

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-10 · **Status:** approved

## Delivery strategy

Upstream stages first, then Code, then Review, then parity and public documentation. Each task leaves the skill coherent and usable on its own:

1. **T005-01** makes Spec refuse approval while decisions, credentials, or permissions are open. This is the precondition that lets Code take no business or technology decision.
2. **T005-02** adds the POC policy, template, and records so Spec can close doubts that analysis cannot settle.
3. **T005-03** gives Plan write paths and execution waves, which the parallel Code run consumes.
4. **T005-04** turns `code` into a delegated single-task run: parameters, refusal and override, tech-lead orchestration, worker records, local commits, blocker policy, task review, and decision fields.
5. **T005-05** extends it to `all` runs: wave-by-wave concurrency, completion of every task, dependent `PENDING` entries, run summary, and interrupted-run resumption.
6. **T005-06** makes Review audit the recorded decisions as `P-NN` open points.
7. **T005-07** applies the same rules to bug tasks and Review corrections.
8. **T005-08** aligns `SKILL.md`, README, and `docs/index.html` and removes contradicting claims across the repository.

Each task updates `guidelines/workflow.md` only for its own rule, so the guideline never states a rule that its command does not yet implement. Older artifacts stay valid at every step: Specs without a credentials section, Plans without waves, and execution entries without the new fields (Spec, *Contracts, data, and security*).

The repository has no test runner. The "test expected to fail" for each task is a scripted walkthrough on a scratch consuming project (`git init` in the scratchpad, a minimal `.specs/` set) executed **against the current text before the change**, recording the wrong outcome, and repeated after the change. Each walkthrough is complemented by a `grep` consistency check over the touched files.

## Tasks

- **T005-01 — Spec cannot be approved while decisions, credentials, or permissions are open.**
  - **Requirements:** S005-10.
  - **Precondition:** approved Spec; branch `feature/005-plan-run-with-subagents`.
  - **Scope:** `commands/spec.md` (readiness gate before approval; on an approval request with blockers, list them and keep Status), `guidelines/specification.md` (readiness rule, credential item fields, never secret values), `templates/spec.md` ("Open product questions" must reach `None`; new "Credentials, permissions, and access" section with the item fields or `None`), `commands/plan.md` (verify the gate in prerequisites; legacy Spec without the section is treated as `None` unless a task needs a credential), `guidelines/workflow.md` (Spec readiness in the approval gate section). The "Proofs of concept" check in the gate is added by T005-02.
  - **Acceptance:** given a scratch Spec with an open product question or an incomplete credentials item, when the user asks Spec to approve it, then Spec lists each blocker and Status stays non-approved; given both resolved (or `None`), approval proceeds as before. Given that unapproved Spec, Plan stops and names the readiness blocker. A legacy approved Spec without the section is still accepted by Plan.
  - **TDD/characterization:** before the change, the walkthrough shows Spec approving with an open question (expected failure). Preserve: approval still changes only Status; legacy normalization rules unchanged.
  - **Gate:** walkthrough before/after; `grep -n "Credentials, permissions"` across `commands/spec.md`, `commands/plan.md`, `guidelines/specification.md`, `templates/spec.md`; documentation check per `guidelines/quality.md` (links, examples, diff).
  - **Dependencies:** none.

- **T005-02 — Spec closes analysis-resistant doubts through recorded, user-decided POCs.**
  - **Requirements:** S005-11; completes the POC clause of S005-10.
  - **Precondition:** T005-01 complete.
  - **Scope:** new `guidelines/poc.md` (analysis first and the recorded insufficiency; question, falsifiable hypotheses, pre-set measures and criteria; cost-benefit analysis with cheaper alternatives and explicit recommendation; user go/no-go and budget; declined records; trivial throwaway execution that never anticipates delivery; isolated `poc/NNN-POC-NN-slug` branch in a separate worktree or clean plain checkout; no user data or secrets; recorded commands; stop at budget; user decides on raw evidence; one local commit per run, never pushed or merged; reruns append runs; worktree cleanup, branch deletion only on request; POC code never an input to Plan or Code, with the prototype-versus-tracer rationale and the cited sources). New `templates/poc.md` with every field listed in S005-11. `commands/spec.md` (when to consult the policy, the decision-brief insufficiency record, writing `pocs/POC-NN-slug.md`, gate blocks approval for a POC without record or decisions). `templates/spec.md` ("Proofs of concept" section: question, decision, link, or `None`). `templates/plan.md` and `commands/plan.md` (Plan never references POC code). `guidelines/workflow.md` (feature folder may contain `pocs/`; Spec write boundary includes `pocs/`; Spec may create local POC branches, never pushed or merged). `commands/bug.md` (needing a POC fails triage criterion 3).
  - **Acceptance:** given a scratch Spec whose two options cannot be compared by analysis, when Spec runs, then it records the analysis and missing data in the brief, presents the POC plan with criteria, budget, and cost-benefit analysis, and runs nothing until the user authorizes it; a declined POC produces a `declined` record; an authorized POC commits on `poc/...` only (feature branch untouched), the record names branch and commit and contains every template field, and `spec.md` links it. A doubt answerable by analysis produces no POC. A Spec with a POC lacking the user's decision cannot be approved.
  - **TDD/characterization:** before the change, the walkthrough shows no POC concept: Spec either decides without evidence or improvises an unrecorded experiment (expected failure). Preserve: Option cards, viability matrix, and decision brief format.
  - **Gate:** walkthrough before/after including a rerun that appends a second run section; field-by-field comparison of `templates/poc.md` with S005-11; link check from `commands/spec.md`, `templates/spec.md`, and `guidelines/workflow.md` to `guidelines/poc.md`; documentation check per `guidelines/quality.md`.
  - **Dependencies:** T005-01.

- **T005-03 — Plan declares write paths and execution waves.**
  - **Requirements:** S005-09.
  - **Precondition:** T005-01 complete (both edit `commands/plan.md`).
  - **Scope:** `templates/plan.md` (field **Write paths** after Scope; new "Execution waves" section, every task in exactly one wave), `commands/plan.md` (fill write paths including tests; build waves; audit that tasks in a wave have no mutual dependency and no overlapping paths, otherwise split them; keep the field order statement updated), `guidelines/workflow.md` (Plans without waves run sequentially).
  - **Acceptance:** given a scratch Spec with two independent requirements and one dependent one, when Plan runs, then each task lists write paths and the Plan shows `Wave 1` with the two independent tasks and `Wave 2` with the dependent one; given two tasks sharing a path or a dependency, Plan places them in separate waves and does not deliver a wave that violates the rules.
  - **TDD/characterization:** before the change, the walkthrough produces a Plan with no write paths and no waves (expected failure). Preserve: the nested-bullet field structure and the existing field order with Write paths inserted after Scope.
  - **Gate:** walkthrough before/after including a deliberately overlapping pair; `grep -n "Write paths\|Execution waves"` across the plan command and template; documentation check per `guidelines/quality.md`.
  - **Dependencies:** T005-01.

- **T005-04 — `code` delegates one task to a named subagent and records decisions, review, and commit.**
  - **Requirements:** S005-01, S005-02, S005-03, S005-04, S005-05, S005-06, S005-07 (single-task and feature-task path; `all` and `corrections` scope values are parsed but executed by T005-05 and T005-07).
  - **Precondition:** T005-03 complete (the brief passes declared write paths); approved Plan in the scratch project.
  - **Scope:** `commands/code.md` (parameter parsing: scope, `agent=`, `reviewer=`, `commit=no`, natural-language equivalents; mandatory question before any write, listing eligible tasks, known subagents, and `agent=none` with its cost; capability and agent-existence check; refusal with options and no writes; explicit override sequential with warning; tech-lead role: gates, uncommitted-change check on declared paths, `PENDING` slot pre-creation, brief contents, task review, `execution.md` commit; worker mode: one task, own slot, own paths, `<type>(<ID>): <summary>` commit or `wip(<ID>): …` when pending, retry on index contention, final report mirroring the slot; blocker policy with forbidden alternatives and upstream deficiencies; task review checks, skip reason, two correction rounds then orchestrator fix or justified acceptance). `templates/execution.md` (fields Agent, Commit, Decisions `D-NN`, Task review, Upstream deficiency). `guidelines/quality.md` (task review re-runs the task gate; implementation blockers resolved by alternatives, never by weakening checks). `guidelines/workflow.md` (agent parameter as subagent authorization; `agent=none` override; worker slot ownership; Code may make local commits, pushes still forbidden; Code takes no business or technology decision).
  - **Acceptance:** in the scratch project with git: `code T…` without `agent` asks and writes nothing; with an unknown agent, lists alternatives and asks; on an agent without subagents, explains and offers options with no writes; with `agent=none` after insistence, warns and records `Agent: none (orchestrator, user-authorized)`; a declared path with uncommitted user changes stops with a question; with a valid agent, a `PENDING` slot exists before the worker starts, the worker fills only its slot, one commit contains only the task paths (`commit=no` gives none), the entry carries every new field; a tooling failure with an alternative ends `SUCCESS` with a `D-NN`; a missing credential ends `PENDING` with an Upstream deficiency and a `wip(...)` commit; a worker writing outside its paths is caught by the task review, and rounds stop at two.
  - **TDD/characterization:** before the change, the walkthrough shows `code T…` executing in-process with no question, no commit, and none of the new fields (expected failure). Preserve: red/green evidence rules, `PENDING`→`SUCCESS` only after gates, Code writing only `execution.md` among SDD artifacts, append-only attempts.
  - **Gate:** walkthrough covering each acceptance case above; field check of `templates/execution.md` against S005-07; `grep -n "subagent\|commit"` across `commands/code.md`, `guidelines/workflow.md`, `guidelines/quality.md` shows no remaining contradiction with S005-04 (pushes still forbidden); documentation check per `guidelines/quality.md`.
  - **Dependencies:** T005-03.

- **T005-05 — `code all` drives every open feature task, wave by wave, to an outcome.**
  - **Requirements:** S005-08; `all` scope of S005-01.
  - **Precondition:** T005-04 complete.
  - **Scope:** `commands/code.md` (resolve `all <target>`; wave order with concurrent workers inside a wave, next wave only after every outcome; sequential fallback for Plans without waves and for `agent=none`; every task visited; dependents of a `PENDING` task get their own `PENDING` entry citing the blocker without delegation; slot integrity check and restore after each wave; run summary appended and repeated in the response; interrupted attempt stays `PENDING` with `Interrupted` in Limits and is resumed first; a task pending for an upstream deficiency does not block unrelated tasks and is resumed as a new attempt after re-approval). `templates/execution.md` (run summary block). `guidelines/workflow.md` (revised `PENDING`-first rule; orchestrator owns the run summary; multi-task authorization through `all`).
  - **Acceptance:** in a scratch project whose Plan has two waves, `code all NNN agent=X` runs wave 1 workers concurrently and starts wave 2 only after both outcomes; with an injected upstream deficiency in one task, only that task and its dependents end `PENDING` (dependents without delegation) and the rest end `SUCCESS`; the run summary lists scope, agents, statuses, commits, and each pending need; a Plan without waves runs sequentially; an interrupted run is resumed first by the next call.
  - **TDD/characterization:** before the change (after T005-04), `code all` is rejected or treated as one task (expected failure). Preserve: single-task behavior delivered by T005-04.
  - **Gate:** walkthrough for the wave run, the injected deficiency, the legacy Plan, and the interruption; documentation check per `guidelines/quality.md`.
  - **Dependencies:** T005-04.

- **T005-06 — Review audits recorded decisions as open points that can block delivery.**
  - **Requirements:** S005-12.
  - **Precondition:** T005-04 complete (decision fields exist); T005-02 complete (POC branches exist).
  - **Scope:** `commands/review.md` (evaluate every `D-NN`, Upstream deficiency, and skipped or capped task review against Spec and Plan, `observed`/`decided` conventions, and business criteria; POC code reuse is blocking; business or technology decision in `execution.md` is blocking; `assumption`-only disagreement is non-blocking; Review not `complete` while a blocking point is open; corrections via `code P-NN` or upstream stage, re-audited in the same file). `guidelines/review.md` (classification rules). `templates/review.md` ("Decision audit" section with `P-NN`, source entry, criterion, impact, classification).
  - **Acceptance:** given a scratch `execution.md` with a decision contradicting acceptance, Review records a blocking `P-NN` and stays below `complete`; a decision disagreeing only with an `assumption` yields a non-blocking point; a business decision in `execution.md` yields a blocking point; delivery code copied from a `poc/...` branch yields a blocking point; resolving the points and re-auditing updates the same file.
  - **TDD/characterization:** before the change, Review ignores the `Decisions` field and can reach `complete` (expected failure). Preserve: `R-NN` findings, first-audit full gate, `pr.md` handling.
  - **Gate:** walkthrough for each classification case; documentation check per `guidelines/quality.md`.
  - **Dependencies:** T005-02, T005-04.

- **T005-07 — Bug tasks and Review corrections run under the same delegated rules.**
  - **Requirements:** S005-13; `corrections` and single `R-NN`/`P-NN` scope values of S005-01.
  - **Precondition:** T005-05 and T005-06 complete.
  - **Scope:** `commands/code.md` (resolve `all <bug>`, `corrections <target>`, `R-NN`/`P-NN`; sequential execution for bug tasks and corrections; bug deficiencies return to the `bug` command). `commands/bug.md` and `templates/bug.md` (no approval with open decisions; credentials or permissions the fix needs named in Fix). `guidelines/workflow.md` (bug readiness; deficiency routing).
  - **Acceptance:** in a scratch project, `code all <bug> agent=X` and `code corrections NNN agent=X` follow parameters, refusal and override, slots, commits, task review, and blocker policy, sequentially; a bug with an open decision cannot be approved; a bug task missing a credential ends `PENDING` with an Upstream deficiency naming `bug.md`.
  - **TDD/characterization:** before the change, `corrections` is not a recognized scope and bug approval ignores open decisions (expected failure). Preserve: bug triage criteria and the three-file bug folder (no spec, plan, or POC).
  - **Gate:** walkthrough for both runs and the bug approval refusal; documentation check per `guidelines/quality.md`.
  - **Dependencies:** T005-05, T005-06.

- **T005-08 — Public documentation and routing describe the new model without contradictions.**
  - **Requirements:** S005-14.
  - **Precondition:** T005-01 to T005-07 complete.
  - **Scope:** `skills/sdd-lite/SKILL.md` (code row and syntax, shared rules list with `guidelines/poc.md`, templates, feature folder with optional `pocs/`), `README.md` (command table, syntax example, refusal and override, waves, local commits, POCs, decision audit, safety bullet), `docs/index.html` (matching cards and folder diagram, "Safe by default" and "Evidence" texts), plus any remaining contradicting sentence found by the grep in `commands/`, `guidelines/`, or `templates/`.
  - **Acceptance:** given the finished repository, `grep -rn -i "one task by default\|no subagents\|one ID\b"` over `skills/`, `README.md`, and `docs/` finds no contradicting claim, and "no commit" claims are limited to Review and to pushes; the artifact table, folder diagrams, command syntax, and links agree across `SKILL.md`, commands, guidelines, templates, README, and docs; `docs/index.html` renders with theme toggle and copy button working.
  - **TDD/characterization:** before the change, the grep finds "Implements one task by default" (README) and "No subagents or loops without authorization" (docs) (expected failure). Preserve: install command, theme and copy controls, single-file page structure.
  - **Gate:** the grep above; relative link check across the touched Markdown; open `docs/index.html` in a browser to confirm rendering and controls; full documentation check per `guidelines/quality.md` and review of the whole feature diff.
  - **Dependencies:** T005-01, T005-02, T005-03, T005-04, T005-05, T005-06, T005-07.

## Risks and final verification

- **Concurrency in one working tree (T005-04/05):** the walkthrough must include two concurrent workers committing at the same time to confirm the index-contention retry and slot integrity check. If the available agent cannot run concurrent workers, record it as an environment limit rather than a pass.
- **Shared files across tasks:** `commands/code.md`, `guidelines/workflow.md`, `templates/execution.md`, and `commands/plan.md` are edited by several tasks; the tasks are therefore strictly sequential and none can run in parallel. Each task re-reads these files and preserves earlier tasks' text.
- **Agent-agnostic premise:** every rule must live in Markdown; final verification checks that no rule depends only on one agent's subagent API names (examples may name `general-purpose`, but the procedure must not require it).
- **Dogfooding:** this Plan is written with the current Plan format; it has no Write paths or Execution waves fields because the command that introduces them is delivered by T005-03. It runs sequentially in the order listed.

Coverage: S005-01 (T005-04, T005-05, T005-07), S005-02 to S005-07 (T005-04), S005-08 (T005-05), S005-09 (T005-03), S005-10 (T005-01, T005-02), S005-11 (T005-02), S005-12 (T005-06), S005-13 (T005-07), S005-14 (T005-08, with workflow parts in each task). Every task delivers at least one requirement. No gap prevents Code.
