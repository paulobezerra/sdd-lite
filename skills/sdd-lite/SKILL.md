---
name: sdd-lite
description: "Lightweight spec-driven development workflow for any project. Commands: init (create/update the project context), backlog, refine, autopilot, spec, plan, code, bug (short flow for a pinpoint bug), review. Use when the user invokes $sdd-lite or /sdd-lite <command>, or asks to shape an intention into backlog items, prepare them for unattended delivery, write a spec or plan, implement a plan task, fix a bug through the SDD flow, or audit delivered work."
license: MIT
metadata:
  version: "1.0"
---

# SDD Lite

Invocation: `$sdd-lite <command> [ID or free text]` (Codex) · `/sdd-lite <command> [ID or free text]` (Claude Code and others) · `"run sdd-lite <command>"`. `code` parameters: `code <scope> agent=<name> [reviewer=<name>] [commit=no]` (`<scope>`: task ID, `all <target>`, `corrections <target>`, or one `R-NN`/`P-NN`).

## Dispatch

Take the first word after `sdd-lite` as the command, read **only** that command file (paths relative to this skill's directory), and execute it. Before dispatching any non-Init command, apply the [migration guard](guidelines/workflow.md#migration-guard) before project configuration, setup or any side effect.

| Command | File | Purpose | Artifact (in the user's project) |
|---|---|---|---|
| `init` | [commands/init.md](commands/init.md) | Create or refresh project context, conventions, and preferences | `.sdd-lite/project-context.md`, `.sdd-lite/implementation.md`, optional backlog |
| `backlog` | [commands/backlog.md](commands/backlog.md) | Turn a prompt, Markdown file, or intention into ordered entries | configured project backlog |
| `refine` | [commands/refine.md](commands/refine.md) | Settle Definition of Done, delivery means, and isolated unattended setup | configured backlog, Init artifacts, `.autopilot/`, backlog `pocs/` |
| `autopilot` | [commands/autopilot.md](commands/autopilot.md) | Deliver ready items to the project's Definition of Done (host-only creds) | Spec branches, logbooks, `.autopilot/delivery.sh` |
| `telegram-bot` | [commands/telegram-bot.md](commands/telegram-bot.md) | Manage the optional host-only Telegram control daemon (`status=on\|off\|status`) | `~/.config/sdd-lite/` (outside checkout) |
| `spec` | [commands/spec.md](commands/spec.md) | Define the product need and technical contract (readiness gate; POC last resort) | `.../spec.md`, optional `pocs/POC-NN-slug.md` |
| `plan` | [commands/plan.md](commands/plan.md) | Split the spec into tasks with write paths and execution waves | `.../plan.md` |
| `bug` | [commands/bug.md](commands/bug.md) | One-step flow for a pinpoint bug (replaces spec → plan) | `.sdd-lite/bugs/NNN-name/bug.md` |
| `code` | [commands/code.md](commands/code.md) | Implement tasks or Review corrections via workers (`agent=<name>`) and local commits | `execution.md` in that workflow folder |
| `review` | [commands/review.md](commands/review.md) | Audit delivered work (including `P-NN` decision audit) | `review.md` (and optional `pr.md` for specs) |

No command, unknown command, or `help`: show this table and ask; do not guess. Execute only the requested command unless the user explicitly requests multiple commands, IDs, or the whole Plan (then run in dependency order, preserving every stage gate).

## Flows and shared rules

- **Spec:** `spec → plan → code → review` (`spec.md`, `plan.md`, `execution.md`, `review.md`, optional `pocs/`, optional `pr.md` owned by Review).
- **Bug:** `bug → code → review` (`bug.md`, `execution.md`, `review.md`). `bug` triages first and redirects non-pinpoint problems to `spec`.
- **Guidelines:** [workflow.md](guidelines/workflow.md) (all commands) · [specification.md](guidelines/specification.md) (`spec`) · [poc.md](guidelines/poc.md) (`spec`, only when analysis cannot settle a doubt) · [quality.md](guidelines/quality.md) (`code`, `bug`, `review`) · [review.md](guidelines/review.md) (`review`) · [templates/](templates/).
- **Project knowledge:** Every command reads `.sdd-lite/project-context.md`; `spec`, `code`, `bug`, and `review` also read `.sdd-lite/implementation.md` (if missing, suggest `$sdd-lite init` or warn if the user insists).
