# PLAN — Continuous integration

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** open

## Delivery strategy

One vertical task: the workflow is a single new file and cannot be split into meaningful increments. Existing scripts, tests and documentation stay unchanged.

## Tasks

- **T001-01 — Pull requests run the repository checks and delivery tests.**
  - **Requirements:** S001-01, S001-02, S001-03.
  - **Precondition:** branch `spec/001-continuous-integration` checked out; `.github/` does not exist; `python3 .autopilot/check.py` exits 0.
  - **Scope:** create `.github/workflows/ci.yml`: workflow `CI`, `on: pull_request`, `permissions: contents: read`, job `checks` on `ubuntu-latest` with `timeout-minutes: 15`, steps `actions/checkout@v4`, `python3 .autopilot/check.py`, `python3 .autopilot/test_delivery.py` (named steps). No secrets, no `setup-python`, no other triggers.
  - **Write paths:** `.github/workflows/ci.yml`.
  - **Acceptance:** given a fresh clone of the branch, when `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py` are run, then both exit 0; given the workflow file, when parsed as YAML, then it has the trigger, permissions, job, timeout and two run steps above and contains no `secrets.`, `pull_request_target` or agent CLI; `git diff` against the base shows only the new file.
  - **TDD/characterization:** before the change, a check that `.github/workflows/ci.yml` exists and parses fails (file absent); the existing scripts' behavior is preserved and not edited. Leave no helper test behind: the YAML assertions are a one-off command recorded in `execution.md`.
  - **Gate:** `python3 .autopilot/check.py`; clean-clone run of both commands (about 3 minutes); YAML parse and text assertions.
  - **Dependencies:** none.
  - **Complexity:** 1.

## Execution waves

- **Wave 1:** T001-01.

## Risks and final verification

The real GitHub Actions run cannot be observed unattended; confirm on the first PR after merge. Project context still says "there is no CI"; update it after merge (outside this plan's write paths).
