# PLAN — Continuous integration

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** approved

## Delivery strategy

One vertical task: the workflow is a single new file and cannot be split into meaningful increments. Existing scripts, tests and documentation stay unchanged.

## Tasks

- **T001-01 — Pull requests run the repository checks and delivery tests.**
  - **Requirements:** S001-01, S001-02, S001-03.
  - **Precondition:** Code runs in a separate worktree on an `sdd-task/...` branch (not `spec/001-continuous-integration`), which must start at the approved Spec/Plan commit; Spec and Plan independently approved; record that starting commit (`git rev-parse HEAD` at worktree start) as the implementation diff baseline in `execution.md`; `.github/` does not exist; `python3 .autopilot/check.py` exits 0.
  - **Scope:** create `.github/workflows/ci.yml`: workflow `CI`, `on: pull_request`, `permissions: contents: read`, job `checks` on `ubuntu-latest` with `timeout-minutes: 15`, steps `actions/checkout@v4` with `id: checkout` and `with: persist-credentials: false`, `python3 .autopilot/check.py`, `python3 .autopilot/test_delivery.py` (named steps). Set the delivery step `if: ${{ !cancelled() && steps.checkout.outcome == 'success' }}`; do not use `continue-on-error` so either command failure fails the job. Both commands run after successful checkout even if the first fails, unless cancelled or timed out. No secrets, no `setup-python`, no other triggers.
  - **Write paths:** `.github/workflows/ci.yml`.
  - **Acceptance:** given a fresh clone with standard Ubuntu runner tools (`git`, `python3`, `sh`, `curl`), both commands exit 0 without extra packages or external test services (the HTTP fixture is local). Parse the workflow as YAML with the one-off validator in the spec (throwaway venv outside the repo, pinned `pyyaml==6.0.2`; degraded text-assertion fallback if the index is unreachable) and assert the trigger, permissions, job, timeout, checkout ID and `persist-credentials: false`, both run steps and the explicit delivery condition; assert no `continue-on-error`, `secrets.`, `pull_request_target` or agent CLI. Check the condition for successful checkout with first-step success and failure, failed checkout, and cancellation; confirm either unsuppressed command failure fails the job. Compare the implementation diff against the recorded approved pre-Code commit: only `.github/workflows/ci.yml` is an implementation change; account for required `.sdd-lite/specs/001-continuous-integration/execution.md` separately, with no other changes.
  - **TDD/characterization:** before the change, a check that `.github/workflows/ci.yml` exists and parses fails (file absent); the existing scripts' behavior is preserved and not edited. Leave no helper test behind: the YAML assertions are a one-off command recorded in `execution.md`.
  - **Gate:** `python3 .autopilot/check.py`; clean-clone run of both commands (about 3 minutes); YAML parse (one-off validator from the spec) and text assertions.
  - **Dependencies:** none.
  - **Complexity:** 1.

## Execution waves

- **Wave 1:** T001-01.

## Risks and final verification

The real GitHub Actions run cannot be observed here without pushing. After delivery to `release/v2.0`, confirm both steps and the job result on an eligible mergeable PR targeting `release/v2.0` whose merge ref contains the workflow. Resolve merge conflicts first; a fork PR may require maintainer approval before workflows run. PRs targeting other branches run it only when their merge ref contains the workflow. Project context still says "there is no CI"; update it after merge (outside this plan's write paths).
