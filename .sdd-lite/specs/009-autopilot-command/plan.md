# PLAN — Autopilot command

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-12 · **Status:** approved

## Delivery strategy

Ship the parameterized delivery loop and the short command that launches it in one task. Use the live script identified in the Spec as the implementation starting point.

2026-12-12 — The owner chose the mounted project and direct Code execution for single-task plans. The script was rewritten smaller after the first attempt was rejected.

## Tasks

- **T009-01 — Deliver refined backlog items unattended.**
  - **Requirements:** S009-01 through S009-05.
  - **Precondition:** The independent approver has approved Feature, Spec and Plan. Use the locally available `/workspace/deliver.py` baseline and the existing refine contract.
  - **Scope:** Adapt the loop to accept the project's run configuration. Keep detached operation, three author sessions, independent approval, artifact-based resume, quota selection and same-session recovery, and batched corrections. Merge the current private integration tip into a retained feature branch when needed. Reverify the combined result before pushing the feature branch to fast-forward private integration. Document preflight, the private remote, logs, resume and host handoff in `autopilot`. Document the unattended approval and correction rules in the shared workflow and Code procedure. Add routing and public instructions.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`, `.autopilot/autopilot.json`, `README.md`, `docs/index.html`.
  - **Acceptance:** Given a refined backlog and configured project, the command launches a detached run in the mounted project and requires a clean tree unless resuming the run's own branch. A ready item passes independent approval, Code, Review and the configured gate before private integration advances. An interrupted item resumes from evidence, including after an independent item advances integration. Quiet work continues when a command is running or service data arrives. A dead connection can reopen the same session. An item with open findings stops at the correction cap, and independent items continue when a prerequisite is blocked. Delivery preserves the local integration branch and leaves feature branches in the project. `pr` provides host handoff details. One task uses `agent=none` and skips task review. More tasks use one worker per task. Manual invocations retain their current rules.
  - **TDD/characterization:** Verify that the baseline hard-codes this repository's inputs. Walk the adapted entry point with a different project path, integration branch, gate and dependent item list. Inspect the successful and interrupted Git paths, quota fallback and process-based session recovery, approval isolation, correction batching and credential filtering. Use the working loop and prior experiment results for baseline evidence.
  - **Gate:** Run `python3 .autopilot/check.py`, check the runner's Python syntax, and review the instructions and diff against the Spec. Live Docker, subscription login and link-shortener validation are deferred until items 006–009 are delivered.
  - **Dependencies:** None within 009. The command consumes the refine setup from 008.

- **T009-02 — Never stop a thinking Antigravity or Claude Code agent.**
  - **Requirements:** S009-03. **Dependencies:** T009-01. **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`.
  - **Scope:** In `run_agent`, the `IDLE` check applies only when `cli == "codex"`. Remove the idle code that served the other CLIs.
  - **Acceptance:** With `IDLE` reduced, a silent fake `agy` finishes with one start and its answer is used; a silent fake `codex` is reopened with the same session ID.
- **T009-03 — Start a session only when its quota fits.**
  - **Requirements:** S009-03. **Dependencies:** T009-02. **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `.autopilot/autopilot.json`, `skills/sdd-lite/commands/autopilot.md`.
  - **Scope:** Optional setting `session_quota` by row, default `{"top": 5, "strong": 20, "medium": 15, "cheap": 5}`. `choose` accepts a CLI only when its remaining quota is above its reserve plus that value.
  - **Acceptance:** With reserve 10, a strong session starts at 31% and not at 30% or 17%; the next CLI of the row is used.
- **T009-04 — Let Antigravity do every role and keep the reasons in the logbook.**
  - **Requirements:** S009-02 through S009-04. **Dependencies:** T009-03. **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/code.md`.
  - **Scope:** `WORKER["agy"]` is `none` and `choose` no longer excludes `agy`. `code.md` says that a CLI without worker delegation does the tasks or the correction batch itself. The logbook records the approver's reason, why an item was blocked, why the run ended with an error, and the error text of a failed `git` command or agent call, up to 400 characters each, with the values of the API key variables replaced by `[hidden]`.
  - **Acceptance:** Review falls back to `agy` when it is the only CLI with quota; a revised draft, a failed call and a blocked item show why in the logbook; a key value present in the environment does not appear there.
- **T009-05 — Plans leave no decision to Code.**
  - **Requirements:** S009-02. **Dependencies:** T009-04. **Write paths:** `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/scripts/deliver.py`.
  - **Scope:** `plan.md` requires small tasks: one behavior each, finished and tested by a medium model in one session, with the files and functions to change, inputs, outputs, error cases and the proving test already decided. The approver asks for revision when a task joins behaviors that can be delivered apart or leaves a decision to Code, and never because the Spec is detailed.
  - **Acceptance:** Both texts state the rule once.
- **T009-06 — Say why the quality gate failed.**
  - **Requirements:** S009-04. **Dependencies:** T009-05. **Write paths:** `skills/sdd-lite/scripts/deliver.py`.
  - **Scope:** `gate` returns the last 400 characters of the command's output, on one line and with API key values hidden, after `quality gate failed: `. The logbook and the next correction prompt already use that text.
  - **Acceptance:** A failing gate that prints `boom` shows `quality gate failed: boom` in the logbook; a passing gate returns an empty text.

## Execution waves

- **Wave 1:** T009-01.
- **Wave 2:** T009-02.
- **Wave 3:** T009-03.
- **Wave 4:** T009-04.
- **Wave 5:** T009-05.
- **Wave 6:** T009-06.

## Final verification

Run the acceptance checks of the Spec, the gate, and the Python syntax check on the final tree.
