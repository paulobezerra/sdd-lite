# FEATURE — Plan execution with subagents and reviewed decisions

**ID:** 005-plan-run-with-subagents · **Status:** approved · **Date:** 2026-12-10

**Branch:** `feature/005-plan-run-with-subagents`

## Business need

Today `code` executes one task per invocation by default. A user who wants an approved Plan delivered end to end must call `code` repeatedly, and the implementation choices made along the way are scattered or never written down. When several tasks run in sequence, the reviewer has no single, explicit record of which decisions were taken autonomously, so a choice that drifts from the Spec, the Plan, the project's technical conventions, or the business rules can pass unnoticed.

Project owners need to delegate a whole Plan to subagents with confidence that every decision is traceable and that Review will challenge decisions that do not fit the approved contract.

## Desired outcome

- When invoking `code`, the user states the **scope** (one specific task or all remaining tasks) and the **subagent** (agent type/model) that should perform the work. This applies to Plan tasks (`T…`), bug tasks (`B…`), and Review corrections.
- If the running agent cannot start subagents, `code` refuses the run and tells the user why; it does not silently execute the tasks itself.
- With scope "all", `code` drives the tasks to completion in dependency order, delegating each task to the chosen subagent, without the user calling `code` again for each task.
- **Plan can schedule parallel work.** Plan identifies tasks that do not depend on each other and groups them so they can be implemented in parallel, without conflicting changes between tasks of the same group. In an "all" run, `code` runs each parallel group with concurrent subagents and keeps sequential order wherever the Plan declares a dependency.
- **No business, scope, or technology decision reaches Code open.** Spec resolves every such decision with the user before it can be approved, including the credentials, permissions, and access the implementation will need. When a doubt cannot be settled by analysis alone, Spec runs a proof of concept (POC), interactively and with the user making the decision, choosing the most cost-effective and technically viable way to answer it. The POC's result and the user's decision are recorded in the Spec.
- **POCs follow a shared policy and a template.** The policy tells every agent when a POC is warranted (and when analysis is enough), how to keep it proportional in cost and time, how to run it safely (isolated from the delivered implementation, without real user data, secrets, destructive operations, or external effects not authorized by the user), how to present options and results so the user decides, and what happens to the experimental code afterwards. The template records each POC in a standard form: the question it answers, the options tested, the approach and its limits, the evidence obtained, the cost incurred, the user's decision, and how that decision feeds the Spec. Any reader can later understand why a decision was taken without rerunning the experiment.
- Code takes no business or technology decision. Decisions recorded during Code are implementation-level only (how to satisfy an already approved contract), each with what was decided, why, and alternatives considered when relevant, in the task's `execution.md` entry alongside the existing status and evidence.
- When a task hits a blocker, the run looks for an alternative path that still satisfies the approved contract, records the decision and its rationale, and continues; such a task must not end `PENDING`. Alternatives must never use illicit means, harm the user, or expose the user's data or credentials, and they stay within the existing authorization limits (no destructive operations, commits, pushes, deploys, or external messages without explicit request) and within the credentials and permissions defined in the Spec.
- If a blocker can only be resolved by a business or technology decision, or by credentials or permissions the Spec did not define, Code does not decide it: it records the gap as a Spec deficiency, leaves that task `PENDING`, and **continues through every remaining task**. Tasks that depend on a pending task are also recorded as `PENDING`, citing the blocking task. The run ends only after every task in scope has been visited, and its closing summary lists each pending task with the decision, credential, or permission that must return to Spec.
- If the user calls `code` without stating the scope or the subagent, `code` stops before implementing anything and asks which task (or all) to run and which subagent to use.
- `review` reads the recorded decisions and evaluates each one against the Spec, the Plan, the project's technical conventions, and the business criteria. Any decision in disagreement is presented as an open point in `review.md`, with its source and divergence. An open point that conflicts with acceptance criteria or with the project's technical or business criteria blocks the delivery, like a finding.

## Boundaries and context

- **Included:** a Spec gate that forbids approval while business, scope, or technology decisions, credentials, or permissions remain open; interactive POCs in Spec to resolve doubts, with the user deciding, governed by a shared POC policy and recorded with a POC template; scope and subagent parameters for `code` in the feature flow, the bug flow, and Review corrections; refusal when subagents are unavailable; the "all tasks" run mode that visits every task, seeks alternatives for implementation blockers, and leaves only Spec deficiencies pending; parallel groups of independent tasks planned by Plan and executed by concurrent subagents; the mandatory question when parameters are missing; decision records in `execution.md`; Review's evaluation of recorded decisions as open points, blocking when they conflict with acceptance, technical, or business criteria; matching updates to templates, README, and public documentation.
- **Out of scope:** automatic commits, pushes, or PRs; running Review automatically after Code; POCs decided autonomously without the user; changing approval gates other than the new Spec readiness condition.
- **Product constraints:** the skill remains agent-agnostic (multi-agent premise) and cannot depend on a single agent's subagent mechanism to enforce a rule. Existing gates, stage write boundaries, and immutability rules continue to apply to work done by subagents. Choosing a subagent in the `code` call counts as the explicit authorization the workflow requires before starting subagents.

## Success signals

- An approved Spec contains no open business, scope, or technology question and names the credentials and permissions the work needs; any doubt that required experimentation has a POC record, following the template, with its evidence and the user's decision.
- Different agents asked to run a POC apply the same policy: they propose it only when analysis is not enough, keep it proportional, run it safely, and ask the user to decide.
- A user can deliver an entire approved Plan with a single `code` call that names the scope "all" and a subagent, and finds one `execution.md` entry per task.
- A `code` call without scope or subagent never starts implementation; the user is asked first.
- A `code` call on an agent without subagent support is refused with an explanation.
- After an "all" run, every task in scope has an entry. Every workaround taken for an implementation blocker is recorded as an implementation decision; the only `PENDING` tasks are those blocked by a recorded Spec deficiency (missing business or technology decision, credential, or permission) and the tasks that depend on them.
- A Plan shows which tasks can run in parallel, and an "all" run executes those groups concurrently without one task overwriting another's changes.
- `execution.md` contains no business or technology decision; if Review finds one, it is a blocking open point.
- A reader of `execution.md` can list every autonomous decision taken in the run and its rationale without reading the diff.
- When a recorded decision conflicts with the Spec, Plan, technical conventions, or business criteria, it appears as an open point in `review.md`, and the delivery is not accepted while it remains open.
