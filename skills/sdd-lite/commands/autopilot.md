# SDD Lite · Autopilot

Run `$sdd-lite autopilot` after `refine`. Read project context, implementation conventions, the enabled backlog and the shared workflow. Use only ready items, in backlog order, with their earlier `Depends on` IDs. Use the decisions, gate, CLI workers and model table saved by Init and refine. Default delivery to `local`, the item limit to 1800 seconds and the call limit to 1200 seconds. Report missing decisions or prerequisites before starting; do not ask during the run.

## Prepare and start

Use refine's mounted project and private `origin`. Commit the gate. Start clean or resume the run's own feature branch. The runner seeds an absent private repository from the local integration branch. Reuse the run volume and configuration.

Create the JSON configuration on the run volume using the project's values. Models are ordered `[CLI, model]` pairs using `codex`, `claude`, or `agy`. The gate is an argument array run from the project root.

```json
{
  "project": "/workspace/project",
  "private_remote": "/workspace/run/private.git",
  "integration_branch": "main",
  "backlog": "/workspace/project/.specs/backlog.md",
  "items": [{"id": "001-example", "depends_on": []}],
  "gate": ["python3", "check.py"],
  "models": {"top": [["codex", "top-model"]], "strong": [["codex", "strong-model"]], "medium": [["codex", "medium-model"]], "cheap": [["codex", "cheap-model"]]},
  "workers": {"codex": "worker"},
  "reserves": {"codex": 10},
  "log": "/workspace/run/delivery.md",
  "state_dir": "/workspace/run/delivery-state",
  "delivery": "local", "item_limit": 1800, "call_limit": 1200
}
```

Place the installed `scripts/deliver.py` on the run volume and start it inside the container with `nohup python3 /workspace/run/deliver.py /workspace/run/run.json > /workspace/run/launcher.log 2>&1 < /dev/null &`. The runner locks the run volume. Read the logbook for results and restart the same command to resume. Keep secrets out of run files and use refine's separate application service for credentials.

Separate sessions handle authoring, independent approval, Code and Review. For a one-task Plan, Code uses `agent=none` and skips task review because independent Review follows. Larger plans use one worker per task. The runner records approvals, checks and stop reasons. A blocked item retains its branch and checkpoint, and independent items continue. On resume the runner merges an advanced private integration tip into the retained branch and checks the combined result. A conflict preserves the branch for resolution.

Delivery pushes the verified feature branch to fast-forward private integration. Local integration stays in place. With `local`, feature branches are already in the project. After the run, use host `git fetch origin` to restore real remote-tracking refs. With `pr` and separate publication authorization, push the logged branches and open PRs from their drafts or summaries on the host.
