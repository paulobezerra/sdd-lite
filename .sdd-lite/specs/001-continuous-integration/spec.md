# SPEC — Continuous integration

**ID:** 001-continuous-integration · **Status:** proposed · **Date:** 2026-12-19

**Branch:** `spec/001-continuous-integration` (existing local branch, reused; checked out clean at the `release/v2.0` tip. `origin/main` was fetched on 2026-12-19 and is declared as the integration branch in project context.)

## Objective

Detect broken skill instructions or a broken delivery runner before merge, without relying on someone remembering to run the checks. Every pull request runs the existing deterministic checks and delivery tests automatically, with no agent calls and no subscription consumption.

## Users and context

Repository maintainers and contributors opening pull requests. Source: backlog item `001-continuous-integration` in `.sdd-lite/backlog.md` (status `ready`, no open points). Today `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py` are run by hand; `.github/` does not exist and project context says "there is no CI". Items 019, 005 and 003 depend on this one.

## Scope

- **In:** one GitHub Actions workflow, `.github/workflows/ci.yml`, triggered by pull requests, that runs `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py` from a clean checkout.
- **Out:** a new test framework or dependencies; the other `.autopilot/test_*.py` files (routing, waves, Telegram); linting or formatting; branch protection or required-check settings (the owner's manual GitHub setting, outside Autopilot); push-triggered runs, matrices, caching, badges, deploy or publish steps; secrets; any agent or model call; changes to `check.py`, the tests or documentation; updating project context.

## Acceptance criteria

- A pull request against any branch starts one workflow run with one job that executes both commands and reports success only if both exit 0.
- A failure in either command fails the job and is shown as a failed PR check; it does not block merging by itself (informational).
- The job uses no secrets, no network services beyond fetching the repository and runner-provided tooling, and calls no agent CLI.
- Both commands pass from a fresh clone of the branch with only `git` and `python3` available (verified locally; see Acceptance and verification).

## Constraints

- No dependency or package-manifest changes: both scripts use the Python standard library plus `git`, which the GitHub-hosted Ubuntu image provides.
- `test_delivery.py` takes about 3 minutes locally (51 tests); the job needs a timeout well above that.
- The workflow must not need write permissions or secrets.

## Architecture and approach

Single file `.github/workflows/ci.yml`:

- `on: pull_request` (default activity types).
- `permissions: contents: read`.
- One job `checks` on `ubuntu-latest`, `timeout-minutes: 15`.
- Steps: `actions/checkout@v4` (default shallow clone, no credentials persisted beyond the default), then two `run` steps: `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py`. The system Python on the runner is used; no `setup-python` step.

## Contracts and interfaces

The check name shown on the PR is the workflow/job name `CI / checks`. Branch protection can reference it later; this spec does not configure it. No change to existing script interfaces; exit code 0 means success, any other code fails the job.

## Data and state

None. No persisted state, migration or artifacts; the job is stateless and leaves no uploaded artifacts.

## Credentials, permissions, and access

None. The workflow uses the default read-only `GITHUB_TOKEN` for checkout only. Enabling GitHub Actions on the repository is assumed (GitHub default); not verified here.

## Open product questions

None

## Risks

- The run on GitHub cannot be observed unattended because nothing is pushed; the first PR after merge is the real proof. Mitigation: validate YAML locally and reproduce the exact commands in a fresh clone.
- `test_delivery.py` is slow and may behave differently on the runner (git identity, default branch name). Mitigation: the tests configure their own git identity; the timeout allows margin; if the runner exposes a difference the failure is informational and fixed in a follow-up.
- Project context still says "there is no CI". Stage write boundaries forbid editing it here; the Review or owner should update it after merge.

## Proofs of concept

None

## Decision brief — complete before asking the user to choose

**Verified baseline:** `python3 .autopilot/check.py` prints `OK: 17 files, 10 commands` and exits 0. `python3 .autopilot/test_delivery.py` ran 51 tests in about 172 s and passed on 2026-12-19. No `.github/` directory exists. Python 3.11 locally; scripts use only the standard library.

**Decision drivers:** backlog decisions (single small workflow, no new framework, informational check, clean-checkout verification); no agent calls (S001-01..03); simplest solution.

### Option cards

Only one solution is viable and no alternative is presented: the backlog already fixes the decisions (GitHub Actions, one small workflow, existing scripts). Other CI providers fail the stated scope (the repository is on GitHub and the owner specified GitHub Actions); splitting into several workflows or jobs, matrices, or `setup-python` adds complexity the owner excluded.

**Recommendation:** proceed with the single workflow described above.

**Decision requested:** None — proceed with the only viable solution.

## Technical solution

**Technical decision:** 2026-12-19 — single evident solution, fixed by the approved backlog decisions: one `.github/workflows/ci.yml` running the two existing scripts on `pull_request`.

Detailed choices made by the agent for simplicity: trigger on `pull_request` only (the item asks for every PR; push runs would duplicate); `ubuntu-latest` with its system Python (no version matrix, no `setup-python`); read-only token; 15-minute timeout; one job with two sequential steps so each failure is attributed to its own step.

**Reason for the decision:** smallest change that meets the outcome, uses no new dependency, and keeps merge policy in the owner's hands.

## Requirements

- **S001-01** — A pull request triggers the `CI` workflow with a single `checks` job on `ubuntu-latest`, read-only permissions, and a timeout of at least 10 minutes; no secrets, no agent CLI.
- **S001-02** — The job runs `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py` from a fresh checkout, as separate steps; a non-zero exit from either fails the job.
- **S001-03** — No dependency, test framework, or existing script/documentation is added or modified; the only new file is the workflow.

## Contracts, data, and security

Workflow is read-only (`contents: read`), uses no secrets, and runs repository code only from the PR's own checkout under the default `pull_request` event (no `pull_request_target`), so fork PRs run without privileged tokens.

## Acceptance and verification criteria

- **Success:** given a fresh clone of the branch with only `git` and `python3`, when both commands are run, then both exit 0. Test: run them in a temporary clone.
- **Failure/boundary:** given the workflow file, when parsed, then it is valid YAML with exactly the trigger, permissions, job, timeout and steps above and no `secrets.` reference, no `pull_request_target`, no agent command. Test: local YAML parse plus text assertions.
- **Integration/compatibility:** given an existing check, when the workflow runs, then `check.py` and the tests are unchanged (`git diff` shows only the new file). The real Actions run is confirmed on the first PR after merge (not verifiable unattended).

**Applicable gate:** `python3 .autopilot/check.py` (it does not judge content) plus the clean-clone run of both commands and the YAML assertions.

## Decisions and history

- 2026-12-19 — Single workflow with `pull_request` trigger, system Python, 15-minute timeout, informational check. Reason: backlog decisions and simplicity. Branch protection and project-context update left to the owner/Review.
