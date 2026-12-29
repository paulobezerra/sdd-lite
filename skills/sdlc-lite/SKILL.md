---
name: sdlc-lite
description: "Lightweight SDLC for governed AI use in any project, with a versioned artifact at every step. Commands: init (create/update the project context), backlog (optional, one file of ordered items per front), spec, plan (optional), bug (short flow for a pinpoint bug), code, review, doc (optional, documents the system as it is today), archive (on request, takes an item or front out of the working tree under a tag). Use when the user invokes $sdlc-lite or /sdlc-lite <command>, or asks to shape a backlog or front, specify a feature or change, draft an optional plan, implement a task, resolve a bug through the SDLC flow, audit delivered work, document current behavior and decisions, or archive an item or front."
license: MIT
allowed-tools: Read Write Edit Glob Grep Bash(python3:*) Bash(git:*)
metadata:
  version: "1.0"
---

# SDLC Lite

## Goal and values

Apply these criteria at every stage of the workflow:

- **Goal:** Govern the use of AI in software development with a lightweight SDLC, in which every agent step leaves a versioned artifact.
- **Values:**
  - **Traceable:** each step leaves a versioned artifact, anchored in Git commits.
  - **Controlled:** the agent never approves its own contract (spec, plan, bug), and nothing is pushed without your request.
  - **Verifiable:** review audits the delivery against the recorded contract and the real diff, and only checks actually run count.
  - **Lightweight:** fewer steps, approvals, interactions, and tokens than a full corporate SDLC; nothing mechanical decided or performed by hand by the agent; no rework.
- **Decision rule:** A control enters only if it improves traceability, control, or verification; a step that improves none of them comes out.

Invocation: `$sdlc-lite <command> [ID or free text]` (Codex) · `/sdlc-lite <command> [ID or free text]` (Claude Code and others). `code` takes parameters: `code <scope> [agent=<name>] [commit=no]`, with scope a task ID, `all <target>`, `corrections <target>`, one `R-NN`/`P-NN`, or a free-text instruction (`code "<text>"`, `code <ID> "<text>"`; direct execution by default; `agent=<name>` is optional). If the agent has no native syntax, the user may say "run sdlc-lite <command>".

## Dispatch

Take the first word after `sdlc-lite` as the command, read **only** that command file (paths relative to this skill's directory), and execute it. The remainder is the user's ID or context. One exception: in change mode, when the user chooses **open the spec now** from a risk warning, that choice is the explicit request to run `spec`, and `code` then also reads [commands/spec.md](commands/spec.md); no other stage reads another stage's command file.

| Command | File | Purpose | Artifact (in the user's project) |
|---|---|---|---|
| `init` | [commands/init.md](commands/init.md) | Create or refresh the project context and implementation conventions (empty or existing project) | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `backlog` | [commands/backlog.md](commands/backlog.md) | Optional: shape a front of work (objective plus ordered items, no execution state) and see each item's state | `.sdlc/backlog/<front>.md` |
| `spec` | [commands/spec.md](commands/spec.md) | Define the proportional spec (entry point for non-bug work, risk-triggered alternatives, `Open items` readiness gate, two-level investigation: quick verification or POC) | `.sdlc/specs/NNN-name/spec.md`, optional `pocs/POC-NN-slug.md` |
| `plan` | [commands/plan.md](commands/plan.md) | Optional, on the user's request or for parallel subagents: split a spec into tasks with write paths and execution waves | `.../plan.md` |
| `bug` | [commands/bug.md](commands/bug.md) | One-step flow for a pinpoint bug (replaces spec → plan) | `.sdlc/bugs/NNN-name/bug.md` |
| `code` | [commands/code.md](commands/code.md) | Implement a task, `all` tasks (in Plan execution waves or Spec order), or Review corrections (feature **or** bug) directly by default, or via optional worker subagents (`agent=<name>`); local per-task commits | updates the 5-section `execution.md` (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`) in that workflow folder; with a free-text instruction (`code "<text>"` or `code <ID> "<text>"`) it records a change record under `.sdlc/changes/` or a new round on a delivered item (see [guidelines/change.md](guidelines/change.md)) |
| `review` | [commands/review.md](commands/review.md) | Audit the delivered work (feature **or** bug) against the approved contract (`Approved commit`), actual Git diff (including out-of-scope check), and `execution.md`, with severity-rated `R-NN` findings (`critical \| major \| minor`), decision audit (`P-NN`), `Self-review: yes \| no \| unknown` (never inferred), and consolidated top-level `Result: pass \| changes_requested \| blocked` (`pass` awaits final user acceptance) | `review.md` in the feature/bug folder, plus `pr.md` for an enabled feature PR draft |
| `doc` | [commands/doc.md](commands/doc.md) | Optional, on request: `doc`, `doc <id>`, or `doc <area>` writes what the system does today, by capability (OpenSpec format), and hard-to-reverse decisions (MADR), from the code; not a step or gate of any flow; commits nothing | `docs/specs/<capability>.md`, `docs/decisions/NNNN-<title>.md`, optional `.sdlc/keywords.properties` |
| `archive` | [commands/archive.md](commands/archive.md) | On request only: `archive <backlog\|spec\|bug\|change> <id\|slug>` takes a front or item out of the working tree, keeping its ID, references, and content under a tag | tag `archive/<type>/<id\|slug>` plus one local removal commit |

No command, an unknown command, or `help`: list this table and ask which one to run. Do not guess. By default, execute only the requested command. If the user explicitly requests several commands, Code IDs, or all tasks, execute the requested scope in dependency order and preserve each stage gate; completing a step alone never authorizes the next one.

## Flows

- **Backlog (optional):** `backlog → spec` or `bug` per item; an item's `Key` as input (`spec SDLC-011`), or `<front>/<item>`, makes `spec` and `bug` run `sdlc new --from-backlog`.
- **Feature:** `spec → plan (optional) → code → review` (artifacts: spec, optional plan, execution, review, an optional PR draft during Review, and optional `pocs/` records from Spec).
- **Documentation (optional, outside the flows):** `doc [<id>|<area>]`, at any time after `init`.
- **Archive (on request, outside the flows):** `archive <type> <id|slug>`; the tag is the only record, and recovery is plain Git.
- **Bug:** `bug → code → review` (artifacts: bug, execution, review). The bug command triages first; if the problem is not a pinpoint bug it redirects to `spec`.
- `code` executes directly by the session agent by default and delegates to worker subagents only when `agent=<name>` is explicitly passed; `all` follows the Plan's execution waves (or the Spec's `Tasks` order when no `plan.md` exists), and each task ends in a local commit that is never pushed.
- **Change (instruction):** `code "<instruction>" → review`. No spec, plan, or approval: the instruction is the contract, recorded as `I-NN` items in `.sdlc/changes/<ID>[-<slug>]/execution.md`. Only the five risk triggers stop the agent, with one warning before any change. `code <ID> "<instruction>"` on a delivered item is a **round**: a dated entry in that item's `execution.md` and `review.md`, on a branch the user chooses. All change-mode rules live in [guidelines/change.md](guidelines/change.md).
- `code` and `review` serve all flows: the folder holding the item tells them which (`sdlc` resolves the ID, which may be `NNN` or an external ID; task IDs are `T<ID>-XX` and `B<ID>-XX`) and they work inside that item's folder.

## Deterministic CLI

Mechanical workflow steps are executed by the bundled Python 3 standard-library CLI (`python3 <skill-dir>/scripts/sdlc.py <subcommand> ...`, zero third-party dependencies). Every mutating command is **read-only by default** (dry-run preview unless `--apply` is passed; `check` is always read-only) and supports `--json` (`schema_version: 1`) and `--root <path>`:

| Subcommand | Purpose | Mutates with `--apply` |
|---|---|---|
| `new <spec\|bug\|change> [<slug>] [--id <ID>] [--title "..."] [--relates-to <IDs>] [--base <branch>] [--branch-name <name>]`; `new <spec\|bug> --from-backlog <Key>` (or `<front>/<item>`) | Allocate the next free `NNN` across specs, bugs, and changes (or validate `--id`: 1 to 16 characters of letters, digits, `_`, `-`, `.`, never reformatted), refresh `origin/<base>` (the `--base` the agent passes, else the one declared in `project-context.md`; when neither is clear the agent asks the user), create `feature/<ID>-slug`, `fix/<ID>-slug`, or `change/<ID>[-slug]` (or the `--branch-name` the agent passes, recorded in the item's `Branch` header) without requiring a clean tree: the user's changes stay untouched and out of its files, and when Git refuses the switch its own error is shown, scaffold `spec.md`/`bug.md` (slug required) or a change record's `execution.md` (slug optional), write `Relates to:`, sync `.sdlc/index.md` (specs). With `--from-backlog` (no slug, no `--id`): slug and title come from the item, the ID is its `Key` (found across the fronts) or the next free `NNN`, the artifact links the item, and the item gets its `ID` line; refused before any change for an unknown front, item, or `Key`, a `Key` in more than one item (all named), an item that already has an ID here or on a known branch, one missing from the front on `origin/<base>`, or an invalid front in the working tree; copies on other branches are only read, never validated. The ID of an archived item is never reused, and `--relates-to` accepts it | Branch + folder/template + `.sdlc/index.md` + the item's `ID` line |
| `backlog [<front>] [--base <branch>]` | List the fronts (`active` \| `finished`) or a front's items (`no spec or bug` \| `in progress` \| `delivered` \| `missing`), from the working tree and known references, with no fetch; refuses an invalid front in the working tree, with the messages of `check`. An archived item's state comes from its tag | Always read-only |
| `list [--status <status>] [--include-bugs]` | List specs (and optionally bugs) filtered by `Status`; preview or regenerate `.sdlc/index.md` | `.sdlc/index.md` |
| `new <plan\|review\|pr> <item>`, `new poc <item> <slug>`, `new front <front>`, `new <project-context\|implementation>` | Create the skeleton of any other `.sdlc/` file from its template, with headers, sections, and date filled; no branch, no ID; refused when the file exists, the item is missing, or the kind is unknown. The project files need no earlier `init` | The one new file |
| `check <target> [--stage <spec\|plan\|bug\|code\|review>] [--round]` | Validate frozen headers, `Status`, readiness gates, `Blocked`/`Status history`, `Approved commit`, post-approval contract-body diff, `Relates to:` IDs (an archived ID passes; one deleted without archiving only warns), and stage preconditions; also for every `.sdlc/` artifact (POC records, `pr.md`, and the project files included): required headers and sections, leftover template markers, and item formats, which block a contract not yet approved and a change record, and only warn on approved items and rounds; a change record needs a filled instruction (it has no artifact to approve); in round mode an item's approval problems are reported as `warnings` (exit code 0) while `blocked` and `cancelled` still block; with a front file (`.sdlc/backlog/<front>.md`) or a documentation file (`docs/specs/<capability>.md`, `docs/decisions/NNNN-<title>.md`), no `--stage`, validate its structure, not its prose, and report line and reason | Always read-only |
| `state <target> <status> [--reason "..."] [--return-to <stage>]` | Validate/apply frozen `Status` transitions (`proposed`, `decision pending`, `approved` with automated `C1 → C2` local commits, `blocked`, `resume`, `cancelled`; an approved spec or bug may return to its pre-approval status when an instruction changes a criterion) and sync `.sdlc/index.md` (specs; on `approved` the regenerated index goes into the `C2` commit, so the tool never leaves its own file dirty, and `C1` also carries the backlog front when its only change is the approved item's `ID` line; any other uncommitted change there stops the approval); refuses a change record | Target artifact (+ local `C1 → C2` commits on `approved`) + `.sdlc/index.md` |
| `evidence <target> [--base <sha>]` | Collect `Approved commit`, `Base commit`, delivery commits, and `- **Changed files:**` from Git into `execution.md` `## References` (append-preserving); a change record has no upstream contract, and a round's commits are `Base commit..HEAD` of its entry | `execution.md` `## References` |
| `round <target> [--branch <continue\|new>] [--base <branch>] [--branch-name <name>]` | Report the branch situation of a delivered item (whether its folder is on `origin/<base>`, the branch holding its latest round, the next round number, the new branch), fetching `origin` references only; with `--branch` execute the user's choice and write the `Pending round: N` marker in `review.md` (`continue` merges, so it needs a clean tree; `new` does not). `--base` and `--branch-name` name the base and the branch when they are off the project's pattern. Shows Git's own error and stops on any Git failure; never rebases, force-pushes, or chooses | Local branch + `review.md` marker, only with `--branch … --apply` |
| `archive <backlog\|spec\|bug\|change> <id\|slug> [--undelivered] [--base <branch>]` | Tag `archive/<type>/<id\|slug>` on the commit that holds the item, then remove its folder (and a spec's index row) or the front file in one local commit, never pushed; prints the push and recovery commands. Refuses uncommitted or untracked changes in the item, an ambiguous or unknown ID, an existing tag, and, without `--undelivered`, anything not delivered by the `backlog` rule. A Git refusal leaves everything as before. `check`, `state`, and `round` targeting an archived item that is not on disk are refused naming the tag | Tag + removal commit |

Every `.sdlc/` file is created by the tool and checked with `check`; editing one by hand is strongly discouraged.

`.sdlc/index.md` is tool-generated (`ID | Title | Status | Front | Link`, one row per spec) and read only in `backlog`, `spec`, and `bug` triage — **never** in `code` or `review`.

### What the bundled CLI does and its limits

The CLI is a single readable Python 3 file in this skill's `scripts/` directory, using only the standard library; anyone may open and audit it. Its behavior is bounded as follows:

- **Reads and writes files only inside the project root** (`--root`, default the current directory): `.sdlc/` artifacts, the `docs/specs/` and `docs/decisions/` files it checks, and the templates and `keywords.properties` of this skill. Targets that resolve outside the root (path traversal or symlinks) are refused. It never deletes files, branches, or tags, with one exception, `archive`, which removes the named item or front in a commit and keeps it under a tag; besides that, a refused approval removes the `.sdlc/index.md` it had just created, and a refused archive the tag it had just created.
- **Runs only `git`, from one helper (`run_git`)**, as `git <fixed subcommand> ...` with an argument list and `shell=False`: `rev-parse`, `status`, `show-ref`, `show`, `log`, `diff`, `add`, `commit`, `rm` and `tag` (`archive` only), `checkout` (`-b`; `-- <path>` to undo a refused archive), `merge` (and `merge --abort`), `for-each-ref`, `ls-tree`, `ls-files`, `update-index`, `update-ref` (a refused approval puts back the staging area and `HEAD`), and `fetch origin`. No command string is built from input and no other program is started. The local commits are `C1 → C2` approval commits and `archive` removal commits, and are never pushed.
- **No network access of its own:** no HTTP, socket, or download code. The only network traffic is the `git fetch origin` of `new --apply` and of `round` (also without `--apply`), which contact the repository's already configured `origin` to refresh remote-tracking references only; `round` without `--branch … --apply` changes no file and no local branch.
- **No credentials or environment harvesting:** it reads no `.env`, key, token, or environment-variable dump.
- **No dynamic code execution** (`eval`, `exec`, `os.system`, `os.popen`, `shell=True`) and no third-party dependency.
- **Dry-run by default:** nothing is written or committed without `--apply`; Git output is treated only as data.

## Stage-to-files map

This map is fixed and static: each stage reads only its own command file (which holds its stage-exclusive rules and procedure), its listed shared guideline(s), its project-knowledge file(s), and its artifact template(s) in [templates/](templates/). No script and no dynamic agent selection of core rule files is used (`<skill-dir>/scripts/sdlc.py` performs mechanical workflow operations only). [guidelines/poc.md](guidelines/poc.md) (`spec` only, at POC level — never during routine specs or quick verifications) and [guidelines/change.md](guidelines/change.md) (`code` and `review` only, when the target is a change record or a round) are the only conditional guidelines.

| Stage | Command file (exclusive rules + procedure) | Shared guidelines (always read) | Conditional guideline | Project knowledge |
|---|---|---|---|---|
| `init` | [commands/init.md](commands/init.md) | [guidelines/workflow.md](guidelines/workflow.md) | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` (if present) |
| `backlog` | [commands/backlog.md](commands/backlog.md) | [guidelines/workflow.md](guidelines/workflow.md) | — | `.sdlc/project-context.md` |
| `spec` | [commands/spec.md](commands/spec.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/branching.md](guidelines/branching.md) | [guidelines/poc.md](guidelines/poc.md) (only at POC level, never during routine specs or quick verifications) | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `plan` | [commands/plan.md](commands/plan.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/quality.md](guidelines/quality.md) | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `bug` | [commands/bug.md](commands/bug.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/branching.md](guidelines/branching.md), [guidelines/quality.md](guidelines/quality.md) | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `code` | [commands/code.md](commands/code.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/quality.md](guidelines/quality.md) | [guidelines/change.md](guidelines/change.md) (only for an instruction: a change record or a round) | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `review` | [commands/review.md](commands/review.md) | [guidelines/workflow.md](guidelines/workflow.md), [guidelines/quality.md](guidelines/quality.md) | [guidelines/change.md](guidelines/change.md) (only for a change record or a round) | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `doc` | [commands/doc.md](commands/doc.md) | [guidelines/workflow.md](guidelines/workflow.md) | — | `.sdlc/project-context.md`, `.sdlc/implementation.md` |
| `archive` | [commands/archive.md](commands/archive.md) | [guidelines/workflow.md](guidelines/workflow.md) | — | `.sdlc/project-context.md` |

## Project-specific knowledge

This skill is project-agnostic. Project knowledge lives in two files created by `init`: `.sdlc/project-context.md` (stack, structure, commands, limits) and `.sdlc/implementation.md` (boundaries, contracts, security, data and testing conventions). Every command reads the first; `spec`, `plan`, `bug`, `code`, `review`, and `doc` also read the second; `sdlc.py new` and `sdlc.py check` refuse to run when either file is missing, so `init` is the only command that works without them: if `sdlc` refuses, stop and run `$sdlc-lite init`.

Init also saves the feature PR draft preference in project context and creates no PR draft; other commands do not ask preference questions. The backlog needs no preference: the `backlog` command creates it when the user wants one. See [commands/init.md](commands/init.md) for preference resolution rules.
