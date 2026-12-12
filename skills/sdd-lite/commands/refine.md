# SDD Lite · Refine

Prepare backlog items with the owner for unattended delivery. Manual use of the other commands does not require Docker. Read `.specs/project-context.md`, `.specs/implementation.md`, and the shared workflow first.

## Select and settle

Accept `$sdd-lite refine [ID]` or `/sdd-lite refine [ID]`. Resolve the enabled backlog at its configured in-project path (default `.specs/backlog.md` if no path is recorded). Reject a missing, disabled, unreadable, outside-project or ambiguous backlog before writing. With an ID select an exact full ID or unique three-digit match; accept only `pending` or `ready`. With no ID select all entries in those states in delivery order. Report a missing, ambiguous or ineligible ID before writing. Preserve all unrelated entries, order and statuses.

Check the Docker daemon with `docker info` and Compose with `docker compose version` immediately after selection. If unavailable, explain and set selected items to `pending`; stop. For each selected item, analyze its need, proposals and open points against the project and other items. Resolve contradictions with the owner; confirm decisions, access, credentials, precise destructive actions, targets and cost limits. Save shared decisions and grants in the Init artifacts, item-specific ones in the item; close resolved open points. Never save secrets. If a doubt cannot be settled by analysis, obtain the owner's authorization for a bounded POC and its action, target and cost limit. Fetch the declared integration branch and create a local POC branch from its fresh remote tip. Record question, bounds, result and the owner's decision under `pocs/` next to the backlog; keep the item pending until decided. Do not push.

## Prepare isolation and the gate

Adapt this recipe to the project's runtime and required tools in `.autopilot/`. Pin exact versions of each configured CLI in the image, including an exact Antigravity installer/version; keep tools outside the persisted home. Use a non-root user and a build context limited to `.autopilot/`. The following is the shape of the tested setup, with no host checkout mount:

```yaml
services:
  agent:
    build: .
    init: true
    security_opt: ["no-new-privileges:true"]
    cap_drop: [ALL]
    volumes:
      - home:/home/node
      - workspace:/workspace
volumes:
  home:
  workspace:
```

For example, start from `node:22-bookworm-slim`, install the project's tools plus Git and the pinned CLIs, create `/workspace` owned by `node`, then `USER node`, `WORKDIR /workspace`, and `CMD ["sleep", "infinity"]`. Adapt the home path if the user changes. Keep login files in the whole-home volume, not the image or Git. Do not mount the Docker socket.

On the host fetch the declared integration branch, for example `git fetch origin main`. Before exporting, verify `.env.local` exists, is ignored and untracked. Check the fetched ref's full history for `.env.local` without displaying its contents, for example `git log -1 --full-history --format=%H refs/remotes/origin/main -- .env.local`. If any check fails or the history check returns a commit, stop before bundling and leave affected items pending. Then bundle the remote-tracking ref. For example, with `main` replaced by that branch, run the following commands in order and stop if any fails:

```sh
git bundle create /tmp/sdd-refine.bundle refs/remotes/origin/main
git rev-parse refs/remotes/origin/main
docker compose -f .autopilot/compose.yml up -d --build
docker compose -f .autopilot/compose.yml cp /tmp/sdd-refine.bundle agent:/workspace/source.bundle
```

In the agent container, import the bundled ref into a fresh clone with `git clone --no-checkout --config remote.origin.fetch=+refs/remotes/origin/main:refs/remotes/origin/main /workspace/source.bundle /workspace/repo`, replacing `main` and the clone path as needed. Check out the printed commit detached and verify the clone's `HEAD` equals it. Keep the checkout unmounted. If a useful project gate does not exist, create the smallest check that can detect failure and document its command in project context. Create their parent directories in the clone, then copy only its named, secret-free new or changed files from the host into the clone at their repository-relative paths with `docker compose cp`, without requiring a host commit. Run the gate from the clone root; a failed transfer or gate keeps affected items pending.

For project credentials, keep `.env.local` on the host. Do not send it in the bundle, build context, shared volumes or output. For an application command requiring credentials, add a separate application service and use host-side Compose to resolve only that command's required environment variables from `.env.local`; do not put them in the agent service or CLI environment. Verify access via the intended application command and report only variable names and whether it succeeded. Keep credential values and logs out of artifacts.

## Prove each CLI

Log into each configured CLI with the owner's subscription in the agent container. For Codex enable device authentication in ChatGPT security settings, then use `codex login --device-auth`; verify `codex login status` shows ChatGPT. For Claude verify `claude auth status` reports `claude.ai`; do not use `--bare`. Remove API key variables (including `OPENAI_API_KEY`, `CODEX_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, and `GOOGLE_API_KEY`) from every CLI process. Verify subscription access, not API billing.

For each CLI, in order, check it runs, reaches its service, uses the subscription, answers a known prompt, then edits a known file and commits it unattended on a disposable branch. Before the commit probe, configure a clone-local identity with `git config user.name probe` and `git config user.email probe@example.invalid`, and record the starting `HEAD`. Time-limit every noninteractive call, for example `timeout 300`. In the isolated container only, the proven invocation forms are `codex exec --dangerously-bypass-approvals-and-sandbox`, `claude -p --permission-mode bypassPermissions`, and `agy -p --dangerously-skip-permissions`; select the configured model. Check directly with Git that `HEAD` changed and verify the known file, commit message and committed paths. Antigravity can time out without login or exit successfully after skipping an action. Do not trust exit status alone. Finish all logins, recreate the container retaining both volumes, then confirm each CLI can still answer using its subscription. A failure leaves affected items pending.

## Models and readiness

If no decided table exists, or the owner requests a change or adds a CLI, research current published prices and benchmarks and propose a table with one row per role/level and one column per configured CLI. Models in a row should be equivalent in ability and cost. Use the format below; fill it with current models, prices and sources, not these labels as model names:

| Level | Use for | CLI 1 | CLI 2 |
|---|---|---|---|
| Top | approval; last attempt | model | model |
| Strong | Feature, Spec, Plan; Review | model | model |
| Medium | Code; corrections | model | model |
| Cheap | mechanical Code | model | model |

Judge cost per delivered feature across the whole workflow, including corrections from early mistakes. Propose Top for Feature, Spec and Plan where it costs little more than Strong; flag prices that rise with context size. Local probes establish operation only. Save the editable owner-decided table and its sources under `Agent model table` in project context; reuse it until a change is requested or a CLI is added. An undecided table leaves items pending.

Record prerequisites on earlier backlog items under `Depends on` using their IDs. Such an item may become `ready` before its listed prerequisite is delivered; deliver prerequisites first. A dependency or promise involving anything else that does not yet exist keeps it `pending`. Mark an item `ready` only when its questions, decisions, required access and authorizations are settled, every POC outcome is decided, the isolated gate passes, every configured CLI passes all probes and persistence, and the model table is decided. Otherwise set it `pending` and report what remains. Do not start delivery.
