# SDD Lite · Autopilot

`$sdd-lite autopilot [ID ...]` delivers `ready` backlog items unattended inside the isolated container; the script calls AI only to write or judge.

## Start

1. Read `.specs/project-context.md`, the backlog, and `.autopilot/`. Select all `ready` items in backlog order (or only given IDs), passing undelivered `Depends on` IDs (must be `ready` and earlier). Stop and point to `refine` if no ready item, container, or decided model table exists.
2. Create/refresh `.autopilot/autopilot.json` from `refine` decisions and commit on the integration branch:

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
3. On the host, fetch the integration branch, then preflight without AI:
   `docker compose -f .autopilot/compose.yml exec -T agent python3 /skill/scripts/deliver.py --check 001-name 002-name:001-name` (`ITEM[:DEPENDS_ON,...]`). Fix any reported issues.
4. Run the same command detached (`exec -d`, without `--check`), tell the user not to edit the project during the run, and show the logbook tail: `docker compose -f .autopilot/compose.yml exec -T agent tail -f /workspace/run/logbook.md`.

## Loop and finish

Per item: one session drafts Feature/Spec/Plan; a different model approves them; one does Code (single-task plans run directly without orchestrator/worker/task-review since independent Review follows); one does Review + corrections. Role sets the row, remaining quota sets the CLI (waits on reset if all hit reserve). The script judges from files, commits, and its own quality gate runs—never agent claims. Dropped Codex connections resume the same session; blocked items keep branch work and stop only dependents; rerunning resumes.

When the logbook reports `FINISHED`, run `git fetch origin` on the host and report each item (delivered/blocked, reason, time, quota). Per `Autopilot delivery`: `local` stops with local feature branches (integration branch untouched); `pr` (which authorizes the push) pushes the last delivered branch (containing all prior ones) and opens **one PR** for the run against the integration branch summarizing each feature from `pr.md`/Review (never merge; open no PR if nothing delivered). Mark items `delivered` in the backlog only after reaching the configured delivery level.

Private integration ref updates use ancestry + compare-and-swap checks directly in the bare repo (push URL is never used). Retain the run volume (holds resume ownership and delivery markers); dirty resumes are accepted only on marked branches for the item folder and Plan write paths (sensitive/unrelated paths fail preflight). Network activity measures received TCP payload on agent-owned sockets via `AF_NETLINK` (socket-ownership visibility and non-TCP transports are limits).
