# SPEC — Continuous integration

**ID:** 001-continuous-integration · **Status:** approved · **Date:** 2026-12-19

**Branch:** `spec/001-continuous-integration` (existing local branch, reused; clean at the `release/v2.0` tip when proposed. `origin/main` was fetched on 2026-12-19 and is declared as the integration branch in project context.)

## Objective

Detect broken skill instructions or a broken delivery runner before merge, without relying on someone remembering to run the checks. Eligible pull requests whose GitHub merge ref contains the workflow run the existing deterministic checks and delivery tests automatically, with no agent calls and no subscription consumption.

## Users and context

Repository maintainers and contributors opening pull requests. Source: backlog item `001-continuous-integration` in `.sdd-lite/backlog.md` (status `ready`, no open points). Today `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py` are run by hand; `.github/` does not exist and project context says "there is no CI". Items 019, 005 and 003 depend on this one.

## Scope

- **In:** one GitHub Actions workflow, `.github/workflows/ci.yml`, triggered by pull requests, that runs `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py` from a clean checkout.
- **Out:** a new test framework or dependencies; the other `.autopilot/test_*.py` files (routing, waves, Telegram); linting or formatting; branch protection or required-check settings (the owner's manual GitHub setting, outside Autopilot); push-triggered runs, matrices, caching, badges, deploy or publish steps; secrets; any agent or model call; changes to `check.py`, the tests or documentation; updating project context.

## Acceptance criteria

- An eligible pull request targeting any branch, whose merge ref contains the workflow, starts one workflow run with one job; after successful checkout, both commands execute and the job succeeds only if both exit 0, unless the run is cancelled or times out.
- A failure in either command fails the job and is shown as a failed PR check; it does not block merging by itself (informational).
- The job uses no user-supplied secrets or external test services and calls no agent CLI; the delivery suite uses a local HTTP fixture.
- Both commands pass from a fresh clone using standard Ubuntu runner tools, including Git, Python 3, `sh`, and `curl`, without installing packages or using external test services.

## Constraints

- No dependency or package-manifest changes: the scripts use Python standard library and standard Ubuntu runner tools including `git`, `sh`, and `curl`; delivery tests use `curl` against a local HTTP fixture.
- `test_delivery.py` takes about 3 minutes locally (51 tests); the job needs a timeout well above that.
- The workflow must not need write permissions or secrets.

## Architecture and approach

Single file `.github/workflows/ci.yml`:

- `on: pull_request` (default activity types).
- `permissions: contents: read`.
- One job `checks` on `ubuntu-latest`, `timeout-minutes: 15`.
- Steps: `actions/checkout@v4` with `id: checkout` and `with: persist-credentials: false`, then separate `run` steps: `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py`. Set the second run step condition to `${{ !cancelled() && steps.checkout.outcome == 'success' }}` so it runs even after the first fails, but not after failed checkout or cancellation. Do not use `continue-on-error`; either command failing makes the job fail. The system Python on the runner is used; no `setup-python` step.

## Contracts and interfaces

The check is shown on the PR as `CI / checks` (workflow / job). GitHub uses the job name, `checks`, for required status checks, so branch protection can later require `checks`; this spec does not configure it ([ruleset docs](https://docs.github.com/en/repositories/configuring-branches-and-merging-in-your-repository/managing-rulesets/troubleshooting-rules)). No change to existing script interfaces; exit code 0 means success, any other code fails the job.

## Data and state

None. No persisted state, migration or artifacts; the job is stateless and leaves no uploaded artifacts.

## Credentials, permissions, and access

GitHub supplies the automatic `GITHUB_TOKEN` to `actions/checkout@v4` via its default token input to fetch the repository, scoped to `contents: read`; `persist-credentials: false` prevents checkout from retaining it in Git configuration for later steps. No user-supplied secret is required. GitHub Actions availability and repository/fork approval settings are assumed, not verified here.

## Open product questions

None

## Risks

- A hosted run cannot be observed here because nothing is pushed. After delivery to `release/v2.0`, verify on an eligible, mergeable PR targeting `release/v2.0`, whose merge ref includes the workflow; inspect both steps and the job result. GitHub does not run `pull_request` workflows for merge-conflicted PRs until conflicts are resolved, and fork PRs may require a maintainer to approve workflow runs. Other target branches obtain this workflow only when their PR merge ref contains it. Validate locally in the meantime. See [pull request events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request).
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

Detailed choices made by the agent for simplicity: trigger on `pull_request` only (eligible PRs with the workflow in their merge ref; push runs would duplicate); `ubuntu-latest` with its system Python (no version matrix, no `setup-python`); read-only token; 15-minute timeout; one job with separate steps and an explicit status condition so both run after successful checkout and each failure is attributed to its own step.

**Reason for the decision:** smallest change that meets the outcome, uses no new dependency, and keeps merge policy in the owner's hands.

## Requirements

- **S001-01** — An eligible pull request whose merge ref contains the workflow triggers the `CI` workflow with a single `checks` job on `ubuntu-latest`, read-only permissions, and a timeout of at least 10 minutes; no secrets, no agent CLI.
- **S001-02** — The job runs `python3 .autopilot/check.py` and `python3 .autopilot/test_delivery.py` from a fresh checkout, as separate steps after successful checkout, including the delivery test when the first command fails; a non-zero exit from either fails the job. Cancellation or timeout can interrupt execution.
- **S001-03** — No dependency, test framework, or existing script/documentation is added or modified; the only new file is the workflow.

## Contracts, data, and security

Workflow is read-only (`contents: read`), uses no secrets, and runs code from the PR merge ref under the default `pull_request` event (no `pull_request_target`); fork runs are subject to GitHub approval rules and do not receive privileged tokens by this configuration. Checkout does not persist credentials.

## Acceptance and verification criteria

- **Success:** given a fresh clone on an environment with standard Ubuntu runner tools (`git`, `python3`, `sh`, and `curl`), when both commands are run, then both exit 0 without extra packages or external test services. Test: run them in a temporary clone.
- **Failure/boundary:** given the workflow file, when parsed, then it is valid YAML with exactly the trigger, permissions, job, timeout and steps above, including checkout `persist-credentials: false`, checkout ID and the explicit delivery-step condition, without `continue-on-error`, `secrets.`, `pull_request_target`, or agent commands. Test: local YAML parse (one-off validator below, no repository or CI dependency) and assertions, and verify the condition for successful checkout with first-step success and failure, failed checkout, and cancellation; neither run step suppresses failure. The condition follows [GitHub status functions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions#status-check-functions); checkout configuration follows [checkout v4](https://raw.githubusercontent.com/actions/checkout/v4/README.md).
- **Integration/compatibility:** given an existing check, when the workflow runs, then `check.py` and the tests are unchanged (compare implementation changes with the approved pre-Code commit and account separately for the required `execution.md`). Confirm the real Actions run on an eligible mergeable PR targeting `release/v2.0` after delivery, subject to fork approval if applicable; this is not verifiable unattended.

**One-off YAML validator (the Code environment has no YAML parser or Actions linter):** run in a throwaway directory outside the repository, e.g. `V=$(mktemp -d) && python3 -m venv "$V/venv" && "$V/venv/bin/pip" install -q pyyaml==6.0.2 && "$V/venv/bin/python" -I -c 'import sys,yaml; d=yaml.safe_load(open(sys.argv[1])); print(d)' "$PWD/.github/workflows/ci.yml"`, then assert the parsed structure in the same interpreter. It needs package-index access only for this command; nothing is added to the repository, requirements or workflow. If the index is unreachable, record that in `execution.md` and fall back to exact-text assertions (`grep -F`) on each required line plus a check that the file has no tabs and consistent two-space indentation; report the gate as degraded.

**Applicable gate:** `python3 .autopilot/check.py` (it does not judge content) plus the clean-clone run of both commands and the YAML assertions.

## Decisions and history

- 2026-12-19 — Single workflow with `pull_request` trigger, system Python, 15-minute timeout, informational check. Reason: backlog decisions and simplicity. Branch protection and project-context update left to the owner/Review.
