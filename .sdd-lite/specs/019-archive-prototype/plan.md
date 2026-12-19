# PLAN — Archive prototype

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** approved

## Delivery strategy

One cohesive cleanup checks consumers and fixtures, removes the experiment, updates the existing historical account, and verifies active behavior. The proposed Spec is ready for the explicitly authorized joint approval; independent approval of both artifacts is required before Code.

## Tasks

- **T019-01 — Remove the prototype while preserving evidence and active tests.**
  - **Requirements:** S019-01, S019-02, S019-03.
  - **Precondition:** Spec and Plan independently approved; `001-continuous-integration` integrated; record the exact pre-cleanup commit containing the prototype.
  - **Scope:** Search tracked and relevant hidden files for prototype paths and fixture use, including active scripts, tests and documentation. If the recheck finds an active dependency, stop and revise the plan with exact write paths and a preservation approach before editing those files. Otherwise remove the eleven prototype files; update the historical paragraph in `.sdd-lite/backlog.md` to name the recorded commit and explain Git-history access while preserving findings and the backlog item. Leave historical specs untouched and create no tag.
  - **Write paths:** `.autopilot/prototype/approver_test.py`, `.autopilot/prototype/check_agy.sh`, `.autopilot/prototype/check_claude.sh`, `.autopilot/prototype/check_codex.sh`, `.autopilot/prototype/claude_run.py`, `.autopilot/prototype/deliver.py`, `.autopilot/prototype/loop.py`, `.autopilot/prototype/loop_resume.py`, `.autopilot/prototype/sample_acceptance.py`, `.autopilot/prototype/sample_items.sh`, `.autopilot/prototype/sample_setup.sh`, `.sdd-lite/backlog.md`.
  - **Acceptance:** Given the pre-cleanup tree, after removal no tracked prototype files or active dependencies remain; test coverage, backlog findings and historical artifacts remain intact. Verify the historical directory targets via `git ls-tree <recorded-commit> .autopilot/prototype/` and the historical file target via `git show <recorded-commit>:.autopilot/prototype/deliver.py`. A broken active reference or failed test blocks completion; the three preserved historical links may have absent working-tree targets.
  - **TDD/characterization:** Before deletion, search for references and identify any active fixture consumer. If one exists, stop for a plan revision specifying its exact paths and preservation approach; otherwise record the search as the non-behavioral check and avoid speculative fixtures or tests.
  - **Gate:** Run `python3 .autopilot/test_delivery.py`, `python3 .autopilot/check.py`, a post-cleanup active-reference search, the historical target recovery checks, `git diff --check`, and manual documentation and diff review. Record results and limits.
  - **Dependencies:** None.

## Execution waves

- **Wave 1:** T019-01.

## Risks and final verification

Historical specs contain links to the removed directory and are intentionally immutable; the backlog's exact commit makes the files recoverable. Verify requirement coverage and the recorded commit before completing the task. The quality gate does not scan historical spec links. Code remains blocked until the separate approver approves both artifacts.
