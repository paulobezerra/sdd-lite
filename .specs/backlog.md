# BACKLOG — SDD Lite

**Updated:** 2026-12-12 · **Artifact language:** English

Start a feature with `$sdd-lite feature <ID>` (or `/sdd-lite feature <ID>`). Items are in delivery order; each may rely on the ones before it. Backlog status does not grant approval.

**Item statuses:** `pending` → `ready` (refined, nothing left to ask) → `feature created` → `delivered` (pull request merged into `main`).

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

## What was already tried (2026-12-12)

The working files are in `.autopilot/`: the container (`Dockerfile`, `compose.yml`), this repository's quality gate (`check.py`), and the scripts of the experiments (`prototype/`), written for a disposable sample project. `prototype/deliver.py` is the loop that delivered items 008 and 009 of this repository, with the model table and the choice by remaining quota. They are references for 008 and 009, not product code.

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
