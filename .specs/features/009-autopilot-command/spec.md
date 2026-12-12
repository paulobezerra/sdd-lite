# SPEC — Autopilot command

**ID:** 009-autopilot-command · **Status:** approved · **Date:** 2026-12-12

## Baseline and technical decision

2026-12-12 — Adapt `/workspace/deliver.py`, the newer working version of [the prototype](../../../.autopilot/prototype/deliver.py), into `skills/sdd-lite/scripts/deliver.py`. Keep its three-session flow, artifact-based resume, quota chooser, same-session recovery, and batched corrections. The [prior experiments](../../backlog.md#what-was-already-tried-2026-12-12) cover the isolated CLIs, approval, delegation, and ordered delivery. A standalone Python script in the refined container gives deterministic checks and preserves progress when the initiating agent exits. The work is bounded to the existing loop, one command, and its documentation. The host needs Docker and Git. Manual use keeps the existing gates and requires neither the runner nor Docker.

The earlier prototype rejects a retained branch once private integration advances. Merge the private integration tip into the feature branch on resume. This keeps original commit IDs and the evidence that cites them, and lets delivery stay fast-forward-only.

2026-12-12 — The owner chose the mounted project and direct Code execution for single-task plans. The first implementation was rejected at task review and had grown to 661 lines, so the script was rewritten from the prototype and S009-01 to S009-05 were reduced to what the backlog decided.

## Requirements

- **S009-01 — Start and preflight.** The command reads the backlog and passes the `ready` items to the script in order, each with its undelivered `Depends on` IDs. Project settings live in the committed `.autopilot/autopilot.json`: integration branch, quality gate, model table, quota reserves, and optional time limits (default 30 minutes per item, 20 per call). `--check` verifies, without AI, a clean tree (or the run's own feature branch), the private `origin`, readable quota for each CLI, and the gate. The run is detached in the container. Run files stay on the run volume.
- **S009-02 — Sessions and approval.** Each feature uses one session for Feature, Spec, and Plan, one for Code, and one for Review with its corrections. A separate approver, never a model that drafted the artifacts in this run, judges the three together and says whether the whole plan is mechanical. The script restores the judged text, sets `approved`, and commits; that commit, not a Status written by an author, is the approval. The author revises at most twice. A plan with one task runs Code with `agent=none` and no task review; with more tasks, one worker per task. Review sets its own Status. Each correction round is one batch; a run allows two Review sessions.
- **S009-03 — Models and limits.** The role sets the row of the table and the remaining quota sets the column, skipping a CLI at its reserve. Strong drafts and reviews, Top approves and makes the last attempt, Medium codes, Cheap codes only a wholly mechanical plan. Exhausted quota moves the work to an equivalent model; with no quota left the run waits for a reset without spending the item's time. Log the quota before and after each session. Exclude Claude models through Antigravity. Agent state comes from the process and the network: a running child command or incoming service data means it is working. After 30 seconds with neither, reopen the same session, which keeps its context, up to five times; then treat the service as unavailable and use an equivalent model. A Codex turn is complete only when its terminal event arrived.
- **S009-04 — Verify and resume.** Decide from the artifact files, the `SUCCESS` entries in `execution.md`, the Review Status, the commits, and the gate run by the script. On resume, merge the private integration tip into the kept feature branch when it advanced, then continue at the first incomplete stage; Review always runs again before delivery. A merge conflict is aborted and blocks the item. A blocked item commits its work on its feature branch and stops only its dependents.
- **S009-05 — Isolate and hand off.** The private bare repository starts from the most recent of the local integration branch and the fetched remote one, and stops if they diverged. A delivered feature is pushed there as a fast-forward and the next one starts from it. The local integration branch does not move. With `pr`, the host pushes the branches and opens the pull requests after `git fetch origin`, only with the user's authorization.

## Credentials, permissions, and access

- **Docker and Git** — The maintainer provides access to the existing refined Compose service and committed integration ref. The runner writes to the mounted project, private remote and run volume. Compose supplies the Git identity. The prototype exercised commit and private delivery.
- **Agent subscriptions** — The maintainer logs in through each configured CLI. Its login comes from the persisted container home. Remove `OPENAI_API_KEY`, `CODEX_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, and `GOOGLE_API_KEY` from agent and quota subprocesses. The prior experiments verified subscription use across container recreation.
- **Application access** — The maintainer supplies the app's minimum required project credentials via refine's host-only `.env.local` and separate application service. Only application processes receive values. The consuming project's access is established by refine. Keep credentials, login files and sensitive subprocess output out of Git and the logbook.
- **Publication access** — The maintainer uses existing host Git or hosting login with push/PR rights if they choose to publish. The isolated runner receives no such access. Host publication is outside this run.

## Acceptance and verification

- Run the script in a disposable repository with a fake CLI and four items, one depending on another. Check a reopened session, a requested revision, an unfinished Code, a failing gate that blocks an item and skips only its dependent, a second run that resumes the blocked item over advanced integration, already delivered items, a dirty tree refused, local commits present in the base, and an unmoved local integration branch. Covers S009-01, S009-02, S009-04, S009-05 and session recovery in S009-03.
- Inspect model choice, reserves, quota exhaustion, terminal events, and the removal of API key variables. Covers S009-03.
- Run `python3 .autopilot/check.py`, a Python syntax check, and an instruction and diff review. A run on a real project through a refined container is deferred until items 006–009 are delivered.

## Open product questions

None.

## Proofs of concept

None required. Reuse the existing evidence.
