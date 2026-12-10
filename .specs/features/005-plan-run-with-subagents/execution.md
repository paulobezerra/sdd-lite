# Code execution record — 005-plan-run-with-subagents

Append one entry for each Code invocation and ID. Start each attempt as `PENDING`; update that entry to `SUCCESS` only after the task's acceptance criteria and applicable gates pass. Keep earlier entries intact. A resumed invocation adds a new attempt for the pending ID. Do not duplicate approved acceptance text.

## T005-01 — Spec cannot be approved while decisions, credentials, or permissions are open (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-10 / T005-01
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Changed paths:** `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/guidelines/specification.md`, `skills/sdd-lite/templates/spec.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/guidelines/workflow.md`, `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:** Manual text-trace walkthrough (not a live agent run) on scratch project `/tmp/claude-1000/s/279309106071/scratchpad/t005-01/` (git init; `900-demo/spec.md` Status proposed with an open product question and an incomplete credentials item; `901-legacy/spec.md` approved, no credentials section).
  - BEFORE (`git show HEAD:` spec.md/plan.md/workflow.md): Spec step 3.3 only requires an explicit user approval; the template says to write "None" but nothing blocks approval, and no credentials section exists. Tracing "approve 900-demo" sets Status `approved` despite the open question and incomplete credential. Expected failure observed in the text. Plan prerequisites check only Status, so it would accept it.
  - AFTER: Spec step 3.3 (readiness gate) finds "Open product questions" not `None` and the credentials item missing scope, provider, receipt, and verification; it lists those two blockers and keeps Status `proposed`. Resolving both (or `None`) lets approval proceed, changing only Status. Plan on the unapproved 900-demo stops naming the missing approval and the readiness blockers. Plan on `901-legacy` (approved, no credentials section) is accepted, the section treated as `None`.
  - Gate grep `grep -n "Credentials, permissions"` over commands/spec.md, commands/plan.md, guidelines/specification.md, templates/spec.md: hits in all four.
  - Documentation check: `git diff` reviewed (5 skill files, 11-12 added lines); links used (`../guidelines/specification.md`) resolve; no Feature/Spec/Plan edits; approval still changes only Status; legacy normalization text untouched.
- **Decisions:** D-01 — Plan's gate check is phrased so an approved Spec is trusted as having passed the gate (blockers are named only when Status is not approved), rather than re-validating "Open product questions" on approved Specs. Reason: older approved Specs may have a non-`None` open-questions section and the approved Spec requires legacy approved Specs to stay valid. D-02 — Spec's readiness gate was added as new step 3.3, renumbering the former 3.3 to 3.4, rather than folding into the existing sentence. Reason: keeps the gate visible with minimal change to existing text.
- **Limits:** Walkthrough is a manual text trace, not a live agent run. The "Proofs of concept" gate check is deferred to T005-02. No test runner exists.
- **Remaining work / next step:** None for T005-01; T005-02 and T005-03 can proceed.

## T005-02 — Spec closes analysis-resistant doubts through recorded, user-decided POCs (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-11, POC clause of S005-10 / T005-02
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Changed paths:** `skills/sdd-lite/guidelines/poc.md` (new), `skills/sdd-lite/templates/poc.md` (new), `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/templates/spec.md`, `skills/sdd-lite/templates/plan.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/commands/bug.md`, `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:** Manual text-trace walkthrough (not a live agent run) plus real git commands, on scratch project `/tmp/claude-1000/s/279309106071/scratchpad/t005-02/proj` (git init; branch `feature/900-demo`; `900-demo/spec.md` with two library options that docs cannot compare).
  - BEFORE (T005-01 state): `grep -i "poc\|proof"` over `skills/sdd-lite` finds no POC concept in Spec, Plan, workflow or bug. Tracing Spec step 2 on the scratch Spec: it either recommends without evidence or improvises an unrecorded experiment; nothing requires an insufficiency record, cost-benefit analysis, user go/no-go, or a record. Expected failure observed in the text.
  - AFTER (text trace): Spec step 2.5 records analysed/missing data/why in the brief; presents the POC plan (question, hypotheses, criteria, budget, cost-benefit with cheaper alternatives and recommendation) and runs nothing until authorized. Declined: a `declined` record is written with the alternative and accepted risk. Doubt answerable by analysis (e.g. an API signature in docs): no POC. A Spec listing a POC without record, go/no-go, or result decision: readiness gate (3.3) lists the blocker and keeps Status. Plan prerequisites trust approved Specs and never reference POC code.
  - Real git run in scratch repo: `git worktree add -b poc/900-POC-01-lib-speed`, committed a trivial run (`1ff203b`), removed the worktree; feature branch HEAD stayed `372c73b`, clean, no poc files on it. Rerun: worktree on the same branch, second commit (`fca13ba`), branch log shows both runs; a record in `pocs/POC-01-lib-speed.md` with a second run section and history row was drafted by hand (illustrative, not through an agent).
  - Field-by-field comparison of `templates/poc.md` with the S005-11 Template fields: all 16 fields present (Status values, question and driver, cost-benefit with four sub-fields and go/no-go, context, options with hypotheses, method, measures and criteria, budget and actual cost, environment and safety, execution log, results, learning, user decision and date, consequences, Spec impact, code location and runs history).
  - Policy coverage: every S005-11 policy bullet (analysis first, insufficiency record, before running, declined, running, deciding, preservation, purpose with prototype-vs-tracer, cleanup) is in `guidelines/poc.md`, with the five cited sources.
  - Link check: `commands/spec.md`, `templates/spec.md`, `guidelines/workflow.md` link to `guidelines/poc.md`; `commands/spec.md` and `guidelines/poc.md` link to `templates/poc.md`; all targets exist.
  - Documentation check: `git diff` reviewed; Option cards, viability matrix and decision brief format unchanged; T005-01 changes and entry preserved; no Feature/Spec/Plan/SKILL/README/docs edits.
- **Decisions:** D-01 — Spec's POC procedure is a new step 5 under "Technical decision" (not a new top-level section), keeping the numbering of section 3 stable. Basis: S005-11. Reason: smallest change. Alternatives: new section. D-02 — the insufficiency record is a new optional line "Analysis and POC need" in the template's decision brief; the POC template carries a plain-text pointer to the policy instead of a relative link, since records live in the consuming project. Basis: S005-11. Alternatives: none. D-03 — Bug flow gets one sentence under triage criterion 3. Basis: S005-11 Bug flow.
- **Limits:** Walkthrough is a manual text trace, not a live agent run; the git steps are real but scripted by hand in a scratch repo. The POC record in scratch is illustrative, not a full template fill. No test runner exists. README, docs, SKILL.md are left to T005-08.
- **Remaining work / next step:** None for T005-02; T005-03 and T005-04 can proceed.

## T005-03 — Plan declares write paths and execution waves (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-09 / T005-03
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Changed paths:** `skills/sdd-lite/templates/plan.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/guidelines/workflow.md`, `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:** Manual text-trace walkthrough (not a live agent run) on scratch Spec `/tmp/claude-1000/s/279309106071/scratchpad/t005-03/` with requirements R-A and R-B (independent) and R-C (depends on R-A), plus an overlapping pair (two tasks both writing `src/config.md`).
  - BEFORE (`git show HEAD:` plan template/command): the template has no Write paths field and no waves section; the command's field list and audit mention neither. Tracing Plan on the scratch Spec yields three tasks with only Dependencies, no write paths, no waves. Expected failure observed in the text.
  - AFTER: step 2.3 fills Write paths per task and groups waves; step 3.2 audits. Result: Wave 1 = R-A and R-B tasks (no dependency, disjoint paths), Wave 2 = R-C task (depends on R-A). The overlapping pair is not delivered in one wave; the audit splits them into Wave 1 and Wave 2 (each task still in exactly one wave). Legacy Plan without waves: workflow rule runs it sequentially in Plan order.
  - Gate grep `grep -n "Write paths\|Execution waves"` over commands/plan.md and templates/plan.md: hits in both; field-order sentence lists Write paths after Scope, matching the template.
  - Documentation check: `git diff` reviewed; nested-bullet structure and other field order unchanged; T005-01/02 changes and entries preserved; only the three skill files and this record edited.
- **Decisions:** D-01 — Wave audit is a new step 3.2 and wave grouping a new step 2.3 (renumbering the former 3.2 to 3.3), instead of folding into existing sentences. Reason: keeps the rule visible with minimal change to existing text. D-02 — the legacy rule sits in the existing "Between Code IDs" sentence of the approval gate section, not a new section. Reason: smallest edit.
- **Limits:** Walkthrough is a manual text trace, not a live agent run. Code's wave-by-wave consumption is T005-04/05. No test runner exists.
- **Remaining work / next step:** None for T005-03; T005-04 can proceed.

## T005-04 — `code` delegates one task to a named subagent and records decisions, review, and commit (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-01 to S005-07 / T005-04
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Changed paths:** `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/templates/execution.md`, `skills/sdd-lite/guidelines/quality.md`, `skills/sdd-lite/guidelines/workflow.md`, `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:** Manual text-trace walkthrough (not a live agent run, no real subagent started) on scratch project `/tmp/claude-1000/s/279309106071/scratchpad/t005-04/proj` (git repo, approved plan assumed).
  - BEFORE (`git show HEAD:` code.md, saved as `code.before.md`): `grep "agent\|commit\|subagent"` finds none of the parameters; tracing `code T900-01 agent=general-purpose` runs step 1 to 3 in-process: no question, no agent check, no commit, entry has none of the new fields. Expected failure observed.
  - AFTER, per acceptance case: (1) `code T900-01` without agent: section 1.2 asks (eligible tasks, known subagents, `agent=none` and its cost) before any write. (2) unknown agent: 2.3 lists alternatives, asks, writes nothing. (3) agent without subagent capability: 2.2 explains and lists options, no code or artifact written. (4) `agent=none` or insistence: 2.4 warns, runs sequentially, records `Agent: none (orchestrator, user-authorized)`; 2.5 forbids silent fallback. (5) uncommitted user change on a declared path: 3.3 stops and asks; demonstrated with `git status --porcelain -- src/a.txt src/user.txt` printing ` M src/user.txt`. (6) valid agent: 3.4 pre-creates the PENDING slot before 3.5 delegates; worker fills only its slot (4.5); one commit limited to declared paths (demonstrated: `feat(T900-01): update a` touched only `src/a.txt` while dirty `src/user.txt` and untracked `docs/stray.txt` stayed out); `commit=no` gives none (1.1, 4.6); the template carries every new field. (7) tooling failure with alternative: section 5 first bullet, ends SUCCESS with a D-NN. (8) missing credential: section 5 upstream deficiency, PENDING, `wip(T900-02): ...` commit demonstrated for real. (9) worker writing outside paths: 6.1 path check against declared write paths; rounds capped at two in 6.2.
  - Git index contention demonstrated: with a manual `.git/index.lock`, `git commit` fails with "Unable to create index.lock"; after removal the retry succeeds.
  - Field check of `templates/execution.md` vs S005-07: Agent, Commit, Decisions (`D-NN` format or None), Task review (who, outcome, rounds or skip reason), Upstream deficiency (Spec or Bug, or None) all present, plus the pre-existing fields.
  - Gate grep `grep -n -i "subagent\|commit"` over code.md, workflow.md, quality.md: the former "Do not ... commit ... without an explicit request" and "Do not start subagents ... without explicit authorization" now carry the Code exceptions (local task commits; `agent` as authorization); pushes remain forbidden everywhere (workflow.md change policy, code.md 4.6). Remaining hits (Review "does not create commits or push", Feature PR draft text) are consistent. No rule names a specific agent API; `general-purpose` appears only as an example.
  - Documentation check: `git diff` reviewed for the four skill files; red/green evidence, PENDING-to-SUCCESS only after gates, Code writing only `execution.md`, append-only attempts preserved; T005-01 to T005-03 changes and entries intact.
- **Decisions:** D-01 — `code.md` is restructured into six numbered sections (parameters, capability/override, orchestrator resolve, worker mode, blockers, task review/closing), reusing the old step texts. Basis: S005-01 to S005-06. Reason: separates orchestrator and worker duties. Alternatives: appending new sections to the old three. D-02 — `all`, `corrections`, `R-NN`, `P-NN` are parsed but section 1.4 says to state they are handled by later procedures and stop without writing, leaving the place for T005-05/07. Basis: T005-04 Scope. Reason: no half-defined behavior. Alternatives: silently treat as a single task. D-03 — the `execution.md` commit message is `docs(<task ID>): record execution`; the Spec fixes only the task commit format. Basis: S005-03. Alternatives: a `chore` prefix. D-04 — with `commit=no` the uncommitted-change check is replaced by diff inspection and recording, since nothing can be swept into a commit. Basis: S005-03. Alternatives: always stop. D-05 — a legacy task without Write paths derives them from Scope and records the derivation as a decision. Basis: S005-09 legacy rule. Alternatives: refuse to run. D-06 — with `agent=none` the orchestrator follows worker mode itself, including its commit and slot rules.
- **Task review:** orchestrator, after the worker's report. Re-ran the gate: `git diff` of code.md, workflow.md, quality.md, templates/execution.md and the `subagent\|commit` grep — paths within scope, all five S005-07 fields present, no push permitted. Found one divergence from S005-05: two upstream-deficiency sentences in `commands/code.md` (3.2, 4.2) said to *wait* instead of leaving the task `PENDING` and letting the run continue. The orchestrator fixed both sentences directly (one-line wording, no correction round needed). Outcome: accepted.
- **Upstream deficiency:** None
- **Limits:** Walkthrough is a manual text trace, not a live agent run; the git steps are real but scripted in a scratch repo. Concurrent-worker contention was simulated with a manual index lock, not two live workers (the plan's risk note applies to T005-05). No test runner exists. SKILL.md, README, docs are left to T005-08.
- **Remaining work / next step:** None for T005-04; T005-05 can proceed.

## T005-05 — `code all` drives every open feature task, wave by wave, to an outcome (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-08; `all` scope of S005-01 / T005-05
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Commit:** none (no commit requested for this run)
- **Changed paths:** `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/templates/execution.md`, `skills/sdd-lite/guidelines/workflow.md`, `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:** Manual text-trace walkthrough (not a live agent run, no real subagent started) on a hypothetical scratch Plan with two waves (Wave 1: T900-01, T900-02; Wave 2: T900-03 depends on T900-02, T900-04 independent of both). Pre-change copy saved at `/tmp/claude-1000/s/279309106071/scratchpad/t005-05/code.before.md`.
  - BEFORE: section 1.4 says `all` is parsed and "state that and stop without writing"; the file has no wave, run-summary, or interruption text (grep count 0). `code all 900 agent=X` writes nothing. Expected failure observed.
  - AFTER wave run: section 7.1 collects the four open tasks; 7.3.2 pre-creates slots for T900-01 and T900-02 then starts both workers together; 7.3.3 starts Wave 2 only after both have an outcome; 7.3.4 integrity check, task reviews, one `docs(...)` commit per wave.
  - AFTER injected deficiency (T900-02 lacks a credential): T900-02 ends PENDING with an Upstream deficiency and `wip` commit; in Wave 2, T900-03 (depends on it) gets its own PENDING entry citing T900-02, no delegation; T900-04 is delegated and ends SUCCESS (7.3.1, 7.4).
  - AFTER run summary: 7.5 appends the template block (scope, agents, status and commit per task, pending needs) and repeats it in the response.
  - AFTER legacy Plan without waves and `agent=none`: 7.2 runs sequentially in Plan order, one task at a time.
  - AFTER interruption: slots are pre-created with `Interrupted` in Limits (3.4) and the worker replaces it, so a session end leaves the marker; the next call resumes such attempts first as new attempts (3.1, 7.1, 7.6).
  - AFTER upstream-pending not blocking: T900-02 PENDING for the credential does not stop an unrelated later task (T900-04); after Spec is re-approved, a later `all` call retries it as a new attempt (3.1, 7.1).
  - Consistency grep over `code.md`, `workflow.md`, `quality.md` for resume/pending sentences: `code.md` 3.1 and 7, and `workflow.md` "Code execution records" and "Between Code IDs", now agree (interrupted or implementation-pending first; upstream-pending blocks only dependents). `guidelines/quality.md` line 31 still says "resume the latest pending ID before beginning a later one" (outside this task's write scope; contradiction reported, not edited).
  - Documentation check: `git diff` reviewed for the three skill files; relative template link resolves; T005-01 to T005-04 changes and entries preserved.
- **Decisions:** D-01 — Pre-created slots carry `Interrupted` in Limits until the worker replaces it, so a session end needs no cleanup write. Basis: S005-08 interrupted runs. Reason: nothing can run after a session ends. Alternatives: orchestrator marking slots at resume. D-02 — a dependent of a `PENDING` task records `Agent: none (not delegated)` and `Task review: skipped: not delegated`. Basis: S005-08. Alternatives: leaving Agent blank. D-03 — in an `all` wave the orchestrator commits `execution.md` once per wave as `docs(<wave task IDs>): record execution`; sequential runs commit per task. Basis: S005-03 (commit after each wave). D-04 — `all` for a bug stays deferred to T005-07, so 1.4 still stops for it.
- **Task review:** orchestrator. Re-ran the gate: read section 7 and the revised PENDING-first sentences in `commands/code.md` 3.1, `guidelines/workflow.md`, and `templates/execution.md` run summary; diff within scope. One contradiction outside the worker's write scope, reported by the worker: `guidelines/quality.md` still said to resume the latest pending ID first. The orchestrator rewrote that sentence to the revised rule (interrupted or implementation-pending first; upstream-pending does not block unrelated tasks). Outcome: accepted.
- **Upstream deficiency:** None
- **Limits:** Walkthrough is a manual text trace, not a live agent run; concurrent workers were not run live (the plan's risk note: environment limit, not a pass). No test runner exists. `guidelines/quality.md` contradiction outside scope.
- **Remaining work / next step:** Orchestrator to review the task and fix `guidelines/quality.md` line 31; T005-06 and later can proceed.

## T005-06 — Review audits recorded decisions as open points that can block delivery (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-12 (POC reuse clause of S005-11) / T005-06
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Commit:** none (no commit requested for this run)
- **Changed paths:** `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/guidelines/review.md`, `skills/sdd-lite/templates/review.md`, `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:** Manual text-trace walkthrough (not a live agent run) on scratch repo `/tmp/claude-1000/s/279309106071/scratchpad/t005-06/proj` (real git: branch `feature/900-demo`, branch `poc/900-POC-01-lib` holding `src/poc_parser.js`, delivery commit adding `src/parser.js` with identical content; scratch `execution.md` with four entries: T900-01 `D-01` caps export rows at 100 against an acceptance of unbounded export; T900-02 `D-01` 2-space indentation, disagreeing only with an `assumption`; T900-04 `D-01` charges free-tier users, a business decision; T900-03 `Decisions: None` with POC-copied code). Pre-change copy: `review.before.md` (`git show HEAD:`).
  - BEFORE: `grep -n "Decisions\|D-NN\|P-NN\|Decision audit" review.before.md` finds nothing. Section 1.1 compares status, paths, checks, remaining work only; 1.3 checks `observed`/`decided` conventions on the diff, not on decisions; the template has no decision section. Tracing the four cases: no point is recorded, no rule links Status to them, so the audit can reach `complete`. Expected failure observed in the text.
  - AFTER, per case (new step 1.4 and guideline "Decision audit"): (a) T900-01 `D-01` contradicts acceptance: `P-01`, blocking, Status `corrections pending`. (b) T900-02 `D-01` disagrees only with an `assumption`: `P-02`, non-blocking; does not hold `complete`. (c) T900-04 `D-01` is a business decision found in `execution.md`: `P-03`, blocking (needs the Spec stage, not `code`). (d) delivery code from a `poc/` branch: real git showed `git branch --list 'poc/*'` lists the branch and `git show poc/900-POC-01-lib:src/poc_parser.js | diff - src/parser.js` prints no differences (identical), so `P-04`, blocking, even though T900-03 recorded `Decisions: None`. Legacy entry without decision fields: nothing to audit.
  - AFTER re-audit in the same file: `code P-01` removes the cap, the Spec stage re-approves the pricing rule, `parser.js` is rewritten; the second audit updates `P-01`, `P-03`, `P-04` to resolved with evidence, keeps IDs, leaves `P-02` non-blocking; with no open `R-NN` or blocking `P-NN`, Status may become `complete`. The step edits only `review.md`.
  - Preserved (diff checked): `R-NN` finding rules, first-audit full gate and re-audit rule, `pr.md` section 4, no-commit and no-edit-of-`execution.md` rules.
  - Documentation check: `git diff` reviewed for the three files (additive, 18 insertions, 2 changed lines); relative link `../guidelines/review.md` resolves; wording agnostic to any agent API.
- **Decisions:** D-01 — the decision audit is a new step 1.4 of `commands/review.md` (evidence gathering), with classification rules in `guidelines/review.md` and the `P-NN` format in the template, instead of a new top-level section. Basis: S005-12. Reason: smallest change that keeps section numbering stable. Alternatives: new section. D-02 — a skipped or capped task review is classified like any other divergence rather than being blocking by itself; it becomes a point only when it diverges from a criterion. Basis: S005-12. Alternatives: always blocking. D-03 — the template's `P-NN` carries Status (open or resolved) and a Re-audit field so a re-audit updates the same line. Basis: S005-12 re-audit clause. Alternatives: separate resolved list.
- **Task review:** orchestrator. Re-ran the gate: diff of `commands/review.md`, `guidelines/review.md`, `templates/review.md` within scope; S005-12 clauses present (all three sources of audit, blocking and non-blocking rules, business/technology decision and POC reuse blocking, status rule, corrections and re-audit); the `corrections pending` status matches the existing template values. Outcome: accepted, no correction round.
- **Upstream deficiency:** None
- **Limits:** Walkthrough is a manual text trace, not a live agent run; the git steps are real. No test runner exists. `SKILL.md`, README and docs are left to T005-08; the `P-NN` scope of `code` is handled by T005-07.
- **Remaining work / next step:** None for T005-06; T005-07 can proceed.

## T005-07 — Bug tasks and Review corrections run under the same delegated rules (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-13; `corrections` and `R-NN`/`P-NN` scope of S005-01 / T005-07
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Commit:** none (no commit requested for this run)
- **Changed paths:** `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/bug.md`, `skills/sdd-lite/templates/bug.md`, `skills/sdd-lite/guidelines/workflow.md`, `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:** Manual text-trace walkthrough (not a live agent run, no real subagent started) on scratch project `/tmp/claude-1000/s/279309106071/scratchpad/t005-07/proj` (bug `010-x` with B010-01/B010-02, an open decision and an unnamed credential; feature `011-y` with `review.md` holding R-01, blocking P-01 routed `code P-01`, blocking P-02 routed to the Spec stage). Pre-change copies saved as `code.before.md`, `bug.cmd.before.md`, `bug.tpl.before.md`.
  - BEFORE: `code.before.md` 1.4 says `corrections`/`R-NN`/`P-NN` and `all` for a bug are "parsed ... state that and stop without writing" (no procedure); grep for open decision, credential or permission in the old bug command and template finds nothing, so a bug with Open decisions could be approved. Expected failure observed.
  - AFTER: `code all 010 agent=X` resolves per code.md 1.4 and 8.1 to B010-01, B010-02 in listed order, sequentially, one slot, worker, task review and commit at a time (sections 3-6). `code corrections 011 agent=X` (8.2) selects R-01 then P-01 (grep confirms exactly one `code P-` routed point), skips P-02 (Spec stage) and lists it as pending in the run summary; a single `code P-02` is refused naming the stage (8.3). Parameters, refusal/override, slots, commits (`fix(R-01): ...`), blocker policy come from sections 1-6 by reference. Bug readiness: bug.md command step 3, template Open decisions and workflow.md refuse approval for the scratch bug (Open decisions is not `None`, credential unnamed) and keep Status `open`. A B010 task missing the credential ends PENDING with an Upstream deficiency naming `bug.md` (section 5, 8.6), `wip` commit, the run continues.
  - Grep for `deferred|later procedures|until those are present` in code.md: no hits. Preserved: bug triage criteria and three-file bug folder text unchanged (diff additive in bug.md command; no spec/plan/POC added).
  - Documentation check: `git diff` of the four skill files reviewed; section 8 reuses sections 3-7 by reference; links unchanged.
- **Decisions:** D-01 — bug/correction runs are a new section 8 of `commands/code.md` that reuses sections 1-7 by reference, rather than duplicating section 7. Basis: S005-13. Reason: avoids duplicated rules. Alternatives: extending section 7. D-02 — a correction's write paths derive from the finding's Correction, Acceptance and test, and Evidence (point: Correction and Criterion), recording the derivation as a `D-NN` when none is named. Basis: S005-09 legacy rule applied to corrections. Alternatives: refuse to run. D-03 — non-blocking `P-NN` points are excluded from `corrections` unless named singly. Basis: S005-01 (blocking open points). D-04 — the bug template gains an "Open decisions" section as the readiness check target; an older bug.md without it counts as `None`.
- **Task review:** orchestrator. Re-ran the gate: diff of `commands/code.md` (1.4, section 8), `commands/bug.md`, `templates/bug.md`, `guidelines/workflow.md` within scope; S005-13 clauses present; grep finds no deferral text left. One contradiction: 1.4 routed a single `R-NN`/`P-NN` both to sections 2–6 and to section 8; the orchestrator narrowed the 2–6 clause to single task IDs. Outcome: accepted.
- **Upstream deficiency:** None
- **Limits:** Walkthrough is a manual text trace, not a live agent run. No test runner exists. SKILL.md, README and docs are left to T005-08.
- **Remaining work / next step:** None for T005-07 beyond the orchestrator's task review; T005-08 can proceed.

## T005-08 — Public documentation and routing describe the new model without contradictions (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S005-14 / T005-08
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Commit:** none (no commit requested for this run)
- **Changed paths:** `skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`, `skills/sdd-lite/commands/code.md` (intro sentence only), `.specs/features/005-plan-run-with-subagents/execution.md`
- **Checks and results:**
  - BEFORE (expected failure): `grep -rn -i "one task by default\|no subagents\|one ID\b\|Implement one task" skills/ README.md docs/` hit README.md:30 ("Implements one task by default"), SKILL.md:24 ("Implement one task or Review correction"), docs/index.html:154 ("Code proves one task by default") and :156 ("No subagents or loops without authorization"), and `commands/code.md:3` ("The scope is one ID by default"). Saved at `/tmp/claude-1000/s/279309106071/scratchpad/t005-08/before.txt`.
  - AFTER: same grep finds 0 hits. `grep -i commit` over `skills/ README.md docs/` inspected: remaining "no commit" claims are Review ("Review never commits or pushes", `commands/review.md`, `guidelines/review.md`), Init ("Do not commit"), and `workflow.md` line 64, which states the Code local-commit exception; README and docs "Safe by default" now say no push, and the only commits are Code's local task commits.
  - Relative Markdown links (script `links.py` in scratch) over README, SKILL.md, all commands, guidelines, templates: 0 broken.
  - `docs/index.html`: html.parser tag-balance check: no mismatches, empty stack; ids `theme`, `copy`, `cmd` present once each; the script block untouched.
  - Cross-file consistency: code syntax string identical in SKILL.md, README, docs and `commands/code.md`; `pocs/POC-NN-slug.md` and `poc/NNN-POC-NN-slug` are spelled the same across files; `agents/openai.yaml` has no contradicting text.
  - Not run: opening `docs/index.html` in a browser (no browser used); the JS and element ids are unchanged, so controls are expected to work.
- **Decisions:** D-01 — fixed the `commands/code.md` intro sentence "scope is one ID by default" (a contradiction found by the grep) by rewording it to point at the explicit scope in section 1; no procedure changed. Basis: S005-14 removed claims. Alternatives: leave it. D-02 — added a short "Code: orchestrator and workers" section to README instead of expanding the table. Basis: S005-14. Alternatives: table-only.
- **Task review:** orchestrator. Re-ran the gate: the contradiction grep (`one task by default|no subagents|one ID|Implement one task`) over `skills/`, `README.md`, `docs/` returns no hits; reviewed the `docs/index.html` diff; ran the render check the worker had left open: headless Chrome screenshot of `docs/index.html` (file URL) renders the hero, install box with Copy button, steps, flows and commands table; `--dump-dom` shows the `theme` and `copy` ids; no script errors in the console log (only an unrelated system mime-cache warning). The toggle and copy were not clicked; their JS is unchanged from HEAD. Outcome: accepted.
- **Upstream deficiency:** None
- **Limits:** No browser rendering check; no test runner; no live agent run.
- **Remaining work / next step:** Orchestrator task review.

## Run summary — all 005

- **Scope:** `code all agent=sonnet 5.5` on feature 005 (T005-01 to T005-08). Executed under the installed SDD Lite procedure (`~/.agents/skills/sdd-lite`), which runs the whole Plan sequentially on explicit request and forbids commits without request; the Plan has no execution waves.
- **Agents:** workers — Sonnet `general-purpose` subagents, one per task; reviewer — the orchestrator (task review per task, recorded in each entry).
- **Tasks:**
  - T005-01 — SUCCESS — none — attempt 1
  - T005-02 — SUCCESS — none — attempt 1
  - T005-03 — SUCCESS — none — attempt 1
  - T005-04 — SUCCESS — none — attempt 1 (orchestrator fixed two upstream-deficiency sentences during task review)
  - T005-05 — SUCCESS — none — attempt 1 (orchestrator fixed the PENDING-first sentence in `guidelines/quality.md`)
  - T005-06 — SUCCESS — none — attempt 1
  - T005-07 — SUCCESS — none — attempt 1 (orchestrator fixed the single `R-NN`/`P-NN` routing in `commands/code.md` 1.4)
  - T005-08 — SUCCESS — none — attempt 1 (orchestrator ran the browser render check)
- **Pending:** None.
- **Limits:** every walkthrough is a manual text trace on scratch projects (with real git commands where relevant), not a live run of the new procedure; real concurrent workers in one tree were not exercised (index contention simulated with a lock). No commits were made because none was requested.

## R-01 — Plan verifies the Spec readiness gate on approved Specs (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** S005-10 / T005-01 / R-01
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Commit:** none (no commit requested for this run)
- **Changed paths:** `skills/sdd-lite/commands/plan.md` (section 1.1); this slot
- **Checks and results:** Manual text trace (not a live run) on scratch Specs in `/tmp/claude-1000/s/279309106071/scratchpad/r-01/`. `a.md` (approved, open question Q1): 1.1 now checks the gate on every Spec, finds "Open product questions" not `None`, stops, lists Q1, sends user to Spec. `b.md` (approved legacy, no credentials section, `None`): no blocker, credentials section absent counts as `None`, accepted. Reviewed `git diff` of plan.md: only the 1.1 sentence changed; the removed "An approved Spec has passed the readiness gate" claim no longer appears.
- **Decisions:** None
- **Task review:** orchestrator. Re-ran the check: `commands/plan.md` §1.1 now checks the gate on every Spec (open questions, incomplete credentials item), keeps the legacy `None` rule, and no longer claims an approved Spec passed the gate; diff limited to that sentence; this feature's own Spec (questions `None`, credentials `None`) still passes. Outcome: accepted.
- **Upstream deficiency:** None
- **Limits:** Manual text trace only; no automated gate exists.
- **Remaining work / next step:** None beyond the orchestrator task review.

## R-02 — Workflow no longer tells Code to stop on a product/scope decision (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** S005-05, S005-08 / T005-04, T005-05 / R-02
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Commit:** none (no commit requested for this run)
- **Changed paths:** `skills/sdd-lite/guidelines/workflow.md` ("Code execution records" last-but-one sentence)
- **Checks and results:** `grep -rn "stop for a real external" skills` no hit (pass). Wording matches `code.md` §3.2/§5/§7.4 (Upstream deficiency, task `PENDING`, run continues; handoff in entry and run summary) (pass). `git diff` of `workflow.md` reviewed: only that sentence changed by this correction. Grep of `skills/`, `README.md`, `docs/` for other stop-the-run sentences: none on product/scope decisions (only `code.md` §3 stop-and-ask for user-owned uncommitted changes, unrelated). No automated gate exists.
- **Decisions:** None
- **Task review:** orchestrator. Re-ran the check: `grep -rn "stop for a real external" skills` has no hit; the new sentence in `guidelines/workflow.md` matches `code.md` §3.2/§5/§7.4. Outcome: accepted.
- **Upstream deficiency:** None
- **Limits:** Text trace only; no runner.
- **Remaining work / next step:** none; orchestrator runs the task review.

## R-03 — Spec template has no link that breaks in consuming projects (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** S005-11 / T005-02 / R-03
- **Status:** SUCCESS
- **Agent:** sonnet subagent (orchestrated)
- **Commit:** none (no commit requested for this run)
- **Changed paths:** `skills/sdd-lite/templates/spec.md`
- **Checks and results:** `grep -rn "](../" skills/sdd-lite/templates/` returns no hit (PASS); `git diff` of templates/spec.md shows only the POC link replaced by plain text `guidelines/poc.md` (PASS); no other template has a relative `](../` link
- **Decisions:** None
- **Task review:** orchestrator. Re-ran the check: `grep -rn "](../" skills/sdd-lite/templates/` has no hit; the plain-text pointer matches `templates/poc.md`. Outcome: accepted.
- **Upstream deficiency:** None
- **Limits:** None
- **Remaining work / next step:** None

## Run summary — corrections 005

- **Scope:** `code corrections 005 agent=sonnet 5.5`: open findings R-01, R-02, R-03 of `review.md` (no `P-NN` points). Executed under the installed SDD Lite procedure; the three corrections have disjoint write paths and ran concurrently, each worker filling its own pre-created slot.
- **Agents:** workers — Sonnet `general-purpose` subagents, one per finding; reviewer — the orchestrator.
- **Tasks:**
  - R-01 — SUCCESS — none — attempt 1
  - R-02 — SUCCESS — none — attempt 1
  - R-03 — SUCCESS — none — attempt 1
- **Pending:** None.
- **Limits:** text-trace and grep checks only; no commits (none requested). Review must re-audit the findings in `review.md`.
