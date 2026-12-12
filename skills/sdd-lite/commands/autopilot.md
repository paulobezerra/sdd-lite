# SDD Lite · Autopilot

Run `$sdd-lite autopilot` after `refine`. Read project context, implementation conventions, the enabled backlog and the shared workflow. Use only ready items, in backlog order, with their earlier `Depends on` IDs. Use the decisions, gate, CLI workers and model table saved by Init and refine. Default delivery to `local`, the item limit to 1800 seconds and the call limit to 1200 seconds. Report missing decisions or prerequisites before starting; do not ask during the run.

## Prepare and start

Use refine's isolated Compose agent, persisted home and workspace, and bundle transfer. On the host fetch the integration branch, verify the transfer excludes credentials as refine directs, and bundle its remote-tracking ref. In the container clone the bundle into `/workspace/repo`, check out the bundled tip, and configure a clone-local Git identity. Initialize a bare repository on the workspace volume, seed its integration branch from that tip, and replace the clone's origin with its absolute path. Check the tip, clean clone, private origin, available CLIs and independent approval model before starting. Never give the runner a user remote. Reuse the same clone, private remote and state directory on resume.

For example, after the refine clone and detached checkout have been verified, inside the container (replace `main` consistently with the declared branch):

```sh
git -C /workspace/repo switch -c main
git init --bare /workspace/private.git
git -C /workspace/repo remote remove origin
git -C /workspace/repo remote add origin /workspace/private.git
git -C /workspace/repo bundle create /workspace/seed.bundle refs/heads/main
git --git-dir=/workspace/private.git fetch /workspace/seed.bundle refs/heads/main:refs/heads/main
git -C /workspace/repo fetch origin
```

Create a JSON configuration on the workspace volume, filled from the project rather than this example. Paths are container paths; `backlog` is absolute and inside the clone. Models are ordered `[CLI, model]` pairs. Include all configured CLIs in each applicable row, with `codex`, `claude`, or `agy` as CLI names. The gate is an argument array run from the clone root.

```json
{
  "clone": "/workspace/repo",
  "private_remote": "/workspace/private.git",
  "integration_branch": "main",
  "backlog": "/workspace/repo/.specs/backlog.md",
  "items": [{"id": "001-example", "depends_on": []}],
  "gate": ["python3", "check.py"],
  "models": {"top": [["codex", "top-model"]], "strong": [["codex", "strong-model"]], "medium": [["codex", "medium-model"]], "cheap": [["codex", "cheap-model"]]},
  "workers": {"codex": "worker"},
  "reserves": {"codex": 10},
  "log": "/workspace/delivery.md",
  "state_dir": "/workspace/delivery-state",
  "bundle": "/workspace/delivery.bundle",
  "delivery": "local", "item_limit": 1800, "call_limit": 1200
}
```

Copy the installed `scripts/deliver.py` to the container workspace and start with `nohup python3 /workspace/deliver.py /workspace/run.json > /workspace/launcher.log 2>&1 < /dev/null &`. The runner locks its state directory. Inspect the logbook for outcomes; restart the same command to resume. Keep login files and secrets out of the config, logbook, clone and bundle. Application credentials stay host-side under refine's separate application service.

The runner uses separate author, independent approver, Code and Review sessions; it records approvals, checks and stop reasons. A blocked item retains its feature branch and checkpoint; its dependents wait while independent items continue. On resume it merges an advanced private integration tip into the retained branch and checks the combined result before fast-forward delivery. A conflict preserves the branch for resolution. `local` produces the bundle; `pr` also identifies the branch and draft or summary for host-side PR preparation. Import the bundle on the host and publish only with separate authorization.
