# SPEC — When to use plan

**ID:** 017-when-to-use-plan · **Status:** approved · **Date:** 2026-12-27
**Branch:** `feature/017-when-to-use-plan`
**Approved commit:** b343df3

## Origin

[improvements/when-to-use-plan](../../backlog/improvements.md#when-to-use-plan)

> **Parallel work note (2026-12-27) — read before `plan`, `code`, or `review`.** Items 014, 015, 016, and 017 are being worked on at the same time, each in its own Git worktree. Everything for item 017 happens in the worktree `sdlc-lite-017` (a sibling of the main `sdlc-lite` folder), on branch `feature/017-when-to-use-plan`, created from `origin/main` at `6d9fa11`.
>
> - Run every command of this item inside that worktree (or with `--root <that worktree>`). Do not switch branches in, or edit, the main folder or the `sdlc-lite-014`, `-015`, and `-016` worktrees.
> - Changes and branches of the other items are out of scope here: do not copy, fix, or report them as findings. The review diff is this branch only, from its base commit.
> - `.sdlc/backlog/improvements.md` and `.sdlc/index.md` are also changed by the other items, so a merge conflict there is expected: keep every item's lines. Skill files may overlap too (016 is likely to touch `plan`, templates, or `sdlc.py`): whoever merges later integrates `origin/main` and reruns the gates.

## Need

Users of the flow pay for one more document and one more approval whenever a task depends on another, even if running the tasks in order is enough. `commands/spec.md` (section 4, item 2) sends any multi-task spec with inter-task dependencies to `plan`, a rule that comes from decision 5 of item 003 (`plan` only for multiple tasks with dependencies or execution waves). `commands/code.md` (section 7) already runs the spec's `Tasks` in listed order, and uses waves only for subagents with a `plan.md`. The outcome: order alone stays in the spec, and `plan` appears only when it adds something.

## Scope

- **Included:** the criterion for using `plan` (revisits decision 5 of item 003) in the command procedures, shared guidelines, templates, skill router, README, documentation page, and `docs/specs/` pages that state it.
- **Out of scope:** the `plan.md` format, its approval, and its lifecycle; `sdlc.py`, including `check` and `state`; how `code` runs waves with subagents; the rules of the bug and change flows; existing specs and plans, which are not rewritten.
- **Constraints and baseline:** a project-agnostic, Markdown-only change; an existing item with an approved `plan.md` keeps working as today.

## Acceptance criteria

- **AC-01:** given a spec with several tasks that depend only on execution order, when `spec` writes it, then all tasks are in `## Tasks`, listed in execution order, no `plan.md` is asked for, and after approving the spec the user goes straight to `code`.
- **AC-02:** given a user who asks for `plan`, or work the user wants to run with parallel subagents, when the spec is written, then it omits `## Tasks` and directs the user to `plan`.
- **AC-03:** given a large delivery, judged by the agent with no fixed number, when `spec` writes it, then the agent suggests `plan` in one line and the user decides; with no positive answer the tasks stay in the spec.
- **AC-04:** given a task that needs the result of an earlier one, when `spec` writes the tasks, then the dependency is mentioned in the text of that task's `Acceptance`, with no new field.
- **AC-05:** given a task that ends `PENDING` during `code all`, when `code` reaches a later task that needs its result, or cannot tell whether it does, then it does not implement that task and records the reason; tasks that clearly do not need it still run.
- **AC-06:** given an approved spec that has `## Tasks`, when the user asks for `plan` and approves it, then `code` and `review` use `plan.md`, and the spec's `Tasks` section stays unchanged, so the spec approval remains valid.
- **AC-07:** given an item that already has an approved `plan.md`, when `code` or `review` runs, then the plan is used as it is today.
- **AC-08:** given the delivered change, when the old criterion is searched for in the whole skill, `README.md`, and `docs/`, then every statement of it follows the new criterion and none still says that dependencies alone require `plan`.

## Impacts and verifications

- **Risk triggers:** none (workflow instructions only; no command, parameter, file format, or `--json` field changes)
- **Affected files, consumers, and contracts:** in `skills/sdlc-lite/`: `SKILL.md`, `commands/{spec,plan,code,review}.md`, `guidelines/workflow.md`, `templates/{spec,plan,review}.md`; `README.md`, `docs/index.html`, `docs/specs/{planning,specification,task-execution}.md`. AC-08 may add files. Consumers: the `spec`, `plan`, `code`, and `review` stages.
- **Quick verifications:** read `docs/specs/command-dispatch.md`: its only mention is that requested tasks run in dependency order, which stays true, so it does not change.
- **Applicable verification gate:** search for the old criterion across the whole skill, `README.md`, and `docs/`, check of links and consistency, `sdlc check` on the changed `docs/specs/` files, `python3 tools/skill-security-gate.py`, and diff review.

## Technical decision

- **Decision (2026-12-27):** the agent judges what a large delivery is, with no number; task dependencies are written in the `Acceptance` text, with no `Depends on` field.
- **Rationale and accepted tradeoffs:** the user decides about `plan` anyway, and the task format stays the same; accepted cost: both rely on the agent's judgment, and `code` errs on the side of not implementing.

## Tasks

- **T017-01 — The new criterion for `plan` applies across the skill and its documentation.**
  - **Criteria:** AC-01 to AC-08
  - **Write paths:** `skills/sdlc-lite/` (Markdown only), `README.md`, `docs/index.html`, `docs/specs/`
  - **Acceptance:** given the changed files, when the `spec`, `plan`, `code`, and `review` procedures are followed for each case in AC-01 to AC-07, then they give the stated result, and the AC-08 search finds no statement of the old criterion.
  - **Test:** before the change, search `dependenc|wave|multi-task|plan.md` in the skill, `README.md`, and `docs/`, and list the statements of the old criterion; after it, repeat the search and walk through AC-01 to AC-07 against the procedures.
  - **Gate:** `sdlc check` on each changed `docs/specs/` file, `python3 tools/skill-security-gate.py`, link and consistency check, diff review
