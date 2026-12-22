---
name: sdd-lite
description: "Lightweight spec-driven development workflow for any project. Commands: init (create/update the project context), spec, plan (optional), bug (short flow for a pinpoint bug), code, review. Use when the user invokes $sdd-lite or /sdd-lite <command>, or asks to specify a feature or change, draft an optional plan, implement a task, resolve a bug through the SDD flow, or audit delivered work."
license: MIT
allowed-tools: Read Write Edit Glob Grep Bash(python3:*) Bash(git:*)
metadata:
  version: "1.0"
---

# SDD Lite

## Goal and values

Apply these criteria at every stage of the workflow:

- **Goal:** Being lite means delivering at the same level as other market players (Spec Kit, OpenSpec, Kiro) while eliminating their bureaucracy.
- **Values:**
  - **Economical:** more economical than other players (lower total token spend per delivered feature).
  - **Agile:** more agile than other players (fewer steps, approvals, and user interactions to delivery).
  - **Efficient:** same level as other players (nothing mechanical decided or performed by hand by the agent; no rework).
  - **Effective:** same level as other players (right, safe, reviewed, and documented delivery).
- **Decision rule:** Bureaucracy cuts that drop efficiency or effectiveness below market level do not enter; controls that only add a step without improving efficiency or effectiveness come out.

Invocation: `$sdd-lite <command> [ID or free text]` (Codex) · `/sdd-lite <command> [ID or free text]` (Claude Code and others). `code` takes parameters: `code <scope> [agent=<name>] [commit=no]`, with scope a task ID, `all <target>`, `corrections <target>`, or one `R-NN`/`P-NN` (direct execution by default; `agent=<name>` is optional). If the agent has no native syntax, the user may say "run sdd-lite <command>".

## Dispatch

Take the first word after `sdd-lite` as the command, read **only** that command file (paths relative to this skill's directory), and execute it. The remainder is the user's ID or context.

| Command | File | Purpose | Artifact (in the user's project) |
|---|---|---|---|
| `init` | [commands/init.md](commands/init.md) | Create or refresh the project context and implementation conventions (empty or existing project) | `.sdd/project-context.md`, `.sdd/implementation.md`, enabled backlog (default `.sdd/backlog.md`) |
| `spec` | [commands/spec.md](commands/spec.md) | Define the proportional spec (entry point for non-bug work, risk-triggered alternatives, `Open items` readiness gate, two-level investigation: quick verification or POC) | `.sdd/specs/NNN-name/spec.md`, optional `pocs/POC-NN-slug.md` |
| `plan` | [commands/plan.md](commands/plan.md) | Optional: split a multi-task spec with dependencies or execution waves into tasks with write paths | `.../plan.md` |
| `bug` | [commands/bug.md](commands/bug.md) | One-step flow for a pinpoint bug (replaces spec → plan) | `.sdd/bugs/NNN-name/bug.md` |
| `code` | [commands/code.md](commands/code.md) | Implement a task, `all` tasks (in Plan execution waves or Spec order), or Review corrections (feature **or** bug) directly by default, or via optional worker subagents (`agent=<name>`); local per-task commits | updates the 5-section `execution.md` (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`) in that workflow folder |
| `review` | [commands/review.md](commands/review.md) | Audit the delivered work (feature **or** bug) against the approved contract (`Approved commit`), actual Git diff (including out-of-scope check), and `execution.md`, with severity-rated `R-NN` findings (`critical \| major \| minor`), decision audit (`P-NN`), `Self-review: yes \| no \| unknown` (never inferred), and consolidated top-level `Result: pass \| changes_requested \| blocked` (`pass` awaits final user acceptance) | `review.md` in the feature/bug folder, plus `pr.md` for an enabled feature PR draft |

No command, an unknown command, or `help`: list this table and ask which one to run. Do not guess. By default, execute only the requested command. If the user explicitly requests several commands, Code IDs, or all tasks, execute the requested scope in dependency order and preserve each stage gate; completing a step alone never authorizes the next one.

## Flows

- **Feature:** `spec → plan (optional) → code → review` (artifacts: spec, optional plan, execution, review, an optional PR draft during Review, and optional `pocs/` records from Spec).
- **Bug:** `bug → code → review` (artifacts: bug, execution, review). The bug command triages first; if the problem is not a pinpoint bug it redirects to `spec`.
- `code` executes directly by the session agent by default and delegates to worker subagents only when `agent=<name>` is explicitly passed; `all` follows the Plan's execution waves (or the Spec's `Tasks` order when no `plan.md` exists), and each task ends in a local commit that is never pushed.
- `code` and `review` serve both flows: the ID tells them which (`T…` = feature task, `B…` = bug task) and they work inside that item's folder.

## Deterministic CLI

Mechanical workflow steps are executed by the bundled Python 3 standard-library CLI (`python3 <skill-dir>/scripts/sdd.py <subcommand> ...`, zero third-party dependencies). Every mutating command is **read-only by default** (dry-run preview unless `--apply` is passed; `check` is always read-only) and supports `--json` (`schema_version: 1`) and `--root <path>`:

| Subcommand | Purpose | Mutates with `--apply` |
|---|---|---|
| `new <spec\|bug> <slug> [--id NNN] [--title "..."]` | Allocate next free `NNN` (or validate `--id`), check clean tree, refresh declared `origin/<branch>`, create `feature/NNN-slug` or `fix/NNN-slug`, scaffold `spec.md`/`bug.md`, sync `.sdd/index.md` (specs) | Branch + folder/template + `.sdd/index.md` |
| `list [--status <status>] [--include-bugs]` | List specs (and optionally bugs) filtered by `Status`; preview or regenerate `.sdd/index.md` | `.sdd/index.md` |
| `check <target> [--stage <spec\|plan\|bug\|code\|review>]` | Validate frozen headers, `Status`, readiness gates, `Blocked`/`Status history`, `Approved commit`, post-approval contract-body diff, and stage preconditions | Always read-only |
| `state <target> <status> [--reason "..."] [--return-to <stage>]` | Validate/apply frozen `Status` transitions (`proposed`, `decision pending`, `approved` with automated `C1 → C2` local commits, `blocked`, `resume`, `cancelled`) and sync `.sdd/index.md` (specs) | Target artifact (+ local `C1 → C2` commits on `approved`) + `.sdd/index.md` |
| `evidence <target> [--base <sha>]` | Collect `Approved commit`, `Base commit`, delivery commits, and `- **Changed files:**` from Git into `execution.md` `## References` (append-preserving) | `execution.md` `## References` |

`.sdd/index.md` is tool-generated (`ID | Title | Status | Front | Link`, one row per spec) and read only in `backlog`, `spec`, and `bug` triage — **never** in `code` or `review`.

### What the bundled CLI does and its limits

The CLI is a single readable Python 3 file in this skill's `scripts/` directory, using only the standard library; anyone may open and audit it. Its behavior is bounded as follows:

- **Reads and writes files only inside the project root** (`--root`, default the current directory): `.sdd/` artifacts and templates from this skill. Targets that resolve outside the root (path traversal or symlinks) are refused. It never deletes files or branches.
- **Runs only `git`, from one helper (`run_git`)**, as `git <fixed subcommand> ...` with an argument list and `shell=False`: `rev-parse`, `status`, `show-ref`, `show`, `log`, `diff`, `add`, `commit`, `checkout -b`, and `fetch origin <base-branch>`. No command string is built from input and no other program is started. The local commits are `C1 → C2` approval commits and are never pushed.
- **No network access of its own:** no HTTP, socket, or download code. The only network traffic is the `git fetch origin <base-branch>` of `new --apply`, which contacts the repository's already configured `origin` to refresh the base branch.
- **No credentials or environment harvesting:** it reads no `.env`, key, token, or environment-variable dump.
- **No dynamic code execution** (`eval`, `exec`, `os.system`, `os.popen`, `shell=True`) and no third-party dependency.
- **Dry-run by default:** nothing is written or committed without `--apply`; Git output is treated only as data.

## Stage-to-files map

This map is fixed and static: each stage reads only its own command file (which holds its stage-exclusive rules and procedure), its listed shared guideline(s), its project-knowledge file(s), and its artifact template(s) in [templates/](templates/). No script and no dynamic agent selection of core rule files is used (`<skill-dir>/scripts/sdd.py` performs mechanical workflow operations only). [guidelines/poc.md](guidelines/poc.md) is the sole conditional guideline (`spec` only, at POC level — never during routine specs or quick verifications).

| Stage | Command file (exclusive rules + procedure) | Shared guidelines (always read) | Conditional guideline | Project knowledge |
|---|---|---|---|---|
| `init` | [commands/init.md](commands/init.md) | [guidelines/workflow.md](guidelines/workflow.md) | — | `.sdd/project-context.md`, `.sdd/implementation.md` (if present) |
| `spec` | [commands/spec.md](commands/spec.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/branching.md](guidelines/branching.md) | [guidelines/poc.md](guidelines/poc.md) (only at POC level, never during routine specs or quick verifications) | `.sdd/project-context.md`, `.sdd/implementation.md` |
| `plan` | [commands/plan.md](commands/plan.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/quality.md](guidelines/quality.md) | — | `.sdd/project-context.md`, `.sdd/implementation.md` |
| `bug` | [commands/bug.md](commands/bug.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/branching.md](guidelines/branching.md), [guidelines/quality.md](guidelines/quality.md) | — | `.sdd/project-context.md`, `.sdd/implementation.md` |
| `code` | [commands/code.md](commands/code.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/quality.md](guidelines/quality.md) | — | `.sdd/project-context.md`, `.sdd/implementation.md` |
| `review` | [commands/review.md](commands/review.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/quality.md](guidelines/quality.md) | — | `.sdd/project-context.md`, `.sdd/implementation.md` |

## Project-specific knowledge

This skill is project-agnostic. Project knowledge lives in two files created by `init`: `.sdd/project-context.md` (stack, structure, commands, limits) and `.sdd/implementation.md` (boundaries, contracts, security, data and testing conventions). Every command reads the first; `spec`, `plan`, `bug`, `code`, and `review` also read the second; `sdd.py new` and `sdd.py check` refuse to run when either file is missing, so `init` is the only command that works without them: if `sdd` refuses, stop and run `$sdd-lite init`.

Init also saves independent backlog and feature PR draft preferences in project context. It initializes an enabled backlog from [templates/backlog.md](templates/backlog.md), or reuses its documented active in-project path. Existing files and manual entries survive refresh or decline. Init creates no PR draft; other commands do not ask preference questions. See [commands/init.md](commands/init.md) for preference resolution rules.
