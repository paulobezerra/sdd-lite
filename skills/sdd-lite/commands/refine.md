# SDD Lite · Refine

Prepare backlog items with the owner for unattended delivery. Manual use of the other commands does not require Docker. Read `.specs/project-context.md`, `.specs/implementation.md`, and the shared workflow first.

## Select and settle

Accept `$sdd-lite refine [ID]` or `/sdd-lite refine [ID]`. Resolve the enabled backlog at its configured in-project path (default `.specs/backlog.md` if no path is recorded). Reject a missing, disabled, unreadable, outside-project or ambiguous backlog before writing. With an ID select an exact full ID or unique three-digit match; accept only `pending` or `ready`. With no ID select all entries in those states in delivery order. Report a missing, ambiguous or ineligible ID before writing. Preserve all unrelated entries, order and statuses.

Check the Docker daemon with `docker info` and Compose with `docker compose version` immediately after selection. If unavailable, explain and set selected items to `pending`; stop. For each selected item, analyze its need, proposals and open points against the project and other items. Resolve contradictions with the owner; confirm decisions, access, credentials, precise destructive actions, targets and cost limits. Save shared decisions and grants in the Init artifacts, item-specific ones in the item; close resolved open points. Never save secrets. If a doubt cannot be settled by analysis, obtain the owner's authorization for a bounded POC and its action, target and cost limit. Fetch the declared integration branch and create a local POC branch from its fresh remote tip. Record question, bounds, result and the owner's decision under `pocs/` next to the backlog; keep the item pending until decided. Do not push.

## Prepare isolation and the gate

Adapt this recipe to the project in `.autopilot/`. Build there with pinned CLIs and Antigravity installer outside the persisted home. Use a non-root user with the host UID, owning the home, dependency and run volume directories. Exclude the Docker socket. On the host save in an ignored `.autopilot/.env`, which Compose reads by itself: `HOST_UID` from `id -u`, `SDD_ORIGIN_URL` from `git config --get remote.origin.url` and `SDD_SKILL`, the absolute path of this installed skill.

```yaml
services:
  agent:
    build:
      context: .
      args:
        HOST_UID: "${HOST_UID:?set the host UID}"
    user: "${HOST_UID}"
    working_dir: /workspace/project
    init: true
    security_opt: ["no-new-privileges:true"]
    cap_drop: [ALL]
    environment:
      HOME: /home/agent
      GIT_CONFIG_COUNT: "4"
      GIT_CONFIG_KEY_0: user.name
      GIT_CONFIG_VALUE_0: SDD Lite
      GIT_CONFIG_KEY_1: user.email
      GIT_CONFIG_VALUE_1: sdd-lite@example.invalid
      GIT_CONFIG_KEY_2: branch.autoSetupMerge
      GIT_CONFIG_VALUE_2: "false"
      GIT_CONFIG_KEY_3: url./workspace/run/private.git.insteadOf
      GIT_CONFIG_VALUE_3: "${SDD_ORIGIN_URL:?set the project origin URL}"
    volumes:
      - ..:/workspace/project
      - /dev/null:/workspace/project/.env.local:ro
      - /dev/null:/workspace/project/.env.test.local:ro # example, only if it exists
      - ../.git/hooks:/workspace/project/.git/hooks:ro
      - ../.git/config:/workspace/project/.git/config:ro
      - dependencies:/workspace/project/node_modules
      - home:/home/agent
      - run:/workspace/run
      - ${SDD_SKILL:?set the installed sdd-lite folder}:/skill:ro
volumes:
  dependencies:
  home:
  run:
```

Use a checkout with a `.git` directory and create `.git/hooks` if absent. On the host fetch integration and verify `.env.local` exists, is ignored and untracked. Mask each other existing ignored secret file the same way. Confirm these paths are absent from local and fetched integration history with `git log -1 --full-history --format=%H main origin/main -- .env.local` (adjust refs and paths). A failed check keeps items pending. Adapt the dependency mount and run `docker compose -f .autopilot/compose.yml up -d --build`. The owner leaves the checkout to the runner during delivery.

Run the quality gate from the mounted project. If it has no useful gate, create the smallest check there, document it in project context and commit the gate on the integration branch before delivery. A failed gate leaves affected items pending. For credentialed commands, use a separate application service and resolve only their required variables from the host's `.env.local` through Compose. Keep credentials out of builds, agent processes and output. Verify access with the application command and report only variable names and the result.

## Prove each CLI

In the agent home, link `/skill` as `.claude/skills/sdd-lite` and `.agents/skills/sdd-lite`, so every CLI uses the owner's installed version. Log into each configured CLI with the owner's subscription in the agent container. For Codex enable device authentication in ChatGPT security settings, then use `codex login --device-auth`; verify `codex login status` shows ChatGPT. For Claude verify `claude auth status` reports `claude.ai`; do not use `--bare`. Remove API key variables (including `OPENAI_API_KEY`, `CODEX_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, and `GOOGLE_API_KEY`) from every CLI process. Verify subscription access, not API billing.

Run all probes in a disposable clone on the run volume (`git clone --no-local --single-branch -b main /workspace/project /workspace/run/probe`, using the declared integration branch). For each CLI, in order, check it runs, reaches its service, uses the subscription, finds the sdd-lite skill, answers a known prompt, then edits a known file and commits it unattended on a disposable branch. Record the starting `HEAD`. Time-limit every noninteractive call, for example `timeout 300`. In the isolated container only, the proven invocation forms are `codex exec --dangerously-bypass-approvals-and-sandbox`, `claude -p --permission-mode bypassPermissions`, and `agy -p --dangerously-skip-permissions`; select the configured model. Check directly with Git that `HEAD` changed and verify the known file, commit message and committed paths. Antigravity can time out without login or exit successfully after skipping an action. Do not trust exit status alone. Finish all logins, recreate the container retaining the volumes, then confirm each CLI can still answer using its subscription. A failure leaves affected items pending.

## Models and readiness

If the project context has no `Autopilot delivery`, ask the owner once and save it: `pr` (one pull request per run, never merged by the agent) or `local` (branches only). Items stay `pending` until it is decided.

If no decided table exists, or the owner requests a change or adds a CLI, research current published prices and benchmarks and propose a table with one row per role/level and one column per configured CLI. Models in a row should be equivalent in ability and cost. Use the format below; fill it with current models, prices and sources, not these labels as model names:

| Level | Use for | CLI 1 | CLI 2 |
|---|---|---|---|
| Top | approval; last attempt | model | model |
| Strong | Feature, Spec, Plan; Review | model | model |
| Medium | Code; corrections | model | model |
| Cheap | mechanical Code | model | model |

Judge cost per delivered feature across the whole workflow, including corrections from early mistakes. Propose Top for Feature, Spec and Plan where it costs little more than Strong; flag prices that rise with context size. Local probes establish operation only. Save the editable owner-decided table and its sources under `Agent model table` in project context; reuse it until a change is requested or a CLI is added. An undecided table leaves items pending.

Record prerequisites on earlier backlog items under `Depends on` using their IDs. Such an item may become `ready` before its listed prerequisite is delivered; deliver prerequisites first. A dependency or promise involving anything else that does not yet exist keeps it `pending`. Mark an item `ready` only when its questions, decisions, required access and authorizations are settled, every POC outcome is decided, the isolated gate passes, every configured CLI passes all probes and persistence, and the model table is decided. Otherwise set it `pending` and report what remains. Do not start delivery.
