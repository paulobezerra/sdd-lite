# SDD Lite · Refine

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

Prepare backlog items with the owner for unattended delivery (manual commands do not require Docker). Read `.sdd-lite/project-context.md`, `.sdd-lite/implementation.md`, and [workflow](../guidelines/workflow.md) first.

## Select and settle

Accept `$sdd-lite refine [ID]` or `/sdd-lite refine [ID]`. Resolve the enabled backlog at its configured in-project path (default `.sdd-lite/backlog.md`). Reject missing, `disabled`, unreadable, outside-project, or ambiguous backlogs before writing. With an ID, match an exact full ID or unique 3-digit ID in `pending` or `ready`; with no ID, select all `pending`/`ready` entries in delivery order. Report missing/ambiguous/ineligible IDs before writing; preserve unrelated entries, order, and statuses. The mapped legacy exception below also admits identified original IDs whose historical status is `feature created`.

### Mapped legacy replacement readiness

Before selection or dependency checks, inspect migrated historical folders and committed local `refs/heads/feature/*` intake, matching full original backlog ID or an explicit original backlink; resolve numeric IDs uniquely first. Use the same classifier as Spec: only verified historical completion suppresses restart, branch-only work must be committed and locally available, and conflicting matches or an exact-ID retained branch without readable intake block with source refs and restart guidance. An otherwise `ready` original with unfinished legacy evidence and no valid mapping is blocked, as are its dependents; untouched ordinary `pending`/`ready` items follow the existing flow.

For a mapped original, consult the integration context's one-to-one original ID, replacement ID, pinned full seed SHA and readiness row, and verified original-ID delivery marker before historical status. A delivered marker excludes it from repeat selection. Accept an undelivered mapped original regardless of whether its retained status says `ready` or `feature created`. Validate uniqueness, the committed integration row, unchanged clean replacement branch at the pinned seed, migrated integration parent, single replacement-Spec seed diff, proposed Spec status and original-ID backlink. Missing, duplicate, colliding, inconsistent or invalid links block before branch work and leave dependents waiting. Use `spec <original ID>` to register a missing replacement; never infer or repair a mapping silently.

Apply all ordinary readiness, isolation, gate, access, POC, CLI and delivery checks to the original and its replacement. Preserve every historical entry byte for byte, including its status and wording: do not save item-specific decisions or status changes into it. Keep unresolved decisions and readiness in active integration context instead. On successful checks, update only the mapping's readiness to `ready` and commit that metadata change on the integration branch, using the existing integration setup and authorization flow; preserve the seed SHA, original entry, and manual PR preference. On failure leave or set the overlay `pending` and report the failed checks. An already-ready valid row is idempotent. Never merge or rewrite the replacement seed to set readiness. Dependencies remain keyed by original IDs and require verified delivery, not merely a ready overlay. Treat all later references to setting selected items `pending` or `ready` as overlay updates for these mapped originals and ordinary backlog status updates only for untouched items.

Check `docker info` and `docker compose version` immediately; if unavailable, explain, set selected items to `pending`, and stop.

## Ordered, one-item-at-a-time flow

Work in this order; never batch unresolved points into a summary approval list. An item is marked `ready` only after its own decisions and the readiness proof below pass.

1. **Audit contracts (before generating or validating any `.autopilot/` file).** Read the installed skill's `commands/autopilot.md`, `scripts/host-deliver.sh`, `scripts/deliver.py`, `scripts/routing.py` and the compose recipe below as governing contracts (actual preflight order, state, credentials, mounts, side effects). Audit existing project files against them, including the whole `.autopilot/delivery.sh`: source-time code, `check_delivery`, and every helper or executable reachable during preflight. List its network, process, filesystem, Git and credential effects (for example a helper that starts a local bridge even when the integration branch exists). Unknown or unauthorized effects block execution and readiness.
2. **Settle shared decisions first:** Definition of Done, delivery mode, access, isolation, CLIs and routing (see Models and readiness), dependencies. For every open point give a concrete recommendation plus selectable alternatives (the host's interactive choice prompt if supported, otherwise a numbered list). Research uncertainty; if analysis cannot settle it, propose a bounded POC under the POC rule below. Pending questions, denied access or failed checks keep the item `pending` and its dependents waiting.
3. **Prepare and authorize setup.** Prepare a runnable `delivery.sh` when the delivery mode needs one (legacy `local` without a hook needs none; do not synthesize one), routing and isolation files, the gate, and decision records. Before executing any host code or side effect, review the exact script and transitive helpers, authorize every identified action and target, and keep host-only credentials on the host. Reuse applicable grants in the Definition of Done, current owner instructions and recorded decisions; ask for and record missing action-specific grants (branch, remote, local commits). Refusal or unavailable authorization stops that action and keeps affected items `pending`. Run necessary Git setup directly; never hand the owner manual Git commands. **Telegram-originated requests:** the unconditional prohibition on `git push`, `git remote` and any modification of `origin` stands, including through a wrapper or helper, and every local commit needs inline confirmation; no general grant overrides this.
4. **Checkpoint transitions.** For each applicable checkpoint (`BOOTSTRAP_PAUSE` after a verified mark, promotion, migration, publication, resume), encode the transition in `.autopilot/delivery.sh` or authorized invoked automation with explicit completion evidence and failure handling, and verify it before continuation or resumption. A pause, printed reminder or verified delivery mark alone fails the proof. If the hook contract cannot perform and verify the transition, keep the item `pending` and report the blocker, not a manual handoff.
5. **Establish the integration setup.** Create the declared integration branch from the authorized fresh base and, when the delivery contract or host bootstrap needs a remote branch, publish it with authorization *before* the host wrapper runs (its bootstrap fetches first and `check_delivery` cannot create a missing remote branch). Commit decisions and setup on it with authorization. Use a clean checkout for the proof, preserving unrelated user changes (never discard them); if an authorized clean checkout cannot be obtained, stop with items `pending`. Ensure the real integration ref and remote satisfy the delivery contract and preflight ancestry.
6. **Isolation, then validation.** Establish container isolation (see below) and verify actual mounts and environment before any container validator. Run the quality gate. Only then validate the routing file with the installed `routing.py` `load_config_file` inside the container.
7. **Probe CLIs** (see Prove each CLI; mode-specific criteria there).
8. **Preflight, per item, in delivery order.** Analyze, recommend, settle, prove, mark, then take the next item.
   - *Ordinary item, host delivery:* run the actual authorized host `--check <ID>[:deps]` after setup and a clean checkout; verify bootstrap and dependency conditions.
   - *Legacy `local` without `delivery.sh`:* run the existing container-only `deliver.py --check <ID>[:deps]`.
   - *Mapped original with pending overlay:* the runner rejects a pending overlay before `--check`, and flipping the real row would falsely advertise readiness. First verify the real committed mapping, uniqueness, original ID, clean replacement branch, pinned full seed SHA, parent, single-Spec diff, proposed status and backlink. Then, in a disposable isolated clone/worktree with its own refs and state (isolated local remote or safe configuration that cannot mutate the real `origin` or state; authorize even temporary commits), reproduce the clean integration checkout, replacement seed ref, dependency/bootstrap evidence, setup and routing; change only the copied overlay to `ready` (commit it on a disposable integration branch if the runner needs a clean tree) and run the normal preflight there. Preserve the seed ref and SHA exactly; never merge or amend it. Separately verify the real host branch availability, hook authorization, isolation and other real prerequisites: the rehearsal is evidence for preflight only, never proof of real remote or hook effects, and never a readiness update. If the relevant setup, seed or bootstrap/dependency evidence cannot be reproduced, the proof fails. After success recheck the real mapping and seed are unchanged, then update only the real overlay to `ready` through the existing metadata commit flow. On failure retain `pending`.
   Record actual failure and authorization outcomes. No mandatory runner test suite is added to routine refinement. Unavailable checks leave the item `pending` with the failed check reported.

Save shared decisions/grants in Init artifacts and item-specific ones in the item (mapped originals: active integration context); close resolved open points; never save secrets. Bounded POC: owner authorizes action, target and cost limit; fetch the declared integration branch, create a local POC branch from its fresh remote tip, record question/bounds/result/decision in `pocs/POC-NN-slug.md` beside the resolved configured backlog target: `.sdd-lite/pocs/` for the default `.sdd-lite/backlog.md`, or the target parent’s `pocs/` for a preserved custom path (including a symlink). Resolve the destination inside the project and never write outside it, keep the item `pending` until decided, and never push.

## Prepare isolation and gate

Adapt this recipe in `.autopilot/` with pinned CLIs and Antigravity installer outside the persisted home, a non-root user matching `HOST_UID`, and no Docker socket. On the host, store in an ignored `.autopilot/.env`: `HOST_UID` (`id -u`), `SDD_ORIGIN_URL` (`git config --get remote.origin.url`), and `SDD_SKILL` (absolute path of this installed skill).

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
      - ../.autopilot/delivery.sh:/workspace/project/.autopilot/delivery.sh:ro # when present
      - dependencies:/workspace/project/node_modules
      - home:/home/agent
      - run:/workspace/run
      - ${SDD_SKILL:?set the installed sdd-lite folder}:/skill:ro
volumes:
  dependencies:
  home:
  run:
```

Use a checkout with `.git/` (create `.git/hooks` if absent). On the host, fetch integration, verify `.env.local` exists, is ignored, and untracked (mask any other ignored secret file the same way), and confirm absence from local/fetched integration history (`git log -1 --full-history --format=%H main origin/main -- .env.local`, adjusting refs/paths); failures keep items `pending`. Adapt the dependency mount and run `docker compose -f .autopilot/compose.yml up -d --build`. Leave the checkout to the runner during delivery.

Run the project's quality gate (or create a minimal gate, document in project-context, and commit on the integration branch before delivery); failures keep affected items `pending`. For credentialed commands, use a separate app service resolving only needed vars from `.env.local` via Compose (keep credentials out of builds, agent processes, and output; report only var names and result). Production credentials stay strictly on the host—never mount them into the container or expose them to agent processes. If `.autopilot/delivery.sh` is added or recreated later, run `docker compose -f .autopilot/compose.yml up -d` (retaining volumes) so the running container applies the `:ro` bind mount.

## Prove each CLI

In agent home, link `/skill` as `.claude/skills/sdd-lite` and `.agents/skills/sdd-lite`. Log into each configured CLI via owner subscription inside the container: Codex (`codex login --device-auth`, verify `codex login status` shows ChatGPT), Claude (`claude auth status` reports `claude.ai`; never use `--bare`). Strip API key vars (`OPENAI_API_KEY`, `CODEX_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`) from every CLI process so subscription access is verified, not API billing.

Probe each CLI in a disposable clone (`git clone --no-local --single-branch -b main /workspace/project /workspace/run/probe`, using the declared integration branch): verify it runs, reaches its service, uses subscription, finds `sdd-lite`, answers a prompt, and edits/commits a file unattended on a disposable branch. For each configured CLI also verify its output parser, quota reading, environment (`env`, `strip_env`), resume behavior, and any `host_bridge` health path, in isolation. Record starting `HEAD`; time-limit noninteractive calls (e.g. `timeout 300`). Subscription CLIs: verify subscription login, and repeat a subscription response after container recreation retaining volumes. Offline nodes (no subscription login): instead verify the configured local service and `host_bridge` health, reachability from the recreated container, a model response, and unattended edit/commit; do not require subscription login or re-verification; an unavailable bridge keeps affected items `pending`. In the isolated container only, use: `codex exec --dangerously-bypass-approvals-and-sandbox`, `claude -p --permission-mode bypassPermissions`, and `agy -p --dangerously-skip-permissions` with the configured model. Verify `HEAD` changed, file, commit message, and paths via Git (never trust exit status alone—Antigravity can time out without login or exit 0 after skipping). After all logins, recreate the container retaining volumes and re-verify each CLI answers via subscription; failures keep affected items `pending`.

## Models and readiness

If `## Definition of Done` is unset in `.sdd-lite/project-context.md` (and no legacy `Autopilot delivery` `local` or `pr` setting is already kept by the owner), first study how the project is delivered today (scripts, CI/CD workflows, hosting config, docs, git remotes). Never pick from a fixed list and assume no hosting provider, CI/CD tool, deployment method, or validation tool (tools such as GitHub Actions or Vercel are examples only). Settle with the owner and save under `## Definition of Done` in `.sdd-lite/project-context.md`: `Done means` (state proving a feature is finished), `Pace` (`end-of-run` for one delivery after all ready items, or `per-feature` to merge, deliver, and validate each feature before the next starts), `Steps` (ordered host-side steps from reviewed branch to Done), `Proof` (concrete command or observable check), `On failure` (rollback/cleanup/stop policy; the next feature never starts on top of an unproved one), `Access` (host-only credential/tool names and locations, never secret values—agents inside the container never see production credentials), and `Autopilot may do alone` (explicit list of authorized host actions). Verify that the means of delivery and proof exist and work before marking items `ready`; if something is missing, judge its complexity with the owner and, when needed, suggest adding it as the first backlog item (linking dependent items with `Depends on`). Keep existing `Autopilot delivery: local` / `pr` configurations working as `end-of-run` unless the owner chooses to expand them. For a generated legacy PR delivery hook, use the exported absolute `SDD_LITE_DELIVERY_SUMMARY` Markdown file as the PR body input (for example, `gh pr create --body-file "$SDD_LITE_DELIVERY_SUMMARY"`), while preserving the authorized branch, title, publication timing and existing hook arguments. The summary is read-only and exists only for the hook and verifier; do not save or modify it.

If no routing configuration exists (or the owner requests a change or adds a CLI), research current published prices and benchmarks and propose capability/cost-equivalent nodes (do not use placeholder labels as model names). Declare them in `.autopilot/autopilot.json` (until the post-022 cutover) or `.autopilot/autopilot.v2.json`, following the shape in [autopilot](autopilot.md): `clis` (argv `command`, optional `resume_command` and `schema_args`, `skill_prefix`, `output_parser`, a `quota` probe or `"unlimited"` for offline nodes, `env`, `strip_env` naming API-key variables, optional `host_bridge`), `nodes` (`cli`, `model`, optional `args`, `capability` 1–4, `cost` 0–3), `edges` for escalation, `stage_defaults` (1–4 per stage) and `scoring_weights`. Choose the weights so an eligible offline `cost: 0` node beats paid nodes of the same capability. Offline local models (for example Ollama through `opencode`) also need their host service reachable from the container (`host_bridge`) and the context and compaction settings recorded in the proof of concept (`env`); probe them as well. Validate the configuration with the runner's loader before marking items `ready`. Judge cost per delivered feature including correction rounds (choose the cheapest node that meets each stage's capability; flag context-size pricing tiers). Save the owner-decided routing configuration path and sources under the project context's agent routing policy; an undecided configuration leaves items `pending`.

Record earlier-item prerequisites under `Depends on` by ID (deliver prerequisites first; non-existent external dependencies keep items `pending`). Mark `ready` only when questions, decisions, access/authorizations, POC decisions, settled Definition of Done with working delivery means (or its prerequisite backlog item ordered first), isolated gate, CLI probes + persistence, and the validated routing configuration are all settled; otherwise keep `pending` and report what remains. Never start delivery.
