# SPEC — Plan execution with subagents and reviewed decisions

**ID:** 005-plan-run-with-subagents · **Status:** approved · **Date:** 2026-12-10

## Problem, baseline, and goal

The [approved feature](feature.md) asks for:

- `code` runs delegated to a user-chosen subagent, covering one task or all remaining tasks in one call;
- recorded implementation decisions;
- a Review that turns divergent decisions into blocking open points;
- Plan-level parallelism;
- a Spec that closes every business, scope, technology, credential, and permission question before Code;
- interactive POCs, governed by a shared policy and template, for doubts that analysis cannot settle.

**Verified baseline (repository `main` at `2c50af2`):**

- **Code:** `skills/sdd-lite/commands/code.md` executes one ID by default. Several IDs or the whole Plan run only on explicit request, with one entry per ID in `execution.md`. The command has no scope or agent parameter, no subagent delegation, and no decision field. It stops for "an external blocker or a product/scope decision" and leaves the attempt `PENDING`.
- **Workflow:** `skills/sdd-lite/guidelines/workflow.md` forbids starting subagents or autonomous loops without explicit authorization. It also forbids commits without an explicit request and requires resuming the latest `PENDING` ID before any later ID.
- **Execution record:** `skills/sdd-lite/templates/execution.md` has the fields Kind, linked IDs, Status, Changed paths, Checks and results, Limits, and Remaining work. It has no decision, agent, task-review, or upstream-deficiency field.
- **Plan:** `skills/sdd-lite/commands/plan.md` and `templates/plan.md` order tasks by dependency only. They declare no parallel groups and no per-task write paths.
- **Spec:** `skills/sdd-lite/commands/spec.md`, `guidelines/specification.md`, and `templates/spec.md` keep an "Open product questions" section, but approval does not require it to be empty. The Spec has no credentials or permissions section, and the skill has no POC concept.
- **Review:** `skills/sdd-lite/commands/review.md`, `guidelines/review.md`, and `templates/review.md` audit execution claims and record findings as `R-NN`. They do not evaluate decisions taken during Code.
- **Bug:** `commands/bug.md` and `templates/bug.md` define sequential `BNNN-XX` tasks. Bug triage excludes design choices.
- **Docs:** `README.md` and `docs/index.html` describe `code` as one task by default and say "No subagents or loops without authorization".
- **Tooling:** the repository has no automated test runner or CI (`.specs/project-context.md`).

**Goal:** a user runs `code` with an explicit scope and agent. The orchestrating agent acts as tech lead: it distributes tasks to worker subagents, cross-checks each delivery, and drives every eligible task to completion. Each worker records its own execution and decisions. Only tasks blocked by a recorded upstream deficiency, and their dependents, stay pending. Review blocks the delivery when a recorded decision diverges from the approved criteria.

## Scope and constraints

- **Included:**
  - Code parameters, refusal and its user override, tech-lead orchestration, worker execution and records, the lightweight task review, and local per-task commits;
  - the all-run, blocker handling, and decision records;
  - Plan execution waves;
  - the Spec readiness gate with credentials and permissions;
  - the POC policy, template, and records;
  - the Review decision audit;
  - parity for the bug flow and Review corrections;
  - updates to the workflow, README, and documentation.
- **Out of scope:**
  - pushes, PRs, and automatic Review;
  - POCs decided without the user;
  - approval-gate changes other than Spec readiness;
  - agent-specific adapters as the only enforcement mechanism.
- **Hard constraints (from the Feature):**
  - the skill stays agent-agnostic: every rule lives in repository Markdown;
  - Code never silently replaces subagents with self-execution;
  - Code takes no business or technology decision;
  - alternatives never use illicit means, harm the user, expose user data or credentials, exceed authorization limits, or exceed the credentials and permissions approved in the Spec;
  - POCs are interactive and decided by the user.

## Decision brief

**Feature decision drivers:** see Hard constraints above. Preferences: cost-effective, proportional POCs and a lean artifact set.

### Option cards

#### Option A — One file per POC in a `pocs/` folder

- **Approach:** Spec writes each record to `.specs/features/NNN-name/pocs/POC-NN-slug.md` from `templates/poc.md`. `spec.md` lists each POC with its question, the user's decision, and a link to the file.
- **Affected components:** `templates/poc.md` and `guidelines/poc.md` (both new), `commands/spec.md`, `templates/spec.md`, the Spec write boundary and feature folder layout in `guidelines/workflow.md`, README, and docs.
- **Estimated code impact:** moderate.
- **Fit to Feature:** meets the template requirement with full, standalone evidence and keeps `spec.md` focused on the contract.
- **Benefits:** each record is readable and linkable on its own. Several POCs do not bloat the Spec.
- **Costs and risks:** adds an optional folder. The artifact table, folder diagrams, and write boundaries need updating.
- **Constraints or conditions:** the folder exists only when a POC ran.
- **Evidence:** feature folders already hold optional files (`pr.md`).

#### Option B — POC sections inside `spec.md`

- **Approach:** Spec embeds one `### POC-NN` section per POC, using `templates/poc.md` as a fragment.
- **Affected components:** the same new files, `commands/spec.md`, `templates/spec.md`, README, and docs. The workflow boundary and folder diagrams do not change.
- **Estimated code impact:** low.
- **Fit to Feature:** meets the template requirement. **Partial fit:** long evidence crowds the contract.
- **Benefits:** no new folder and no boundary change.
- **Costs and risks:** the Spec grows with each POC, and evidence must be summarized.
- **Constraints or conditions:** works well only for few, small POCs.
- **Evidence:** `templates/spec.md` already combines the brief and history in one file.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| POC template records each POC in a standard form | ✓ | ✓ |
| Reader understands a decision without rerunning the POC | ✓ | ⚠ |
| Spec stays focused on the contract for Plan and Review | ✓ | ⚠ |
| Keeps the current feature layout and write boundaries | ✗ | ✓ |
| Low implementation effort (fewer files and diagrams to change) | ⚠ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. No scores or totals.

**Recommendation:** Option A, because a later reader must understand a decision without rerunning the experiment.

**Decision requested:** None. The user chose Option A on 2026-12-10.

## Technical solution

**Technical decision (2026-12-10):** the user chose **Option A**. POC records live in `pocs/POC-NN-slug.md` inside the feature folder, and `spec.md` references each file. The user also redefined the Code model:

- the orchestrator acts as tech lead;
- workers run the Code procedure for their task and write their own execution entries;
- workers make local per-task commits;
- self-execution without subagents is allowed when the user insists.

**Single-solution elements and reasons:**

- **Workers write their own entries, with pre-created slots.** A worker runs the Code procedure for one task, so it owns that task's record, as single-task Code does today. Before delegating a wave, the orchestrator appends one `PENDING` slot per task. Each worker edits only its own slot. After the wave, the orchestrator checks that every slot is intact and restores a lost update from the worker's final report. This keeps one `execution.md` per folder and contains the risk of concurrent edits.
- **One shared working tree, with disjoint write paths declared in the Plan, and one local commit per task.** The commit makes each worker's diff attributable (`git show`). Per-task worktrees would need merges and are not uniformly available across agents. A worktree may still be used where the agent supports it, but it is never required.
- **Lightweight task review as a counter-check.** Following the orchestrator-workers and evaluator-optimizer patterns ([Anthropic, *Building effective agents*](https://www.anthropic.com/engineering/building-effective-agents)), the orchestrator verifies each delivery before SUCCESS. Correction rounds are capped so the review cannot loop. The full audit stays in the Review command.
- **POC policy grounded in established practice.** The policy draws on the XP spike ([C2 wiki](https://c2.com/xp/SpikeSolution.html), [James Shore](https://www.jamesshore.com/v2/books/aoad1/spike_solutions)): the simplest program that answers a question, never promoted into production. It follows SAFe exploration enablers ([SAFe Spikes](https://scaledagileframework.com/spikes/)): a timebox, an explicit question, acceptance criteria, and an output that is a decision, a prototype, or metrics. It borrows the hypothesis, measure, and success criteria fixed before testing from Test and Learning Cards ([Strategyzer](https://www.strategyzer.com/library/validate-your-ideas-with-the-test-card)). It uses ADR context, decision, and consequences ([Fowler / Nygard](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html)) and the rule that prototype code does not become delivery code ([Hunt and Thomas](https://www.artima.com/articles/tracer-bullets-and-prototypes)). The code itself is preserved on a separate local branch so a POC can be rerun or adjusted on request. AI-agent adaptations: a step and time budget agreed with the user, criteria fixed before execution so the agent cannot rationalize results afterwards, recorded commands for reproducibility, a sandbox, and no secrets.

## Feature deviations and clarifications

- **Commits (deviation).** Feature, out of scope: "automatic commits, pushes, or PRs". This Spec makes a **local commit per task** the Code default. The user requested this on 2026-12-10 to make each worker's diff attributable. Pushes and PRs remain out of scope, and `commit=no` disables commits. **Impact:** the workflow change policy must allow Code's local commits. Requires approval of this Spec.
- **Refusal (clarification).** Feature: "If the running agent cannot start subagents, `code` refuses the run and tells the user why; it does not silently execute the tasks itself." Refusal stays the default and blocks only implementation and artifact writes; the explanation is always given. If the user explicitly insists, or passes `agent=none`, the orchestrator executes the scope itself, sequentially. It first warns that there is no parallelism and that the context may grow large, and it records the choice. Nothing is silent, so the Feature's intent holds.

## Open product questions

None.

## Credentials, permissions, and access

None. This feature edits Markdown and HTML in this repository. Local commits use the user's existing git identity, and no push is performed.

## Proofs of concept

None ran for this Spec. The analysis and the cited sources settled the open doubts.

## Requirements

- **S005-01 — Code parameters and mandatory question.**
  - **Scope** accepts one of:
    - a task ID (`TNNN-XX` or `BNNN-XX`);
    - `all` with a target (`all 005`, or `all` alone when the folder is unambiguous), covering every open task;
    - `corrections` with a target, covering open Review findings and blocking open points;
    - a single correction (`R-NN` or `P-NN`) with a target.
  - **Agent:** `agent=<name>` names the worker subagent type or model. `agent=none` requests self-execution (S005-02).
  - **Optional parameters:**
    - `reviewer=<name>`: the subagent for task reviews; by default the orchestrator decides;
    - `commit=no`: disables local commits.
  - **Example:** `/sdd-lite code all 005 agent=general-purpose`.
  - **Natural language:** unambiguous equivalents are accepted.
  - **Missing or ambiguous scope or agent:** before any implementation or artifact write, Code asks for the missing values and waits. The question lists the eligible tasks or corrections, the available subagents when the agent can enumerate them, and the `agent=none` option with its cost.
  - **Authorization:** the agent parameter authorizes starting subagents. `all` or `corrections` authorizes the multi-task run.
- **S005-02 — Refusal and user override.**
  - **Check:** before any implementation or artifact write, Code checks that it can start subagents and that the named agent exists.
  - **Refusal:** if it cannot start subagents, Code tells the user why it stopped and what the options are. It writes no code and no artifact.
  - **Unknown agent:** if the named agent is unavailable, Code lists the known alternatives and asks.
  - **User override:** if the user insists, or passes `agent=none`, the orchestrator runs the tasks itself, sequentially and without waves. It first warns that there is no parallelism and that the context grows with each task. Each entry records `Agent: none (orchestrator, user-authorized)`.
  - **No silent fallback:** Code never falls back to self-execution without that explicit choice.
- **S005-03 — Tech-lead orchestration.**
  - **The orchestrator** is the agent running `code`. It:
    - resolves the scope;
    - checks the existing gates and dependencies;
    - confirms that each task's declared write paths have no pre-existing uncommitted user changes (if they do, it stops and asks, so user work is never swept into a task commit);
    - pre-creates the `PENDING` slots;
    - assigns tasks to workers;
    - performs or delegates the task review;
    - commits `execution.md` after each wave;
    - writes the run summary.
  - **Brief to each worker:**
    - the artifact paths;
    - the task ID and its slot;
    - the declared write paths;
    - the approved credentials and permissions;
    - the authorization limits;
    - the blocker policy (S005-05);
    - the commit rule.
- **S005-04 — Worker execution and records.**
  - **Procedure:** a worker runs the Code procedure for exactly one task in *worker mode*. It does not ask for parameters, start subagents, or touch other tasks.
  - **The worker:**
    - implements the task;
    - runs the task's checks;
    - fills its own `execution.md` slot (S005-07);
    - commits only its declared write paths locally as `<type>(<task ID>): <summary>`, unless `commit=no`;
    - returns a final report that mirrors its slot.
  - **The worker never:**
    - edits other SDD artifacts or other tasks' slots;
    - writes outside its declared paths;
    - pushes, deploys, or sends external messages;
    - takes business or technology decisions.
  - **Partial work:** a worker ending `PENDING` commits its partial work as `wip(<task ID>): …` so the tree stays clean and the diff stays attributable. The slot records the commit.
  - **Commit contention:** commits from concurrent workers are retried on git index contention.
- **S005-05 — Blocker handling.**
  - **Implementation blockers** cover failing tooling, an unexpected code structure, a failed check, or a path conflict. The worker or orchestrator seeks an alternative that satisfies the approved contract and records it as a decision. The task does not end `PENDING` for an implementation blocker.
  - **Forbidden alternatives:**
    - illicit means;
    - actions that harm the user;
    - exposing user data or credentials;
    - weakening or skipping tests or gates;
    - destructive operations, pushes, deploys, or external messages without explicit request;
    - credentials or permissions not approved upstream.
  - **Upstream deficiencies** are blockers that need a business or technology decision, or a credential or permission that is undefined upstream or missing from the environment. Code records an *Upstream deficiency* naming the artifact that must resolve it (Spec or Bug), leaves the task `PENDING`, and the run continues.
- **S005-06 — Lightweight task review.**
  - **Purpose:** a counter-check before SUCCESS, lighter than the Review command.
  - **Checks:** the orchestrator, or a reviewer subagent it briefs, verifies:
    - that the slot's changed paths match the task commit or diff;
    - that the paths stay within the declared write paths;
    - that the task gate passes, re-run by the orchestrator or reviewer;
    - that the recorded decisions are implementation-level and consistent with the task's acceptance.
  - **Skipping:** for trivial or repetitive tasks, the orchestrator may skip the review and must record why.
  - **Correction rounds:** problems go back to the same worker, up to **two rounds** per task. After that, the orchestrator fixes the remainder itself or records its justified acceptance. The full audit happens later in Review.
  - **Record:** the outcome goes in the slot's **Task review** field.
- **S005-07 — Decision records.**
  - **New fields** in every execution entry:
    - **Agent**: the worker or `none`;
    - **Commit**: hash or `none`;
    - **Decisions**: `D-NN — <decision>. Basis: <requirement/task>. Reason: <why>. Alternatives: <considered, or none>.`, or `None`;
    - **Task review**: done by whom, the outcome, the rounds, or the skip reason;
    - **Upstream deficiency**: what is missing and the artifact that must resolve it, or `None`.
  - **Decision level:** decisions are implementation-level only.
- **S005-08 — All-run order and completion.**
  - **Order:**
    - feature tasks run wave by wave following the Plan (S005-09), with concurrent workers inside each wave;
    - the next wave starts after every task of the current wave has an outcome;
    - Plans without waves, bug tasks, corrections, and `agent=none` runs execute sequentially in dependency or listed order.
  - **Completion:**
    - every task in scope is visited;
    - a task ends `SUCCESS`, or ends `PENDING` only for an upstream deficiency;
    - a task depending on a `PENDING` task gets its own `PENDING` entry citing the blocking ID, without delegation.
  - **Run summary:** appended to `execution.md` and repeated in the response. It lists the scope, the agents, each task's status and commit, and each pending task's upstream need.
  - **Interrupted runs:** an attempt interrupted by a session end stays `PENDING` with `Interrupted` in Limits. The next call resumes it first.
  - **Pending tasks and later tasks:**
    - a task pending for an upstream deficiency does not block unrelated later tasks;
    - after the upstream artifact is re-approved, a later call resumes the task as a new attempt.
- **S005-09 — Plan execution waves and write paths.**
  - **Write paths:** each task gains a field after Scope that lists the files or directories it may change, tests included.
  - **Execution waves:** a new Plan section lists ordered waves (`Wave 1: T005-01`, `Wave 2: T005-02, T005-03`), with every task in exactly one wave.
  - **Wave rules:** tasks in one wave have no mutual dependency and no overlapping write paths.
  - **Audit:** Plan checks these rules before delivery. When independence cannot be shown, the tasks go in separate waves.
- **S005-10 — Spec readiness gate.**
  - **Blockers:** Spec cannot become `approved` while any of these holds:
    - "Open product questions" is not `None`;
    - a business, scope, or technology decision is unresolved;
    - "Credentials, permissions, and access" is incomplete;
    - a POC lacks a record, the user's go/no-go decision, or (when run) the user's decision on its result.
  - **On approval request:** if the user asks for approval while a blocker remains, Spec lists the blockers and keeps the current Status.
  - **Credentials section:** each item lists what it is, its purpose, its scope or permission level, who provides it, how Code receives it (an environment variable name or an existing secret store), and whether it was verified. Never secret values. If nothing is needed: `None`.
  - **Plan check:** Plan verifies this gate before planning.
- **S005-11 — POC policy, template, and records.**
  - **Files:**
    - `guidelines/poc.md` holds the policy;
    - `templates/poc.md` defines the record;
    - records live in `.specs/features/NNN-name/pocs/POC-NN-slug.md`;
    - `spec.md` has a "Proofs of concept" section that lists each POC with its question, decision, and link, or states `None`.
  - **Policy, analysis first:** analysis is always the primary method and is never skipped in favour of a POC. Spec first analyses the alternatives it proposes using repository code, tests, project documents, and authoritative sources.
  - **Policy, when a POC may arise:** only when that analysis is demonstrably insufficient in data to compare the alternatives proposed in the Spec, that is, the evidence needed to tell them apart cannot be obtained by reading or reasoning. Before proposing a POC, Spec records in the decision brief what was analysed, which data is missing, and why analysis cannot obtain it. A POC is never proposed for convenience, to save analysis effort, or to explore beyond the alternatives in the Spec.
  - **Policy, before running:**
    - formulate the question and a falsifiable hypothesis per option;
    - define the measure and the success criteria **before** execution;
    - propose the cheapest experiment that can answer the question, with a budget in time, steps, or cost;
    - run a **cost-benefit analysis** and present it to the user before anything runs:
      - **estimated cost:** agent time and steps, paid services, infrastructure or licences, setup effort, and any risk the experiment carries;
      - **value:** what the answer changes in the Spec, the cost and reversibility of choosing wrong without it, and how many requirements depend on it;
      - **cheaper alternatives:** deeper analysis or authoritative sources, a reduced POC answering only the decisive part, or deciding now on a stated assumption with a design that keeps the choice reversible;
      - **recommendation:** whether the POC is justified, explicitly saying when it is too costly for its value;
    - the user decides: run as proposed, run a reduced version, or decide without the POC. The agent never runs a POC the user has not authorized, and never exceeds the authorized budget without asking again;
    - a declined POC is still recorded (`Status: declined`) with the analysis, the alternative chosen, and the assumption or risk the user accepted, so the Spec shows how the doubt was closed.
  - **Policy, running:**
    - **trivial by design:** the smallest experiment that produces the missing data and nothing else, with throwaway quality (no production structure, tests, or polish);
    - it never implements, scaffolds, or anticipates any part of the delivery, Plan tasks, or Code work;
    - an isolated local branch `poc/NNN-POC-NN-slug`, created from the feature branch and checked out in a separate worktree outside the feature's working tree (or a plain checkout when the agent cannot use worktrees and the feature tree is clean), so the feature branch is never modified;
    - no real user data or secret values;
    - no destructive operations or unauthorized external effects;
    - only credentials the user explicitly provides for the POC;
    - every command recorded so the result can be reproduced;
    - stop at the budget and report what was learned.
  - **Policy, deciding:** present the raw evidence measured against the pre-set criteria, the options, and consequences. The user decides. The agent never decides and never moves criteria after seeing results.
  - **Policy, preservation:** the POC code, its scripts and raw outputs (without secrets or user data) are committed locally on the POC branch, one commit per run; the branch is never pushed and never merged into the feature branch. The record names the branch and the commit of each run. A rerun with a change proposed by the user checks out the same branch, commits a new run, and appends a new run section to the same record, keeping earlier runs. POC code is never an input to Plan or Code: it is not copied, adapted, cherry-picked, merged, or referenced as a starting point. Only the recorded learning and the user's decision flow into the Spec; Code implements from the approved contract alone.
  - **Policy, purpose of preservation:** the POC branch exists only for reruns and traceability of the evidence. It follows the prototype side of the prototype-versus-tracer distinction ([Hunt and Thomas](https://www.artima.com/articles/tracer-bullets-and-prototypes)): prototype code answers a question and is not grown into the system; code meant to stay is written in Code under the Plan. Keeping the branch preserves learning, not a starting point for delivery.
  - **Policy, cleanup:** the temporary worktree is removed after each run; the branch is kept. Deleting a POC branch requires the user's explicit request; the record then states it was deleted and keeps its last commit hash.
  - **Template fields:**
    - Status (`proposed`, `authorized`, `declined`, `concluded`);
    - question and decision driver;
    - cost-benefit analysis (estimated cost, value, cheaper alternatives, recommendation) and the user's go/no-go decision;
    - context;
    - options with a hypothesis each;
    - method;
    - measures and success criteria (fixed before running);
    - budget and actual cost;
    - environment and safety;
    - execution log (commands);
    - results;
    - learning;
    - user decision and date;
    - consequences (what becomes easier or harder);
    - Spec impact (IDs or sections);
    - code location (POC branch and commit per run) and runs history.
  - **Bug flow:** does not use POCs. Needing one fails bug triage criterion 3.
- **S005-12 — Review decision audit.**
  - **Evaluation:** Review evaluates every `D-NN`, every Upstream deficiency, and every skipped or capped task review against:
    - the Spec and Plan (acceptance and scope);
    - the `observed` and `decided` conventions in `.specs/implementation.md`;
    - the business criteria in the Feature and Spec.
  - **Open points:** each divergence becomes an open point `P-NN` in a new "Decision audit" section of `review.md`, with the source entry, the criterion, the impact, and its classification.
  - **POC reuse:** delivery code copied, adapted, or merged from a POC branch is a blocking open point.
  - **Blocking:** a point that conflicts with acceptance criteria, an `observed` or `decided` convention, or business criteria. Any business or technology decision found in `execution.md` is also blocking.
  - **Non-blocking:** a point that disagrees only with an `assumption` or with non-binding guidance.
  - **Review status:** Review cannot be `complete` while a blocking point is open. Corrections go through `code` (`P-NN`) or back to the upstream stage, and they are re-audited in the same file.
- **S005-13 — Bug flow and correction parity.**
  - **Same rules:** bug tasks and corrections use the same parameters, refusal and override, orchestration, worker records, commits, task review, and blocker policy, all sequentially.
  - **Bug readiness:** `bug.md` cannot be approved with open decisions. Any credentials or permissions the fix needs are named in Fix.
  - **Bug deficiencies:** a deficiency returns to the `bug` command.
- **S005-14 — Workflow and documentation consistency.**
  - **`guidelines/workflow.md`** gains:
    - subagent authorization through `agent`;
    - the `agent=none` override;
    - the revised `PENDING`-first rule (S005-08);
    - worker ownership of slots and orchestrator ownership of the run summary;
    - Code's local commits, with pushes still forbidden;
    - the Spec write boundary for `pocs/`;
    - Spec readiness;
    - local POC branches created by Spec (never pushed or merged; deletion only on request).
  - **Other files:** `SKILL.md`, `guidelines/quality.md` (gate re-run in the task review), `README.md`, and `docs/index.html` describe the syntax, refusal and override, waves, commits, POCs, and decision audit.
  - **Removed claims:** text that contradicts the new rules ("one task by default", "No subagents … without authorization", "no commit without request" as applied to Code) is rewritten.

## Contracts, data, and security

- **Artifacts:**
  - `execution.md` stays one append-only file per folder, with slots, the fields from S005-07, and run summaries;
  - `plan.md` gains Write paths and Execution waves;
  - `spec.md` gains "Credentials, permissions, and access" and "Proofs of concept";
  - the feature folder may contain `pocs/`;
  - `review.md` gains "Decision audit".
- **Legacy artifacts:**
  - Plans without waves run sequentially;
  - older execution entries remain valid history;
  - older approved Specs without a credentials section are treated as `None`, unless a task needs a credential, which then becomes an upstream deficiency.
- **Git:**
  - local commits only, with no push;
  - POC branches `poc/NNN-POC-NN-slug` hold POC code apart from the feature branch;
  - each task commit contains only its declared paths;
  - `execution.md` is committed by the orchestrator;
  - pre-existing user changes are never included.
- **Security:**
  - no secret values in any artifact, brief, report, POC record, or commit;
  - authorization limits pass unchanged to every worker and reviewer;
  - destructive operations still need explicit, per-operation authorization.

## Acceptance and verification criteria

The repository has no test runner. Each criterion is verified by a manual walkthrough on a scratch consuming project with git, plus a cross-file consistency review.

- **S005-01:**
  - missing or ambiguous scope or agent leads to a question, with no implementation or artifact write;
  - complete parameters start the run directly.
- **S005-02:**
  - without subagent support, Code explains and offers options, with no code or artifact changes;
  - insisting or `agent=none` runs sequentially after the warning, with `Agent: none` recorded.
- **S005-03:**
  - a declared path with uncommitted user changes stops the run with a question;
  - slots exist before workers start.
- **S005-04:**
  - each worker fills only its own slot;
  - each task produces one commit limited to its paths;
  - `commit=no` produces none;
  - a `PENDING` task leaves a `wip(...)` commit.
- **S005-05:**
  - a tooling failure with an available alternative ends in SUCCESS with a decision recorded;
  - a missing credential ends in `PENDING` with an Upstream deficiency, and the run continues;
  - no forbidden alternative is attempted.
- **S005-06:**
  - a worker writing outside its paths, or a failing re-run gate, is caught by the task review;
  - correction rounds stop at two;
  - a skipped review records its reason.
- **S005-07:** every entry contains all the new fields.
- **S005-08:**
  - waves run concurrently and in order;
  - an injected upstream deficiency leaves only that task and its dependents `PENDING`;
  - the run summary is present;
  - an interrupted attempt is resumed first.
- **S005-09:** Plan rejects a wave with overlapping paths or an internal dependency.
- **S005-10:** approval with an open question or an incomplete credentials section is refused, with the blockers listed.
- **S005-11:**
  - a POC runs only after a plan with pre-set criteria, a budget, and a cost-benefit analysis is presented and authorized;
  - when the estimated cost outweighs the value, the analysis says so explicitly and recommends against it; if the user declines, nothing runs and a `declined` record shows the alternative and accepted risk;
  - exceeding the authorized budget stops the POC and asks the user before continuing;
  - its record has every template field;
  - a POC is proposed only after the decision brief records the analysis done, the missing data, and why analysis cannot obtain it; a doubt that analysis can settle produces no POC;
  - the POC is trivial: it produces only the missing data and contains no delivery structure, scaffolding, or Plan work;
  - its code is committed on `poc/NNN-POC-NN-slug`, never on the feature branch, and the record names branch and commit;
  - Plan and Code never reference or reuse POC code; Review treats any reuse as a blocking point;
  - a rerun with a user-proposed change adds a commit and a new run section without losing earlier runs;
  - `spec.md` links the record.
- **S005-12:**
  - a decision contradicting acceptance produces a blocking `P-NN`, and Review stays below `complete`;
  - a disagreement only with an `assumption` is non-blocking;
  - a business decision found in `execution.md` is blocking.
- **S005-13:** `code all <bug> agent=X` and `code corrections 005 agent=X` follow the same rules sequentially.
- **S005-14:**
  - grep finds no contradictory claims;
  - links, the artifact table, and folder diagrams match across `SKILL.md`, the commands, guidelines, templates, README, and docs.

**Applicable gate:** documentation and guidelines check per `guidelines/quality.md`: links, examples, consistency with current commands, and diff review. No automated gate exists.

## Decisions and history

- 2026-12-10 — Decision brief created with POC record options A and B.
- 2026-12-10 — The user chose Option A. The user also redefined the Code model: workers run Code for their task and record their own entries, the orchestrator acts as tech lead with a lightweight capped task review, workers make local per-task commits (a Feature deviation pending Spec approval), and self-execution is allowed on explicit user insistence. The POC policy is grounded in the sources cited in *Technical solution*.
- 2026-12-10 — The user rejected discarding POC code. POC code is preserved on a local branch `poc/NNN-POC-NN-slug` (one commit per run, never pushed or merged), so it can be rerun or adjusted; a stash was considered and rejected because it is unnamed, tied to one working tree and easily dropped.
- 2026-12-10 — The user required a cost-benefit analysis before any POC: the agent presents estimated cost, value, cheaper alternatives and a recommendation (saying explicitly when the POC is not justified); the user decides to run, reduce, or decide without it. Declined POCs are recorded too.
- 2026-12-10 — The user set analysis as the primary method: a POC may arise only when analysis demonstrably lacks the data to compare the Spec's alternatives, with that insufficiency recorded. POCs are trivial, never anticipate Code work, and are never reused in Plan or Code; Review blocks any reuse.
- 2026-12-10 — Made explicit that the POC branch serves only reruns and traceability (prototype, not tracer code).
