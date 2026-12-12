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

## Execution waves

- **Wave 1:** T009-01.

## Final verification

Run the acceptance checks of the Spec, the gate, and the Python syntax check on the final tree.
