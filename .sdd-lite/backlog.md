# BACKLOG — SDD Lite

**Updated:** 2026-12-19 · **Artifact language:** English

Start a spec with `$sdd-lite spec <ID>` (or `/sdd-lite spec <ID>`). Items are in delivery order; each may rely on the ones before it. Backlog status does not grant approval.

**Item statuses:** `pending` → `ready` (refined, nothing left to ask) → `spec created` → `delivered` (pull request merged into `main`).

## Goal

Deliver a refined backlog without supervision, with three new commands: `backlog`, `refine`, and `autopilot`. The existing commands, stages, artifacts, and gates stay as they are. A simple feature must use few tokens and take less than 30 minutes. Manual use keeps working without Docker.

SDD Lite stays lite: no parallel flow, size classes, time targets for tests, or other new bureaucracy.

**Final validation:** after 006 to 009, run the three commands from start to finish on a small new project, a link shortener chosen by the user.

## Items

### 006-no-leftover-tests · `delivered`

- **Need:** TDD leaves behind tests that only helped to implement. They detect no regression and make the quality gate slow, around 15 minutes in some projects.
- **Intended outcome:** When a task ends, only tests that protect a business rule or detect a regression remain.
- **Decisions:** TDD stays; tests that only helped to implement are deleted before the task is complete. A test stays if it breaks when behavior changes, not when code is refactored. Only passing tests created in the same feature may be deleted, so deletion never hides a failure; what was deleted is recorded in `execution.md`. Review reports leftover tests. Prefer unit tests for business rules and keep end-to-end tests for the main paths: in a measured real project, 749 unit tests took 15 seconds, so they were not the slow part.
- **Open:** None.

### 007-backlog-command · `delivered`

- **Need:** Turning a business intention into a usable list of features is manual work.
- **Intended outcome:** `backlog` takes a prompt, a `.md` file, or only an intention, and refines it into a list of features in the project's `backlog.md`, preserving what is already there.
- **Decisions:** it covers the product need; technical decisions belong to `refine`. Items are ordered by delivery and carry need, outcome, decisions, and open points, as in this file. What the user decided is kept apart from what the agent proposes. Running the command enables the project backlog if the preference is unresolved.
- **Open:** None.

### 008-refine-command · `delivered`

- **Need:** Any decision, credential, or tool missing from the backlog stops unattended work. Such a stop is a failure of `refine`.
- **Intended outcome:** `refine` settles every technical decision with the user and leaves a working isolated environment, so an item marked ready needs no further interaction.
- **Decisions about items:**
  - General decisions go to the existing Init artifacts; decisions of one item stay in the item.
  - Credentials, destructive actions, external costs, and contradictions are settled here. An item may depend on an earlier item of the backlog, recorded as `Depends on`; it is not ready if it depends on, or promises, anything else that does not exist yet.
  - A doubt that analysis cannot settle gets its POC here, authorized and decided by the user, recorded next to the backlog and started from the integration branch. Spec keeps its POC for manual use. Most items need none.
  - `.env.local` exists, is ignored by Git, and has what the work needs; only variable names are ever shown.
- **Decisions about the environment:**
  - Isolation is the requirement and Docker is the default way to get it. Check Docker first; without it, explain and leave items `pending`.
  - The container works directly in the user's project folder, mounted in it, so the user sees every change in the IDE as it happens. There is no copy to transfer or synchronize. The user does not edit the project during a run.
  - `.env.local` and other ignored secret files are covered by an empty read-only file, so agents never see them. `.git/hooks` and `.git/config` are read-only for agents. Installed dependencies such as `node_modules` live in a container volume.
  - `refine` creates the environment with the project's own runtime and tools, then runs the project's quality gate inside it. A project without a useful gate gets one before any item is ready.
  - Every configured agent CLI is proved by use, in this order: runs, reaches its service, is logged in, answers, edits and commits alone, still works after the container is recreated. Do all logins before recreating the container, because recreation closes them.
  - Logins use the user's subscription, not an API key, and live in a volume that holds the agent's whole home directory. They never enter Git or the image.
- **Decisions about models:**
  - `refine` proposes the model table used by `autopilot`: one row per role and one column per configured CLI, with models in the same row equivalent in cost and ability. It looks up current published prices and benchmarks online, cites them, and presents the table; the user decides.
  - The table is judged for the whole process and for the CLIs the user has, by cost per delivered feature including corrections: an early error contaminates everything after it. Where Top costs little more than Strong, propose Top for Feature, Spec, and Plan. Note the prices that rise with context size.
  - Never compare models with local test runs, which waste quota. The only local check is the one above: each CLI logs in and works in the container.
  - The decided table is saved with the project's general decisions, stays editable, and is asked again only when the user wants to change it or a CLI is added. The table in item 009 is this repository's and serves as the example.
- **Definition of Ready:** no open question; environment and quality gate running; CLIs proved; model table decided by the user.
- **Open:** None.

### 009-autopilot-command · `delivered`

- **Need:** Each feature waits for the user to approve every stage and to start the next one.
- **Intended outcome:** `autopilot` goes through the ready items inside the isolated environment. For each one, an orchestrator that lives only for that feature follows the main flow, approves each stage, decides silently, and records everything.
- **Decisions about the loop:**
  - A script shipped with the skill controls the loop; AI is called only to write or to judge. It runs detached inside the container with the container's Python, so the host needs only Docker and Git.
  - Each feature uses three agent sessions: Feature, Spec, and Plan together; Code; Review together with its corrections. When the plan has a single task, the Code session implements it directly, without an orchestrator, a worker, or a task review, because the independent Review follows; with more tasks, each one has its own worker. Memory between sessions lives in the artifacts and the logbook. An independent approver, never the author, approves Feature, Spec, and Plan in one pass. Review sets its own Status.
  - The script trusts results, not claims or exit codes: it checks files, commits, and runs the quality gate itself. Every call has a time limit.
  - The run starts only from a clean working tree, or resumes its own feature branch. Inside the container, `origin` resolves to a private bare repository in a container volume: each delivered feature is integrated there, and the next one starts from it. The feature branches are already in the user's repository when the run ends; the user's local integration branch is not touched. Nothing reaches the user's remote except the final push or pull request, made on the host.
  - A blocked item stops with its dependents; the others continue. The run can resume from the artifacts. Corrections are limited to two rounds.
  - The check before the run is cheap and uses no AI.
- **Decisions about agents:**
  - The agent and model of each role are configurable and may be an external CLI, for example Claude Code calling Antigravity for `code`.
  - Before each session, the script reads the remaining quota and picks the cheapest model that can do the work, to deliver the most within each quota window. Strong models write specs and decide; cheap ones do repetitive work; a model that fails twice gives way to a stronger one; an exhausted quota moves the work to an equivalent model. Change agents only between sessions.
  - Use the table the user decided in `refine`; the one below is this repository's. Models in the same row are equivalent: the role sets the row, and the remaining quota sets the column. Codex comes first; a CLI at its reserve gives way to the next one in the row, and with no quota left the run waits for a reset. Claude Code has the largest reserve because the user works with it. The logbook records the quota before and after each session, to correct the table.
  - The approver is never the model that wrote the artifact, and says whether the whole plan is mechanical: only then Code uses the cheap row; otherwise it uses the medium one. Review stays in the strong row and, when the CLI allows choosing the model of a subagent, delegates corrections to the medium row unless they need redesign. The last attempt of any step uses the top row. Do not use Claude models through Antigravity; they drain a small separate quota.
  - API key variables are removed from agent processes; project credentials go only to the application.
- **Model table** (decided by the user on 2026-12-12; $ per million tokens, input/output):

  | Level | Use for | Codex | Claude Code | Antigravity |
  |---|---|---|---|---|
  | Top | approve in one call; last attempt | GPT-6.3 Astra ($8/$40) | Opus 5.5 ($4/$20) | Gemini 4 Carbon ($4/$20) |
  | Strong | Feature, Spec, and Plan; Review with corrections | GPT-6.2 Sol ($2/$10) | Sonnet 5.5 ($2/$10) | Gemini 4 Neon ($3/$15) |
  | Medium | Code; corrections inside Review | GPT-6.1 Terra ($1/$5) | Sonnet 5.5, low effort | Gemini 4 Hydrogen ($1.50/$7.50) |
  | Cheap | Code when the whole plan is mechanical | GPT-6 Luna ($0.10/$0.50) | Haiku 5.5 ($0.10/$0.50) | Hydrogen, low effort |

- **Definition of Done:** acceptance met, tests passing, and delivery at the level chosen for the project: `local` or `pr`. With `pr`, one pull request for the whole run, never one per feature: the user has no time to review and merge twenty.
- **Open:** None.

### 011-lighter-skill-text · `delivered`

- **Need:** Every session reads the skill again before working. `code.md` and `workflow.md` alone are about 34 KB, so each stage costs time and tokens before it starts, in manual use as well as in `autopilot`.
- **Intended outcome:** The skill lives up to the Lite in its name: each command loads only the text it needs, and every stage starts faster and spends fewer tokens, with the same behavior.
- **Decisions:** it is a separate piece of work, done with care, before the link shortener run (decided by the user on 2026-12-12). Start with `code.md` and `workflow.md`. Analyze what can be cut, without a size target; set one only if published studies show that it works. Cut repetition, rare cases, and text that does not change what the agent does. Approvals, stage gates, and protection of user work and credentials stay.
- **Proof that no needed rule was lost** (decided by the user on 2026-12-12): a model that did not make the cuts reviews the new text against the old one, rule by rule, and corrects what was lost by mistake.
- **CLIs:** Claude Code and Antigravity only. Codex is out of this run by the user's decision on 2026-12-12: it had no quota to pass the probes in the new container.
- **Open:** None.

### 010-production-delivery · `delivered`

- **Need:** Done means something different in each project, often in production. Today the autopilot always stops at one pull request per run or at local branches.
- **Intended outcome:** In each project, `refine` helps the user work out and record its Definition of Done, and the autopilot takes the work that far without interaction.
- **Decisions** (by the user on 2026-12-12):
  - The Definition of Done is understood with the user in each project, never picked from a fixed list. The skill assumes no hosting, CI/CD tool, deployment method, or way to validate. GitHub Actions, Vercel, and the like may appear only as examples.
  - `refine` first studies how the project is delivered today, then settles with the user: what done means, the steps that get there, how to prove it, what to do on failure, what access it needs, and what the autopilot may do alone, such as merging. It saves the answers in the project context, and the autopilot follows them.
  - The Definition of Done also sets the pace. If it is an open pull request, the whole loop runs and one pull request is opened at the end. If it is production, each feature is merged, delivered, and validated there before the next one starts.
  - The means of delivery must exist and work before the run. If something is missing, `refine` judges its complexity with the user and, when needed, suggests it as the first backlog item.
- **Limits:** agents never see production credentials. The autopilot does only what the user authorized in that project's Definition of Done. If a feature cannot be proved done, the next one does not start on top of it.
- **Acceptance:** this repository has no production, so delivery is simulated with at least two projects that deliver in different ways, one of them without GitHub Actions or a hosting platform. The same skill text must serve both. The first real use is the link shortener.
- **Review:** it also audits commits `1976b9b` and `a92aa1d`, merged with PR #12 without a Review. They wrote the `Autopilot delivery` text that this item extends; the user chose to keep that text and review it.
- **Open:** None.

### 021-unify-feature-and-spec · `delivered`

- **Need:** Maintaining separate `feature` and `spec` commands, stages, and documents adds an extra step and bureaucracy to every change, working against SDD Lite's goal of staying lightweight, efficient, and effective. The default `.specs/` root folder and `.specs/features/` subfolder also reflect the old split rather than the tool name and unified spec stage.
- **Intended outcome:** `feature` and `spec` are unified into a single document, stage, and command (`spec`) whose artifact captures both business intent and technical specification. The default root artifact directory is `.sdd-lite/` and the internal spec folder is `.sdd-lite/specs/`, removing `feature` completely from the workflow.
- **Decisions:**
  - Unify `feature` and `spec` into a single `spec` command, stage, and document (`.sdd-lite/specs/NNN-name/spec.md`), combining business intent on top (Objective, Users/context, Scope in/out, Acceptance criteria, Constraints) and technical contract below (Architecture/approach, Contracts/interfaces, Data/state, Credentials/permissions/access, Open product questions, Risks, POCs) under a single `Status: proposed → approved`. Main flow becomes `spec → plan → code → review`; `feature` is retired completely. Bugs remain in `.sdd-lite/bugs/NNN-name/bug.md` with branch `fix/NNN-name`.
  - Branch prefix for specs becomes `spec/NNN-name` and backlog status wording becomes `spec created`.
  - Rename the default root folder from `.specs/` to `.sdd-lite/` and `.specs/features/` to `.sdd-lite/specs/`.
  - **Migration rule:** `init` detects legacy `.specs/` and migrates it to `.sdd-lite/` (moving `.specs/features/` → `.sdd-lite/specs/` without altering the content of already-completed artifacts). Any other command (`spec`, `plan`, `code`, `review`, `backlog`, `bug`, `refine`, `autopilot`) stops immediately if it finds legacy `.specs/` without `.sdd-lite/` and instructs the user to run `init` (no silent fallback).
  - **PR draft rule:** In manual mode, `pr.md` stays optional during `review` of a spec. In `autopilot`, `pr.md` is **not** generated per spec; instead, a single consolidated release PR draft is generated at `.sdd-lite/specs/release-<name>/pr.md`.
  - **Bootstrap rule for this repo:** Because `021` itself runs under the current v1 runner (which expects `.specs/features/021-*`), `021` updates the skill, runner, templates, docs, and migration logic without moving this repository's `.specs/` inside the `021` branch. Immediately after `021` is merged into `release/v2.0`, we reinstall/point `/skill` to the new v2 version and run `/sdd-lite init` on `release/v2.0` (exercising the real migration on this repo) before starting `022`.
  - Update all commands, guidelines, templates, `SKILL.md`, agent adapters, `README.md`, `docs/index.html`, and Autopilot runner/tests accordingly. Keep `020-short-feature-path` deprioritized at the end of the backlog.
- **Depends on:** None.
- **Open:** None.

### 022-generic-cli-and-routing-graph · `delivered`

- **Need:** `deliver.py` hardcodes three specific CLIs (`codex`, `claude`, `agy`) and routes work through a rigid 4-row model table (`top`/`strong`/`medium`/`cheap`). Projects that use other CLIs (such as `opencode` with an offline model) or want dynamic cost/quota/capability routing cannot use Autopilot without writing a custom runner.
- **Intended outcome:** Autopilot has zero hardcoded agent CLIs and adapts declaratively to whatever CLIs each project configures during `refine`, choosing the right agent/model per task via a routing graph that balances remaining quota percentage, financial cost, and agent capability against what the task requires.
- **Decisions:**
  - **Generic CLI contract (zero hardcode):** Declare every CLI in `.autopilot/autopilot.json` with `command` (invocation template), optional `resume_command`, `skill_prefix`, `output_parser` (`json_path` or `raw_text` for reply + session ID), `quota` (`"unlimited"` for offline/local or `{command, regex}` + `reserve` %), `env` (optional provider/runtime env vars such as `OPENCODE_CONFIG_CONTENT`), and `strip_env` (API keys to remove). No provider-specific `if cli == ...` branches in the runner.
  - **Routing graph (replaces fixed table):** Model each `(cli, model)` node with `capability` (e.g., `1` = mechanical/repetitive/offline, `2` = standard text/scripts/code, `3` = complex review/unblocking, `4` = heavy architecture), `cost` (`0` = offline local, `1` = cheap, `2` = medium, `3` = strong), live `quota` %, and `reserve` %. Filter eligible nodes (`capability >= task_complexity` and `quota > reserve`) and select via a configurable weighted continuous score balancing low cost, free quota % above reserve, and penalty for over-provisioning capability (so `cost=0` offline wins for compatible tasks). On failure/stall, traverse escalation edges to a higher-capability node or fresh session.
  - **Task complexity & layered wave execution:** Configure default complexity per stage in `.autopilot/autopilot.json` (`spec/plan/review` at `sonnet`-fast equivalent, `approver` at `sonnet`-medium equivalent, and `code` workers prioritizing `cost=0` offline `opencode` / `cheap` models). Dispatch Code **wave by wave** from `plan.md` (`## Execution waves`): the runner dispatches each task in the wave to cheap/offline workers at $0 orchestration cost and escalates to a wave orchestrator/retry node (`sonnet`-fast equivalent) only when cheap workers fail or coordination is needed. Allow individual tasks in `plan.md` to declare complexity level explicitly.
  - **5-hour window quota pacing & zero arbitrary cutoffs:** Manage cloud CLIs across the full 5-hour window so up to 100% of usable quota (`100% - reserve`) can be spent evenly without draining a CLI in 1 hour: when a CLI exposes `resets_at`, compute dynamic hourly allowance `(remaining - reserve) / max(1, hours_until_reset)`; otherwise use `(100 - reserve) / window_hours` rolling hourly allowance. Rotate cloud calls toward the largest free margin above reserve and monitor reserve/pacing during cloud sessions; never add hidden `SESSION_QUOTA` penalties on top of `reserve`. Remove hardcoded fatal time cutoffs (`item_minutes` / `call_minutes` disabled by default unless explicitly set > 0) and make retry/cooldown limits declarative.
  - **Anti-bloat planning & real-time logging:** Update `commands/plan.md` and the approver prompt so plans stay proportional to scope, group independent tasks (disjoint `Write paths`) into real multi-task waves instead of artificial 1-task waves, and reject over-engineered task explosions during approval. Stream live progress (wave/task start, CLI/model, tool/command events, git commits as they happen, pacing status, and heartbeat) into `logbook.md`.
  - **POC:** Validated in [POC-01-opencode-ollama.md](pocs/POC-01-opencode-ollama.md) (**GO**, 21.3s, file created and committed cleanly with `limit.context: 65536` and `compaction.auto: false`).
  - Update `plan`, `code`, `refine`, and `autopilot` instructions, templates, and deterministic tests accordingly.
- **Depends on:** `021-unify-feature-and-spec`.
- **Open:** None.

### 024-telegram-host-control-daemon · `ready`

- **Need:** During unattended Autopilot runs (including overnight runs), the owner has no remote way to monitor live progress, receive pause or block alerts on their phone, decide how to proceed when an item stops, capture new ideas into the backlog, or invoke SDD Lite commands without returning to the workstation.
- **Intended outcome:** A dedicated, standalone SDD Lite command (`telegram-bot`) manages a lightweight host-only Python daemon in the background (zero credentials inside the repository or Docker container, fully decoupled from `refine`). It authenticates the owner via a one-time 6-digit terminal-only code on activation, notifies the owner on deliveries, pauses, and blocks, resolves stops remotely via interactive buttons, and serves live `/status`, `/backlog`, and safe `/sdd` commands from mobile without interfering with active Autopilot runs.
- **Decisions** (decided with the owner on 2026-12-19):
  - **Standalone command (decoupled from `refine`):** Add `telegram-bot` (`/sdd-lite telegram-bot status=on|off|status` or `$sdd-lite telegram-bot ...`) in `skills/sdd-lite/commands/telegram-bot.md` and document it in `SKILL.md`, `README.md`, and `docs/index.html`. Projects that do not enable it run completely unchanged with zero extra setup in `refine`.
  - **Host-only background lifecycle:** `status=on` starts a detached lightweight Python daemon on the host (PID file + lock, compatible with Linux/macOS without requiring `systemd`), monitoring the active project workspace (running `status=on` from another project updates the active workspace cleanly). `status=off` stops the daemon cleanly; `status` reports running state, PID, monitored project, and recent log lines. The daemon is the sole owner of Telegram long-polling (`getUpdates`, no inbound ports) to eliminate `409 Conflict` errors; `host-deliver.sh` communicates with it via host-side event/decision files under `/tmp/sdd-lite-host-<hash>/` and proceeds cleanly without Telegram when the daemon is off.
  - **Guided first-run onboarding:** When `~/.config/sdd-lite/telegram.env` is missing or has no `TELEGRAM_BOT_TOKEN`, `telegram-bot status=on` walks the user step by step: (1) how to create the bot in `@BotFather` (`/newbot` and recommended `/setjoingroups` → `Disable`), (2) collecting the token, validating it via `getMe`, and saving it outside the repo/container in `~/.config/sdd-lite/telegram.env` (`chmod 600`) without ever logging the secret, (3) displaying the 6-digit terminal OTP and instructing the user to send `/start` plus the code in Telegram so `TELEGRAM_CHAT_ID` is discovered and saved automatically upon verification, and (4) confirming activation in both terminal and Telegram with a short summary of available commands.
  - **Credentials, strict `chat_id` filter, and 6-digit terminal OTP handshake:** Store `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` strictly outside the repository and container (`~/.config/sdd-lite/telegram.env`, `chmod 600`). Every activation (`status=on`) generates a cryptographically random 6-digit one-time code (`secrets`, 5-minute TTL, max 3 attempts), prints it **only in the local host terminal** (never persisted to the repo or logs), and sends a Telegram prompt asking for the code while keeping the daemon locked (`locked`). Only after the owner replies with the exact 6-digit code in Telegram (verifying identity and validating/pairing `chat_id`) does the daemon unlock (`verified`) and invalidate the code; messages or callbacks from any other `chat_id` are always silently ignored.
  - **Notifications and stop-decision buttons:** Push notifications on `DELIVERED_AND_VERIFIED`, `BOOTSTRAP_PAUSE`, `BLOCKED`, `DELIVERY_FAILED`, and `HOST_FINISHED`. On `BLOCKED`, present interactive inline buttons (`Retomar`, `Pular item`, `Parar execução`) integrated with `host-deliver.sh`; `Retomar` only unblocks `host-deliver.sh` to continue the project's already-authorized `Definition of Done`.
  - **Live `/status` (zero AI tokens):** Reads host/container `logbook.md`, the structured status/quota state introduced by `022`, and `git log` directly in Python to reply immediately with current wave/task, recent commits, active CLI, and 5-hour quota summary.
  - **Safe `/backlog <idea>` queue-and-flush:** While Autopilot holds its active lock, append incoming ideas to a host-side queue outside the repository (`~/.config/sdd-lite/queues/<repo-hash>.json`) and confirm queueing in Telegram; automatically flush queued ideas as `pending` entries into `.sdd-lite/backlog.md` between items or at run end when the worktree is clean (never auto-committing or pushing without confirmation). When Autopilot is stopped and the worktree is clean, append directly as `pending` without auto-commit or push.
  - **Safe `/sdd <command>` allowlist and hard `origin` prohibition:** Allow safe planning/query commands (`backlog`, `status`, `spec`, `plan`, `bug`, `review`, `init`, `refine`, plus Autopilot pause/status/stop controls) via the configured host CLI. Block direct `code` execution from Telegram, pause write commands whenever Autopilot holds the workspace lock, require an inline confirmation button before any local commit, and **strictly prohibit `git push`, `git remote`, or any modification of `origin` from commands originating in Telegram** (not even via confirmation button).
- **Depends on:** `021-unify-feature-and-spec`, `022-generic-cli-and-routing-graph`.
- **Open:** None.

### 023-thorough-refine · `ready`

- **Need:** The current `refine` command is overly compressed and pushes agents to rush through many backlog items in a single summary pass, leaving technical gaps, unverified assumptions, and broken delivery contracts that cause Autopilot to stall mid-run.
- **Intended outcome:** `refine` guarantees that every item marked `ready` and the isolated environment are genuinely ready to run unattended without stalling, through structured one-item-at-a-time refinement.
- **Decisions:**
  - Refine one item at a time in depth rather than batching many unresolved items into a superficial approval list.
  - Always present a concrete recommendation with clear selectable alternatives (using interactive choice prompts when the host agent supports them) instead of listing raw problems without a proposal.
  - Audit the actual runner, delivery script, and environment contracts in code before generating or validating `.autopilot/` files—never guess contracts or mark items `ready` with unresolved risks.
  - Research, analyze, and propose bounded POCs whenever technical uncertainty remains; keep items `pending` until every gap is closed and the environment is verified end to end.
  - Never hand manual Git setup commands or manual transition/bootstrap reminders back to the owner: when branch creation, commits, or pushes require owner authorization, ask explicitly for permission to run them directly; automate or codify any required mid-run pause/bootstrap checkpoint inside `.autopilot/delivery.sh` so nothing depends on human memory.
- **Depends on:** `021-unify-feature-and-spec`, `022-generic-cli-and-routing-graph`.
- **Open:** None.

### 001-continuous-integration · `ready`

- **Need:** Repository checks and delivery tests depend on manual execution. Changes to the skill can break its instructions or runner without being detected before merge.
- **Intended outcome:** Every pull request runs the existing deterministic checks and delivery tests, with no agent calls or subscription consumption.
- **Decisions:** Run `.autopilot/check.py` and `.autopilot/test_delivery.py` in a single small GitHub Actions workflow with no new test framework, verified from a clean checkout. Keep it as an informational PR check (branch protection remains the owner's manual GitHub setting, outside Autopilot).
- **Depends on:** `021-unify-feature-and-spec`.
- **Open:** None.

### 019-archive-prototype · `ready`

- **Need:** The experimental `.autopilot/prototype/` files are useful research history but are not shipped product code and can be mistaken for supported implementations.
- **Intended outcome:** Product code, active tests, and historical experiments are clearly separated; useful experimental evidence remains accessible.
- **Decisions:** Check for references first, preserve useful fixtures in the active test suite where needed, keep the experiment findings in the backlog, and remove `.autopilot/prototype/` from the active tree (relying on Git history, no extra historical tag needed). Update documentation and run the repository gate after cleanup.
- **Depends on:** `001-continuous-integration`.
- **Open:** None.

### 005-artifact-validator · `ready`

- **Need:** The runner already checks some statuses, task commits, approval snapshots, and Review evidence, but parses them in several places. Malformed Markdown, duplicate or mismatched IDs, missing template sections, and invalid dependencies may still reach expensive agent calls.
- **Intended outcome:** Structural errors are caught cheaply before AI is called, with actionable diagnostics and no duplicated semantic judgment.
- **Decisions:** Consolidate existing parsing into a small dependency-free Python validator reused by `deliver.py` and CI. Validate the unified `.sdd-lite/` artifacts (`spec.md`, `plan.md`, `bug.md`, `execution.md`, `review.md`, `backlog.md`) and accept already-completed migrated artifacts without requiring rewrites. Keep the manual skill usable with Markdown alone and no required runtime. Do not couple this item to external delivery concerns or add a homegrown secret scanner.
- **Depends on:** `021-unify-feature-and-spec`, `001-continuous-integration`.
- **Open:** None.

### 003-host-trust-boundary · `ready`

- **Need:** Agents can modify the mounted workspace and read their own logins. In `host-deliver.sh`, the delivery script is hashed at startup and sourced on the host, including during `--check`. Syntax checking and a read-only container mount do not establish that the script is the exact one the owner authorized, and host-side delivery inputs may change during execution.
- **Intended outcome:** Only explicitly authorized host operations execute with host privileges; unexpected changes to trusted inputs block delivery before execution, and documented isolation limits are accurate.
- **Decisions:** Store an owner-approved manifest (SHA-256 hashes of `delivery.sh`, `compose.yml`, `Dockerfile`, `autopilot.json`, and security-relevant config) outside the agent-writable workspace at `${XDG_STATE_HOME:-$HOME/.local/state}/sdd-lite/<repo-hash>/approval.json`, written during `refine` and verified by `host-deliver.sh` before starting the container and before privileged delivery. Validate trusted files at run start against the frozen approved snapshot; if a spec legitimately edits `.autopilot/` inside its own spec branch, the active run continues using the frozen approved snapshot and the new configuration takes effect only after re-approval in `refine`. Keep production/host credentials strictly on the host (never in the agent container); use a separate Compose service with `.env.local` only for local test needs. Add deterministic tampering tests and document real isolation limits accurately in `README.md`.
- **Depends on:** `021-unify-feature-and-spec`, `001-continuous-integration`.
- **Open:** None.

### 004-delivery-recovery · `ready`

- **Need:** Host delivery ignores `on_failure` errors (`|| true`), lacks atomic state transitions between merge/push/marking, and conflates private integration with external delivery.
- **Intended outcome:** Autopilot defaults cleanly to delivering each reviewed spec into a demand-named `release/<name>` branch pushed to `origin` (without opening a PR or merging to `main`), with atomic markers and safe recovery after interruption or failure.
- **Decisions:** Eliminate external Definition of Done / production deployment machinery for now; adopt `release/<name>` (named after the demand/release, merging each completed spec into `release/<name>` and pushing `release/<name>` to `origin`, with no PR or merge into `main`) as the default Autopilot delivery target. If `release/<name>` does not yet exist on `origin` during preflight, `host-deliver.sh` creates it automatically from `origin/<integration_branch>` and pushes it before starting the run. Persist atomic per-item delivery states (`reviewed`, `delivery_attempted`, `delivery_verified`, `recovery_failed` with commit SHA, target branch ref, and approved config digest) in `/workspace/run/`. Verify the pushed ref on `origin` after delivery; on failure or ambiguous state, execute `on_failure` without swallowing its error, leave `release/<name>` at the last verified commit (never force-push or touch `main`), and stop for the owner. Cover interruption, partial failure, unrelated remote advances, and duplicate invocation with local simulated tests.
- **Depends on:** `003-host-trust-boundary`.
- **Open:** None.

### 012-gate-and-approval-integrity · `ready`

- **Need:** `deliver.py` protects approved Spec/Plan snapshots and checks task commit ancestry, but does not verify the approver's full workspace delta or protect against weakened tests/gates during implementation.
- **Intended outcome:** The runner rejects unexpected approver writes, weakened acceptance checks, and unapproved scope changes instead of trusting agent claims.
- **Decisions:** Independence between drafting/Code and Approval/Review is satisfied by a **fresh session with zero prior context** (the same model may be used across separate sessions). Verify the approver's full working-tree delta and reject unauthorized writes without deleting user work. Bind Review evidence to the exact audited commit and check that final changes match approved `write paths`; modifications to existing tests, gate scripts, configuration, or shared rules are permitted only when explicitly in the approved Plan scope and audited in Review. Add fixtures for forged evidence, changed gate, and unexpected writes.
- **Depends on:** `005-artifact-validator`.
- **Open:** None.

### 013-autopilot-resume-and-workspace · `ready`

- **Need:** `deliver.py` checkpointing, locking, quota waiting, and workspace handling need failure-mode coverage and clean isolation between the host checkout and agent work.
- **Intended outcome:** Every run can be stopped, diagnosed, and resumed safely; quota waits are distinguished from hangs; and the Docker agent works in a separated workspace synchronized per completed task/spec without interfering with the host checkout.
- **Decisions:**
  - Separate the Docker agent workspace from the host checkout: the host stays untouched on `release/<name>`, while the agent operates in an isolated clone inside a Docker volume (`/workspace/work`) on `spec/<NNN-name>` and pushes each completed spec branch back to the host repo for merge into `release/<name>`.
  - Separate active execution time from quota-wait time (no arbitrary fatal quota-wait or item-time cutoff by default — wait for quota reset/pacing indefinitely unless the owner explicitly configures a cap; record waits as `waiting_quota` in the logbook).
  - Validate lock files with PID/liveness (safe stale-lock recovery), verify branch/HEAD and input hashes on resume, and invalidate stale approvals when assumptions change.
  - Test kill/restart per stage, stale locks, changed inputs, conflicts, stale quota data, unavailable CLI, invalid responses, and silent reasoning with sanitized fixtures.
- **Depends on:** `004-delivery-recovery`, `012-gate-and-approval-integrity`.
- **Open:** None.

### 014-living-system-spec · `ready`

- **Need:** Spec artifacts describe historical changes, not current system behavior. As a project grows, finding current rules requires reading old specs or reverse-engineering code.
- **Intended outcome:** An agent can find current business rules, behavior, and contracts without reading full spec history; approved changes update that knowledge as part of the same delivery.
- **Decisions:** Store short, capability-oriented current specs under `.sdd-lite/system/` (incremental growth; missing files do not imply missing behavior). `spec` reads only affected capabilities and describes the change; `code` updates `.sdd-lite/system/` on the spec branch as part of the approved Plan; `review` verifies the delta against delivered behavior. `bug` updates `.sdd-lite/system/` only when correcting documented behavior (not for contract changes). Refactors with unchanged behavior require no update. Existing spec immutability rules remain intact.
- **Depends on:** `021-unify-feature-and-spec`, `005-artifact-validator`.
- **Open:** None.

### 015-autopilot-efficiency-evidence · `ready`

- **Need:** The logbook records session duration and quota before/after, but these are not consolidated per delivered spec, and subscription quota is not equivalent to API dollar cost.
- **Intended outcome:** The owner can judge time, consumption, and rework per successful delivery directly from existing runs without extra model calls or synthetic tournaments.
- **Decisions:** Keep live real-time progress streaming in the logbook (wave/task start, active CLI/model, tool/command actions, commits as they happen, pacing pauses, and periodic heartbeat) and extend it with a compact per-spec and per-run summary (active time, quota-wait time, CLI/model/role, attempts, first-pass approval, blocked reason, quota before/after when available, and CLI-reported tokens or `unknown` when unavailable), with no separate structured export file for now. Do not infer subscription charges from API prices.
- **Depends on:** `013-autopilot-resume-and-workspace`.
- **Open:** None.

### 016-skill-behavior-evals · `ready`

- **Need:** Script tests can pass while agents misinterpret instructions. Shortening instructions or changing distribution can lose behavioral rules even when Markdown remains valid.
- **Intended outcome:** A compact on-demand regression suite detects meaningful workflow violations before releases without running in CI or becoming an always-on benchmark.
- **Decisions:** Keep this suite **out of CI for this release** (manual, on-demand execution before releases, 1 run per release using the configured `strong` model). Cover 5 critical scenarios (unresolved decision, unapproved Plan, contract-changing Bug, discarding a failing test, independent fresh-session approval) with tiny implementation-independent fixtures, recording expected vs. actual behavior and observed failures.
- **Depends on:** `005-artifact-validator`, `012-gate-and-approval-integrity`.
- **Open:** None.

### 017-split-core-and-autopilot · `ready`

- **Need:** The manual workflow is pure Markdown, yet installation currently bundles optional Docker/runner scripts and triggers their security warnings, raising friction for manual adoption.
- **Intended outcome:** Core SDD Lite installs cleanly without unattended runtime scripts; Autopilot is an explicit opt-in sharing the same workflow definitions without duplicated rules.
- **Decisions:** Keep one repository with two separately installable skills versioned together: `skills/sdd-lite` core (`init`, `backlog`, `spec`, `plan`, `bug`, `code`, `review` — pure Markdown with zero runtime/Docker scripts so installation passes cleanly without security warnings) and optional `skills/sdd-autopilot` (`refine`, `autopilot`, and runner scripts — installed only by users who want unattended execution), both operating on `.sdd-lite/`. `sdd-autopilot` resolves the installed core path per supported CLI and fails with actionable instructions if missing or incompatible. Document migration from `/sdd-lite refine|autopilot` to `/sdd-autopilot ...` and verify core-only, combined, and upgrade installations.
- **Depends on:** `021-unify-feature-and-spec`, `003-host-trust-boundary`, `016-skill-behavior-evals`.
- **Open:** None.

### 002-end-to-end-validation · `ready`

- **Need:** Delivered changes have not been demonstrated end to end inside the repository in a way that any GitHub visitor can inspect and reproduce to verify that Autopilot works.
- **Intended outcome:** A well-documented, English-language end-to-end test/showcase inside this repository proves that `backlog → refine → autopilot` works from start to finish on a real example (e.g., a small link shortener), with reproducible steps, generated artifacts, and recorded evidence visible on GitHub.
- **Decisions:** Build a self-contained showcase under `examples/link-shortener-autopilot/` (linked from the root `README.md`) written in English so anyone visiting GitHub can inspect how Autopilot runs and verify the results. Include a small real link-shortener project, complete `.sdd-lite/` artifacts (`backlog.md`, `spec.md`, `plan.md`, `execution.md`, `review.md`), a simple spec plus a dependent spec exercising a real business rule, a deterministic reproducible verification test, delivery to a `release/<name>` branch (no merge to `main`), and a clear English `README.md` with recorded execution evidence (time, retries, gate output, commits).
- **Depends on:** `017-split-core-and-autopilot`.
- **Open:** None.

### 018-release-metadata · `ready`

- **Need:** `SKILL.md` still identifies version 1.0, `agents/openai.yaml` has stale command metadata, and release tags/changelog are absent.
- **Intended outcome:** Users can install, identify, upgrade, and pin a compatible release; documentation, descriptors, and shipped command surface agree.
- **Decisions:** Adopt SemVer `2.0.0` for this unified/split release with a `CHANGELOG.md`, synchronized versions across `SKILL.md`, `agents/openai.yaml`, and `README.md` (enforced by `.autopilot/check.py`), installed skill/runner/CLI versions recorded in the logbook, and Git tags for pinning. Release `sdd-lite` and `sdd-autopilot` with shared version `2.0.0`.
- **Depends on:** `017-split-core-and-autopilot`, `002-end-to-end-validation`, `001-continuous-integration`.
- **Open:** None.

### 020-short-feature-path · `ready`

- **Need:** Very small spec changes may still spend disproportionate effort on repeated prose or approval interactions; actual overhead in the manual path is not yet measured after unifying `feature` and `spec` in `021`.
- **Intended outcome:** Simple specs use minimal prose, context, and user interactions without a second flow, size classes, fewer required gates, or misuse of Bug.
- **Decisions:** Deprioritized to the end of the backlog until `021`, `014`, and `016` provide evidence. Keep the single unified `spec → plan → code → review` flow, pinpoint `bug` flow, and all approval gates; tighten templates/instructions only if measurements show overhead beyond `021` and `011`, or close without changes if overhead is already acceptable.
- **Depends on:** `021-unify-feature-and-spec`, `014-living-system-spec`, `016-skill-behavior-evals`.
- **Open:** None.

## What was already tried (2026-12-12)

The working files are in `.autopilot/`: the container (`Dockerfile`, `compose.yml`) and this repository's quality gate (`check.py`). The scripts of the experiments (`prototype/`) were written for a disposable sample project and have been removed from the working tree; they remain available in Git history at commit `9b1ca618f2773d9f1a90eaeec4d28239125de23d` (`git ls-tree 9b1ca618f2773d9f1a90eaeec4d28239125de23d .autopilot/prototype/`). `prototype/deliver.py` is the loop that delivered items 008 and 009 of this repository, with the model table and the choice by remaining quota (`git show 9b1ca618f2773d9f1a90eaeec4d28239125de23d:.autopilot/prototype/deliver.py`). They are references for 008 and 009, not product code.

- Claude Code, Codex, and Antigravity run in the container with subscription logins that survive recreation.
- Three small features in sequence went from need to Review without interaction, two of them depending on the previous one, and passed acceptance tests the agents never saw. Each took 3 to 10 minutes.
- The approver accepted a correct artifact and rejected five with a planted defect, with Sonnet and with Luna.
- Claude Code delegated code to Antigravity and verified the result.

Facts to keep in mind:

- Codex: `codex login --device-auth` must first be enabled in the ChatGPT security settings. Its own sandbox does not work inside the container, so disable it there. Its quota is in the `rate_limits` of the latest session file.
- Antigravity: without a login, `agy -p` waited until the time limit. An action it cannot get permission for is skipped and the run still exits with success. `agy usage` shows the quota.
- Claude Code: `claude -p "/usage"` shows the quota without using tokens. `ANTHROPIC_API_KEY` overrides the subscription. The `--bare` mode does not use the subscription and is announced as the future default of `-p`, so the image pins the CLI versions.
- Telling every stage never to approve its own work kept Review open forever; that instruction belongs only to Feature, Spec, and Plan.
- The prototype container cloned the repository, so it saw only committed work; the current one mounts the project folder.

Lessons from delivering 009, the first complex item:

- Its whole Spec became one task. Code by the medium model took 15 minutes and was rejected. A detailed Spec is right; the Plan must split it into small tasks with everything decided, and the approver must check that. One session wrote Feature, Spec, and Plan; whether that hurt the Plan is not proven, so watch it in the link shortener run.
- Antigravity can stay silent for more than 30 seconds while the model thinks. A limit measured on Codex stopped it three times.
- A Review that started with 17% of the quota ran out in the middle. Another CLI continues from the files, but loses the context.
- A test with a fake CLI passed and the independent Review still found five groups of defects in the same script.
