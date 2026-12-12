# BACKLOG — SDD Lite

**Updated:** 2026-12-12 · **Artifact language:** English

Start a feature with `$sdd-lite feature <ID>` (or `/sdd-lite feature <ID>`). Items are in delivery order; each may rely on the ones before it. Backlog status does not grant approval.

**Item statuses:** `pending` → `ready` (refined, nothing left to ask) → `feature created` → `delivered` (pull request merged into `main`).

## Goal

Deliver a refined backlog without supervision, with three new commands: `backlog`, `refine`, and `autopilot`. The existing commands, stages, artifacts, and gates stay as they are. A simple feature must use few tokens and take less than 30 minutes. Manual use keeps working without Docker.

SDD Lite stays lite: no parallel flow, size classes, time targets for tests, or other new bureaucracy.

**Final validation:** after 006 to 009, run the three commands from start to finish on a small new project, a link shortener chosen by the user.

## Items

### 006-no-leftover-tests · `ready`

- **Need:** TDD leaves behind tests that only helped to implement. They detect no regression and make the quality gate slow, around 15 minutes in some projects.
- **Intended outcome:** When a task ends, only tests that protect a business rule or detect a regression remain.
- **Decisions:** TDD stays; tests that only helped to implement are deleted before the task is complete. A test stays if it breaks when behavior changes, not when code is refactored. Only passing tests created in the same feature may be deleted, so deletion never hides a failure; what was deleted is recorded in `execution.md`. Review reports leftover tests. Prefer unit tests for business rules and keep end-to-end tests for the main paths: in a measured real project, 749 unit tests took 15 seconds, so they were not the slow part.
- **Open:** None.

### 007-backlog-command · `ready`

- **Need:** Turning a business intention into a usable list of features is manual work.
- **Intended outcome:** `backlog` takes a prompt, a `.md` file, or only an intention, and refines it into a list of features in the project's `backlog.md`, preserving what is already there.
- **Decisions:** it covers the product need; technical decisions belong to `refine`. Items are ordered by delivery and carry need, outcome, decisions, and open points, as in this file. What the user decided is kept apart from what the agent proposes. Running the command enables the project backlog if the preference is unresolved.
- **Open:** None.

### 008-refine-command · `ready`

- **Need:** Any decision, credential, or tool missing from the backlog stops unattended work. Such a stop is a failure of `refine`.
- **Intended outcome:** `refine` settles every technical decision with the user and leaves a working isolated environment, so an item marked ready needs no further interaction.
- **Decisions about items:**
  - General decisions go to the existing Init artifacts; decisions of one item stay in the item.
  - Credentials, destructive actions, external costs, and contradictions are settled here. An item that depends on, or promises, something not delivered yet is not ready.
  - A doubt that analysis cannot settle gets its POC here, authorized and decided by the user, recorded next to the backlog and started from the integration branch. Spec keeps its POC for manual use. Most items need none.
  - `.env.local` exists, is ignored by Git, and has what the work needs; only variable names are ever shown.
- **Decisions about the environment:**
  - Isolation is the requirement and Docker is the default way to get it. Check Docker first; without it, explain and leave items `pending`.
  - `refine` creates the environment with the project's own runtime and tools, then runs the project's quality gate inside it. A project without a useful gate gets one before any item is ready.
  - Every configured agent CLI is proved by use, in this order: runs, reaches its service, is logged in, answers, edits and commits alone, still works after the container is recreated. Do all logins before recreating the container, because recreation closes them.
  - Logins use the user's subscription, not an API key, and live in a volume that holds the agent's whole home directory. They never enter Git or the image.
- **Definition of Ready:** no open question; environment and quality gate running; CLIs proved.
- **Open:** None.

### 009-autopilot-command · `ready`

- **Need:** Each feature waits for the user to approve every stage and to start the next one.
- **Intended outcome:** `autopilot` goes through the ready items inside the isolated environment. For each one, an orchestrator that lives only for that feature follows the main flow, approves each stage, decides silently, and records everything.
- **Decisions about the loop:**
  - A script shipped with the skill controls the loop; AI is called only to write or to judge. It runs detached inside the container with the container's Python, so the host needs only Docker and Git.
  - Each feature uses three agent sessions: Feature, Spec, and Plan together; Code; Review together with its corrections. Memory between sessions lives in the artifacts and the logbook. An independent approver, never the author, approves Feature, Spec, and Plan in one pass. Review sets its own Status.
  - The script trusts results, not claims or exit codes: it checks files, commits, and runs the quality gate itself. Every call has a time limit.
  - The container has its own private remote. Each delivered feature is merged there, and the next one starts from it. Nothing reaches the user's remote except the final push or pull request, made on the host.
  - A blocked item stops with its dependents; the others continue. The run can resume from the artifacts. Corrections are limited to two rounds.
  - The check before the run is cheap and uses no AI.
- **Decisions about agents:**
  - The agent and model of each role are configurable and may be an external CLI, for example Claude Code calling Antigravity for `code`.
  - Before each session, the script reads the remaining quota and picks the cheapest model that can do the work, to deliver the most within each quota window. Strong models write specs and decide; cheap ones do repetitive work; a model that fails twice gives way to a stronger one; an exhausted quota moves the work to an equivalent model. Change agents only between sessions.
  - Start from an editable table by role and correct it with the logbook. Measured on this repository: `gpt-6.2-sol` writes Feature, Spec, and Plan and does Review with its corrections; `gpt-6.3-astra` approves, in one short call; `gpt-6-luna` does Code from an approved plan and never writes or approves specs. The approver is never the model that wrote the artifact. Gemini, Sonnet, and Opus are reserves for when the Codex quota ends. Keep part of the quota for the user.
  - API key variables are removed from agent processes; project credentials go only to the application.
- **Definition of Done:** acceptance met, tests passing, and delivery at the level chosen for the project: `local` or `pr`.
- **Open:** None.

### 010-production-delivery · `pending`

- **Need:** For the user's projects, done means in production.
- **Intended outcome:** A project can choose production as its Definition of Done, and the autopilot takes each feature there.
- **Decisions:** devops and deployment agents may be part of the solution.
- **Open:** first hosting target; how to verify and roll back a deployment; whether CI/CD deploys without AI (proposed), so agents never hold production credentials. Nothing here has been tried yet.

## What was already tried (2026-12-12)

The working files are in `.autopilot/`: the container (`Dockerfile`, `compose.yml`), this repository's quality gate (`check.py`), and the scripts of the experiments (`prototype/`), written for a disposable sample project. They are references for 008 and 009, not product code.

- Claude Code, Codex, and Antigravity run in the container with subscription logins that survive recreation.
- Three small features in sequence went from need to Review without interaction, two of them depending on the previous one, and passed acceptance tests the agents never saw. Each took 3 to 10 minutes.
- The approver accepted a correct artifact and rejected five with a planted defect, with Sonnet and with Luna.
- Claude Code delegated code to Antigravity and verified the result.

Facts to keep in mind:

- Codex: `codex login --device-auth` must first be enabled in the ChatGPT security settings. Its own sandbox does not work inside the container, so disable it there. Its quota is in the `rate_limits` of the latest session file.
- Antigravity: without a login, `agy -p` waited until the time limit. An action it cannot get permission for is skipped and the run still exits with success. `agy usage` shows the quota.
- Claude Code: `claude -p "/usage"` shows the quota without using tokens. `ANTHROPIC_API_KEY` overrides the subscription. The `--bare` mode does not use the subscription and is announced as the future default of `-p`, so pin CLI versions in the image; the current Dockerfile does not yet.
- Telling every stage never to approve its own work kept Review open forever; that instruction belongs only to Feature, Spec, and Plan.
- The container clones the repository, so it sees only committed work.
