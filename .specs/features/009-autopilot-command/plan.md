# PLAN — Autopilot command

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-12 · **Status:** approved

## Delivery strategy

Ship the parameterized delivery loop and the short command that launches it in one task. Use the live script identified in the Spec as the implementation starting point.

2026-12-12 — The owner chose the mounted project and direct Code execution for single-task plans.

## Tasks

- **T009-01 — Deliver refined backlog items unattended.**
  - **Requirements:** S009-01 through S009-05.
  - **Precondition:** The independent approver has approved Feature, Spec and Plan. Use the locally available `/workspace/deliver.py` baseline and the existing refine contract.
  - **Scope:** Adapt the loop to accept the project's run configuration. Keep detached operation, three author sessions, independent approval, artifact-based resume, quota selection and same-session recovery, and batched corrections. Merge the current private integration tip into a retained feature branch when needed. Reverify the combined result before pushing the feature branch to fast-forward private integration. Document preflight, the private remote, logs, resume and host handoff in `autopilot`. Document the unattended approval and correction rules in the shared workflow and Code procedure. Add routing and public instructions.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** Given a refined backlog and configured project, the command launches a detached run in the mounted project and requires a clean tree unless resuming the run's own branch. A ready item passes independent approval, Code, Review and the configured gate before private integration advances. An interrupted item resumes from evidence, including after an independent item advances integration. Quiet work continues when a command is running or service data arrives. A dead connection can reopen the same session. An item with open findings stops at the correction cap, and independent items continue when a prerequisite is blocked. Delivery preserves the local integration branch and leaves feature branches in the project. `pr` provides host handoff details. One task uses `agent=none` and skips task review. More tasks use one worker per task. Manual invocations retain their current rules.
  - **TDD/characterization:** Verify that the baseline hard-codes this repository's inputs. Walk the adapted entry point with a different project path, integration branch, gate and dependent item list. Inspect the successful and interrupted Git paths, quota fallback and process-based session recovery, approval isolation, correction batching and credential filtering. Use the working loop and prior experiment results for baseline evidence.
  - **Gate:** Run `python3 .autopilot/check.py`, check the runner's Python syntax, and review the instructions and diff against the Spec. Live Docker, subscription login and link-shortener validation are deferred until items 006–009 are delivered.
  - **Dependencies:** None within 009. The command consumes the refine setup from 008.

## Execution waves

- **Wave 1:** T009-01.

## Final verification

- Trace A blocking with unfinished work and evidence, B delivering independently, then A resuming. Check that A's checkpoint and earlier commits survive the merge of B's integration tip into A's retained branch. Check that A resumes the first incomplete stage, keeps its correction count, and gets fresh acceptance, Review and gate results on the combined tree before a fast-forward. Confirm a merge conflict preserves A's work and is logged, and a failed recheck leaves private integration and the handoff at B.
- Trace a quiet call with a child command and one with incoming service data. Check that a terminal event (`turn.completed` or `turn.failed` in Codex) finishes the turn and a process exit alone leaves it incomplete. Check that 30 seconds without either activity signal reopens the same ID up to five times within the original call limit. Use `codex exec resume` for Codex and the CLI's own resume option for Claude Code and Antigravity. Check that a live call with no resume available runs until completion or the call limit and reports the outcome. Time and silence never trigger a fresh session.
