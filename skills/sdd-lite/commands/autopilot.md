# SDD Lite · Autopilot

`$sdd-lite autopilot [ID ...]` delivers the backlog items that `refine` left `ready`, without the user. A script runs inside the isolated container and calls AI only to write or to judge.

## Start

1. Read the project context, the backlog and `.autopilot/`. Select every `ready` item in backlog order, or only the given IDs. Pass each item's `Depends on` IDs that are not delivered yet; they must be ready and come earlier in the run. Stop and point to `refine` if there is no ready item, container or decided model table.
2. Create or refresh `.autopilot/autopilot.json` from the decisions saved by `refine`, and commit it on the integration branch:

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

   Each row lists `[CLI, model]` in order of preference; the CLIs are `codex`, `claude` and `agy`. `reserves` is the quota percentage the run leaves untouched. The top row needs a model that is not in the strong row, because an author never approves its own work. Optional: `author_row` (default `strong`), `item_minutes` (30), `call_minutes` (20), `session_quota` (`{"top": 5, "strong": 20, "medium": 15, "cheap": 5}`).
3. On the host, fetch the integration branch. Then check, without AI, the clean tree, the private `origin`, the logins and the quality gate:

   `docker compose -f .autopilot/compose.yml exec -T agent python3 /skill/scripts/deliver.py --check 001-name 002-name:001-name`

   Each argument is `ITEM[:DEPENDS_ON,...]`. Fix what it reports.
4. Start the same command detached, with `exec -d` and without `--check`. Tell the user not to edit the project during the run and where the logbook is: `docker compose -f .autopilot/compose.yml exec -T agent tail -f /workspace/run/logbook.md`.

## What the script does

For each item: one session writes Feature, Spec and Plan; a different model approves them; one session does Code; one does Review and its corrections. A plan with a single task is coded without an orchestrator, a worker or a task review, because the independent Review follows. The role sets the model row and the remaining quota sets the CLI. With every CLI at its reserve, it waits for a reset.

The script decides from files, commits and the quality gate it runs itself, never from what an agent says. A dropped Codex connection reopens the same session; Antigravity and Claude Code run until they exit or hit the call limit. A blocked item keeps its work on its feature branch and stops only its dependents. Running the same command again resumes the run.

## Finish

When the logbook says `FINISHED`, run `git fetch origin` on the host to restore the real remote references. Report each item as delivered or blocked, with the reason, the time and the quota used. The feature branches are in the user's repository, each one starting from the previous delivered one; the local integration branch is untouched.

Follow `Autopilot delivery` in the project context. With `local`, stop there. With `pr`, which already authorizes this push, open one pull request for the whole run without asking again, however many items it delivered: from the host, push the last delivered branch, which contains all the others, and base it on the integration branch. Its description has a short section per feature, taken from its `pr.md` or Review, so the user reviews once. Never merge it: the merge is the user's. Open no pull request when nothing was delivered. Set delivered items to `delivered` in the backlog only once the delivery level chosen for the project is reached.

The private integration ref is updated directly in the verified bare repository with ancestry and compare-and-swap checks; the configured push URL is never used. Resume ownership and delivery markers stay on the run volume, so retain that volume. A dirty resume is accepted only on a marked branch and only for the item folder and declared Plan write paths; sensitive or unrelated paths stop preflight. Network activity reads received TCP payload on sockets owned by the agent process tree via Linux socket diagnostics (`AF_NETLINK`). Socket ownership visibility and non-TCP transports are limits of this measurement.
