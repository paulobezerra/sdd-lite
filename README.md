# SDD Lite

Lightweight **spec-driven development** as a single, globally installable agent skill. Install once, run `$sdd-lite <command>` in any project.

📖 **Docs:** https://paulobezerra.github.io/sdd-lite/

## Install

```bash
npx skills add paulobezerra/sdd-lite -g
```

## Security: what runs on your machine

**The installer shows security warnings for this skill, and that is expected.** As of December 2026:

- **Socket, 1 alert:** `autopilot` runs agents with permission prompts turned off and runs your project's quality gate command.
- **Snyk, medium risk:** `refine` starts a Docker container that stays running.

Both come from the optional unattended mode. Neither report found malicious code. The installer preselects "No" when a skill has warnings; choose "Yes" if you accept the risk described here.

- **Manual commands** (`init`, `backlog`, `spec`, `plan`, `bug`, `code`, `review`) are Markdown instructions. They run no script from this skill, need no Docker, and leave your agent's own permission settings as they are.
- **`telegram-bot` is opt-in and host-only.** It runs a detached Python 3 standard-library poller on the host (no inbound port, no Docker, no bot library) bound to one canonical checkout at a time. Your BotFather token and paired private chat ID are stored in `~/.config/sdd-lite/telegram.env` (mode `0600`, outside the repository and container), never logged, and verified by a fresh 6-digit OTP on every `status=on` in an interactive host terminal. Group/channel messages and foreign private chats are ignored. Limitations: `status=on` requires a host TTY, only one checkout is active per host daemon, and monitoring/control commands require their host integration modules.
- **`refine` and `autopilot` are opt-in and higher risk.** `refine` builds a Docker container that stays running. Inside it, `autopilot` runs coding agents **with their permission prompts turned off**, plus your project's quality gate command, so that work can continue without you.

What the container setup limits: agents run as a non-root user with no extra privileges and no Docker socket; `.env.local` and Git's hooks and configuration are protected; API keys are removed from agent processes; `origin` points to a private copy, so agents do not push to your remote.

What it does **not** limit: agents can change or delete files in the mounted project folder, use the network, and read the agent logins stored in the container. Delivery steps that you approve in `refine` run on your host, outside the container, with your access.

Use `autopilot` only on projects you trust, with your work committed and pushed. Never run `scripts/deliver.py` outside the container. The code is short and open: [`deliver.py`](skills/sdd-lite/scripts/deliver.py), [`host-deliver.sh`](skills/sdd-lite/scripts/host-deliver.sh). Scan results: [skills.sh](https://skills.sh/paulobezerra/sdd-lite/sdd-lite).

## Quick start

1. `$sdd-lite init`: creates `.sdd-lite/project-context.md` and `.sdd-lite/implementation.md` (and migrates an existing `.specs/` layout when present). Interviews you on an empty project; analyzes the code on an existing one. Saves independent choices for a project backlog and spec PR drafts; initializes the backlog when enabled.
2. `$sdd-lite backlog <prompt or intention>` (or `<path.md>`) turns product intent into ordered spec entries. If the backlog preference is unresolved, a successful write enables it.
3. `$sdd-lite refine [ID]` prepares one or all pending/ready backlog items for unattended delivery with the owner. Docker is required for refinement; manual workflows remain available without it.
4. New capability: `$sdd-lite spec` → `plan` → `code` → `review`.
5. Pinpoint defect: `$sdd-lite bug` → `code` → `review`.

Syntax: `$sdd-lite <command> [ID or free text]` in Codex, `/sdd-lite <command> ...` in Claude Code and similar agents. A new chat or cleared context (`/clear`) is recommended for each command, but not required. You may explicitly request multiple commands in one chat. `code` takes parameters: `$sdd-lite code all 005 agent=general-purpose` (see Code below).

## Commands

| Command | What it does | Writes |
|---|---|---|
| `init` | Creates/refreshes the project context and implementation conventions (interview, analysis or refresh mode) and migrates `.specs/` to `.sdd-lite/` | `.sdd-lite/project-context.md`, `.sdd-lite/implementation.md`, enabled backlog (default `.sdd-lite/backlog.md`) |
| `backlog` | Turns a prompt, short intention, or Markdown file into ordered spec items with need, outcome, user decisions, agent proposals, and open points. A valid write enables an unresolved backlog preference; a saved disabled choice stops it | Configured project backlog; unresolved preference in `.sdd-lite/project-context.md` |
| `autopilot` | Delivers ready items unattended to the project's Definition of Done (`end-of-run` or `per-feature` pace; production credentials stay on the host) | Spec branches, `.autopilot/delivery.sh`, logbooks |
| `telegram-bot` | Manages the optional host-only Telegram control daemon (`telegram-bot status=on\|off\|status`); `on` pairs/unlocks via private-chat 6-digit OTP in a host terminal (`off`/`status` are noninteractive). Fresh-checkout example: `python3 ~/.agents/skills/sdd-lite/scripts/telegram_daemon.py --project "$(pwd)" status=on` | `~/.config/sdd-lite/` (`telegram.env` mode `0600`, outside checkout) |
| `refine` | Studies current delivery, settles Definition of Done and delivery means with the owner, and prepares the isolated environment, CLIs, and agent routing configuration | configured backlog, Init artifacts, `.autopilot/`, optional backlog POCs |
| `spec` | Defines the product need and technical contract, creates `spec/NNN-name`, and presents complete option cards and a viability matrix (or evidence for a single viable option). A readiness gate blocks approval while decisions are open or credentials, permissions and access are undefined. A POC is a last resort, authorized and decided by you | `.sdd-lite/specs/NNN-name/spec.md`, optional `…/pocs/POC-NN-slug.md` |
| `plan` | Splits the spec into vertical tasks (`TNNN-XX`) with write paths and execution waves | `…/plan.md` |
| `bug` | Triage, root cause and a regression-test task (`BNNN-XX`); creates `fix/NNN-name`; does not fix. `bug.md` cannot be approved with open decisions or unnamed credentials | `.sdd-lite/bugs/NNN-name/bug.md` |
| `code` | A tech-lead orchestrator runs worker subagents: `code <scope> agent=<name> [reviewer=<name>] [commit=no]`, with scope a task ID, `all <target>`, `corrections <target>`, or one `R-NN`/`P-NN`. Records `PENDING` or `SUCCESS`, evidence, decisions, and handoff; commits each task locally | appends to `execution.md` in the spec/bug folder |
| `review` | Independently audits the delivery against approved criteria, code, diff, and checks, including a decision audit of Code's decisions (`P-NN`); re-audits corrections in the same file | `review.md` in the spec/bug folder, plus `pr.md` for enabled spec drafts |

## Code: orchestrator and workers

`code` asks for the scope and the `agent` when either is missing, before writing anything. The `agent` parameter authorizes subagents; a single ID authorizes only that ID, while `all` or `corrections` authorizes a sequential or parallel multi-task run. If the running agent cannot start subagents or the named agent is unknown, Code stops and lists the options. `agent=none` (or insisting) overrides this after a warning that there is no parallelism and the context grows with each task; the orchestrator then runs the scope itself.

With `all`, the Plan's execution waves decide what runs together: tasks in a wave have no mutual dependency and no overlapping write paths, and a later wave starts only after the earlier one ends. Each worker handles one task inside its declared write paths and fills its own slot in `execution.md`; the orchestrator re-runs the task gate in a task review and closes the run with a summary. A task blocked by a missing business or technology decision, credential or permission ends `PENDING` with an upstream deficiency and the run continues with the rest. Each task ends in a **local commit** (`commit=no` disables it); Code never pushes. Bug tasks and Review corrections run under the same rules.

When Spec cannot settle a doubt by analysis, you may authorize a proof of concept: a small, throwaway experiment recorded in `pocs/` and kept on a local `poc/NNN-POC-NN-slug` branch that is never pushed or merged. POC code is never an input to Plan or Code. Review's decision audit checks Code's decisions and POC reuse, and a blocking `P-NN` point keeps the Review from `complete`.

Init resolves each optional preference from a saved enabled/disabled value first, then documented active use in either existing project document, then a separate yes/no question. It saves each answer immediately. An existing in-project target must be referenced as actively used; samples, stale links and unreferenced files leave the question open. A saved decline wins over detected use. Init reuses a documented backlog path or creates `.sdd-lite/backlog.md` in the configured artifact language, preserving existing files and manual entries on refresh or decline. Init records the PR preference without creating a PR draft. The `backlog` command may enable an unresolved backlog preference after a successful write; a saved decline still wins. Missing preferences otherwise leave legacy commands usable.

With a backlog enabled, `$sdd-lite spec 012` starts a spec from the unique item with ID 012 at the configured backlog path. A missing or ambiguous item, or a number shared by an existing spec and a different backlog item, is reported before creating a branch; use the full ID to choose. Free-text specs skip numbers reserved by backlog items. You can also describe a need directly with `$sdd-lite spec add a calendar export`.

Use `$sdd-lite backlog add a calendar export for team leads` or `$sdd-lite backlog product-brief.md` to draft backlog entries. The command preserves existing items and statuses, assigns the lowest free IDs, and leaves the source file unchanged. Unconfirmed choices stay in proposals; unresolved technical points are left for `refine`. Use `$sdd-lite refine 012` for one item or `$sdd-lite refine` for all pending and ready items.

## Flows

```
Spec:     spec → plan → code → review               (spec, plan, execution, review, optional PR draft)
Bug:      bug → code → review                       (bug, execution, review)
```

`bug` only accepts pinpoint defects (clear expected behavior, local cause, no contract change, migration or design choice) and redirects everything else to the spec flow. `code` and `review` serve both flows; the ID prefix (`T…` / `B…`) selects the folder.

With spec PR drafts enabled, Review writes a copyable title and description to `pr.md` beside `review.md`, including when findings remain open. Every audit, including the first, refreshes an existing draft (such as a hand-written one) with current check results and preserves compatible contributor edits. Opening or publishing a PR is a separate action.

## Rules in short

- **Explicit approval** of Spec and Plan (or Bug) before the next stage, represented only by `Status: approved` in that artifact.
- **Immutable inputs:** Each stage preserves approved upstream contracts. Code records status only in `execution.md`; Review checks those claims independently and records findings in `review.md`.
- **Context advice:** a new chat or cleared context is recommended, never required; context does not create a gate.
- **Evidence over claims:** only checks actually run count; a task review re-runs each task's gate before `SUCCESS`.
- **Never blocks you:** rule exceptions are explained and recorded when you insist.
- **Safe by default:** no push, deploy or destructive operation without your request. The only commits are Code's local task commits (never pushed; `commit=no` disables them). Subagents start only with the `agent` parameter.

## What lands in your project

```
.sdd-lite/
├─ project-context.md      what the project is (stack, structure, commands, limits)
├─ implementation.md       how code is written here (observed / decided / assumption)
├─ backlog.md              optional; Init creates when enabled (or reuses a custom path)
├─ specs/NNN-name/         spec.md, plan.md, execution.md, review.md, optional pr.md and pocs/
└─ bugs/NNN-name/          bug.md, execution.md, review.md
```

## Repository layout

```
skills/sdd-lite/
  SKILL.md        router: dispatches on the command
  commands/       one file per command
  guidelines/     workflow, specification, poc, quality, review
  templates/      one per artifact
docs/index.html   project home (GitHub Pages)
```

Project-specific artifacts live in the consuming repository. An existing backlog can keep its documented location outside `.sdd-lite/`.

## Upgrading from v1 to v2

When bootstrapping `release/v2.0` from v1:
1. Deliver and verify `021-unify-feature-and-spec` under v1 until the host pauses with `BOOTSTRAP_PAUSE after 021-unify-feature-and-spec` (`021` keeps the legacy `.specs/` tree and item `020` on its branch for v1 compatibility).
2. Switch to v2, run `$sdd-lite init` to migrate `.specs/` to `.sdd-lite/`, and commit and push the migration on `release/v2.0` before running `022`.
3. Resume `$sdd-lite autopilot` to import the verified `021` checkpoint and continue with `022+`.
4. At `BOOTSTRAP_PAUSE after 022`, replace `.autopilot/autopilot.json` with `.autopilot/autopilot.v2.json` (the new runner rejects the legacy `models`, `reserves`, `author_row` and `session_quota` keys), commit it on `release/v2.0`, and resume `$sdd-lite autopilot`.

## License

SDD Lite is available under the [MIT License](./LICENSE).

## Publishing the docs

GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / `/docs`**.

Run `$sdd-lite autopilot` after refinement to deliver ready items to the project's Definition of Done (`end-of-run` or `per-feature` pace, keeping production credentials strictly on the host). Agents are generic: each `clis` entry is an argv template with its own output parser and quota probe, and an offline local model (for example Ollama through `opencode`) is a zero-cost node whose host service and context settings `refine` probes before use. See [autopilot](skills/sdd-lite/commands/autopilot.md). Manual workflows do not require Docker.
