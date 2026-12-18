# SDD Lite · Autopilot

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

`$sdd-lite autopilot [ID ...]` delivers `ready` backlog items unattended inside the isolated container; the script calls AI only to write or judge.

## Start

1. Read `.sdd-lite/project-context.md`, the backlog, and `.autopilot/`. Select all `ready` items in backlog order (or only given IDs), passing undelivered `Depends on` IDs (must be `ready` and earlier). Before selection and dependency checks, inspect migrated historical folders and committed local `feature/` branches for unfinished legacy work, matching exact full IDs or explicit original backlog backlinks. A legacy original, including one still marked `ready` or `feature created`, is eligible only with an unambiguous committed mapping and a `ready` overlay; stop on missing, pending, invalid or conflicting mappings. Keep original IDs in selection, dependencies and hook arguments. For a mapped original use the replacement ID for authoring, artifacts and branch, and carry both IDs in prompts. Before first adoption verify the clean pinned proposed seed, its integration-history parent, one-spec diff and backlink; never reuse legacy approval or checkpoint files. Use separate v2 ownership and checkpoints for the original/replacement pair. During an end-of-run batch a privately integrated reviewed item may unblock a later item in that batch, but record host delivery only after the applicable batch hook and verifier succeed. Stop and point to `refine` if no ready item, container, settled `## Definition of Done` (or legacy `Autopilot delivery: local` / `pr`), or decided model table exists.
2. Create/refresh `.autopilot/autopilot.json` and `.autopilot/delivery.sh` from `refine` decisions. `.autopilot/delivery.sh` must be secret-free POSIX `sh` (`DELIVERY_PACE` [`end-of-run` or `per-feature`], `INTEGRATION_BRANCH`, plus `deliver_item`/`verify_item` or `deliver_run`, and optional `check_delivery`/`verify_run`/`on_failure`) implementing only what the user authorized in `Definition of Done` (production credentials stay strictly on the host—agents inside the container never see them). Ensure `.autopilot/compose.yml` mounts `.autopilot/delivery.sh` `:ro`, run `docker compose -f .autopilot/compose.yml up -d` (retaining volumes) so the running container applies/refreshes the `:ro` bind mount, and commit `.autopilot/autopilot.json`, `.autopilot/delivery.sh`, and `.autopilot/compose.yml` on the integration branch. When the Definition of Done authorizes pushing or merging to `origin/<integration_branch>` (including `per-feature` delivery), push that setup commit to `origin/<integration_branch>` before starting `host-deliver.sh` so local `<integration_branch>`, `origin/<integration_branch>`, and `private.git` do not diverge on a remote squash or merge.

   ```json
   {
     "integration_branch": "main",
     "gate": "npm test",
     "models": {
       "top": [["codex", "<model>"], ["claude", "<model>"]],
       "strong": [["codex", "<model>"], ["claude", "<model>"]],
       "medium": [["codex", "<model>"], ["claude", "<model> --effort low"]],
       "cheap": [["codex", "<model>"], ["claude", "<model>"]]
     },
     "reserves": {"codex": 10, "claude": 35}
   }
   ```

   Rows list `[CLI, model]` (`codex`, `claude`, `agy`) by preference; `reserves` is untouched quota %. `top` must exclude `strong` models (authors never approve their own work). Optional: `author_row` (`strong`), `item_minutes` (`30`), `call_minutes` (`20`), `session_quota` (`{"top": 5, "strong": 20, "medium": 15, "cheap": 5}`).
Before each delivery hook and its verifier, the host exports `SDD_LITE_DELIVERY_SUMMARY`, an absolute read-only temporary Markdown file containing committed Review summaries and reviewed heads in the exact hook item order. Generated PR hooks use this file as their body input without changing hook arguments, publication scope, or timing. The file is removed after the hook and verifier.
3. On the host, fetch the integration branch, then preflight without AI:
   `sh "$SDD_SKILL/scripts/host-deliver.sh" --check 001-name 002-name:001-name` (`ITEM[:DEPENDS_ON,...]`). Direct `docker compose -f .autopilot/compose.yml exec -T agent python3 /skill/scripts/deliver.py --check ...` remains supported for legacy `local` runs without `.autopilot/delivery.sh`. Fix any reported issues.
4. Run the same `host-deliver.sh` command detached on the host (without `--check`), redirecting output to a host logbook outside the repo (or follow the host logbook under `${TMPDIR:-/tmp}/sdd-lite-host-*/logbook.md` and the container logbook via `docker compose -f .autopilot/compose.yml exec -T agent tail -f /workspace/run/logbook.md`). Tell the user not to edit the project during the run.

## Loop and finish

Per item: one session drafts proposed Spec and Plan; a different model independently approves both before Code; one does Code (single-task plans run directly without orchestrator/worker/task-review since independent Review follows); one does Review + corrections. Unattended Review records its delivery summary in `review.md`; the runner commits it and no per-spec `pr.md` is created or updated, regardless of the manual draft preference. Role sets the row, remaining quota sets the CLI (waits on reset if all hit reserve). The script judges from files, commits, and its own quality gate runs—never agent claims. Dropped Codex connections resume the same session; blocked items keep branch work and stop only dependents; rerunning resumes.

When the host runner reports `HOST_FINISHED`, run `git fetch origin` on the host and report each item (delivered/blocked, reason, time, quota). Execution follows the settled `Pace`: `end-of-run` runs all ready items in `deliver.py` and then calls `deliver_run` once (e.g., legacy `local` stops at feature branches with the integration branch untouched; legacy `pr` pushes the last delivered branch and opens **one PR** for the run summarizing each feature from `pr.md`/Review without merging unless authorized). `per-feature` runs each item via `deliver.py --defer-integrate`, executes host `deliver_item` and `verify_item` with host-only credentials, and calls `deliver.py --mark-delivered` before starting the next item; if `deliver_item` or `verify_item` fails, `on_failure` runs and the run stops immediately so no subsequent feature starts on top of an unproved one. Mark items `delivered` in the backlog only after the project's Definition of Done is proved reached.

Private integration ref updates use ancestry + compare-and-swap checks directly in the bare repo (push URL is never used). Retain the run volume (holds resume ownership and delivery markers); dirty resumes are accepted only on marked branches for the item folder and Plan write paths (sensitive/unrelated paths fail preflight). Network activity measures received TCP payload on agent-owned sockets via `AF_NETLINK` (socket-ownership visibility and non-TCP transports are limits).
