# BACKLOG — benchmark-gaps

**Updated:** 2026-12-28 · **Artifact language:** en

## Objective

Close the gaps the 014 benchmark finds between SDD Lite and Spec Kit and OpenSpec, after the current backlog is finished.

## Items

### remove-approval-steps

Decision still to take: whether to remove the explicit approval of the spec and of the plan. For: each one is a stop and a message the other two flows do not require, and no evidence was found that it makes the delivery better (the research done for 014 found no study isolating human approval of a spec or plan, and the benchmark cannot measure it, since nobody reads the documents in an automated run). To settle: how the human still takes the decisions that matter, since spec-driven development is not vibe coding; and what replaces the approved commit as the contract Code and Review check against.

### single-session-mode

Decision still to take: whether to optimize SDD Lite so that a user who chooses one session for every command pays little for it. Today a new chat per command is recommended. For: in 014, clean sessions cost fewer tokens than one session on the same improvement (43% fewer with Claude Haiku, 26% with Antigravity, one run each). To settle: what each command loads again, what a command must not take from an earlier one, and how review stays independent.

### remove-bug-flow

Remove the separate `bug` command and `bug.md`: `spec` takes every request and decides whether to treat it as an improvement, a new feature, or a bug, since both flows now have the same number of steps. When it decides it is a bug, it keeps the short treatment: less analysis, no POC, no comparison of solutions. To keep for the bug case: the root cause with evidence, the reproduction, what must not change, and a regression test expected to fail before the fix. To settle: what happens to existing `.sdd/bugs/` items.

### trim-stage-texts

Cut the text each command reads: `SKILL.md` and `workflow.md` first, and load special cases only when they happen. In 014, on the six Haiku and Antigravity cells, the lean variant used 34% fewer tokens and 31% less time than the current skill; it also had no approval and no review step, so the share of the texts alone is not measured. What the lean copy left without a base (`review`, `plan`, `init`, change mode, backlog, blocked and cancelled states, subagents) has to be kept.

### final-check-misses-breaks

A check inside `code` must not end as `SUCCESS` with a requirement broken. In the 014 lean runs, without review, Haiku built the pages as plain HTML although React was asked, and Codex marked the link shortener `SUCCESS` with 5 of 10 hidden tests failing.

### improve-code-stage

`code` must deliver right with less, so that `review` finds little. In the 014 clean series `code` averaged 0.90 M tokens per run, against 0.84 M for Spec Kit `implement` and 0.67 M for OpenSpec `apply` (nine runs each). Beyond what those do, `code` checks the approval, records a failing test first, commits each task, and writes `execution.md`; the record alone took 17% to 35% of the stage (Haiku and Antigravity). Effectiveness comes first: `code` leaves to `review` what it should settle itself. In the clean series, `review` found a `major` problem in 2 of 8 audited runs (running-app check not run; React replaced by plain HTML, decided in `code`). Only 3 of the 8 execution records mention a check on the running application, 2 of them as `not run`, although `quality.md` requires it. In a lean run Codex recorded an HTTP smoke check as `pass` while the browser tests failed. See also `final-check-misses-breaks`. To settle: which of those steps stay, and what `code` must check before it ends.

### artifact-purposes

Define what each artifact holds and which stage verifies delivery against it: `project-context.md`, `implementation.md`, `spec.md`, `plan.md`, `execution.md`, `review.md`. In 014, React was recorded in both project files and `code` still delivered plain HTML: it checks the spec's acceptance criteria, and none asked for React. In one run `init` also turned the requested React into a dependency that Next.js brings along. To settle: whether `code` must check the stack and `decided` conventions, or `spec` must turn each requirement that binds the change into a criterion; and how to keep each fact in one place.
