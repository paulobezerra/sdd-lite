# PLAN — Project-specific production delivery

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-12 · **Status:** approved

## Delivery strategy

Build the container-side deferred-integration helpers (`T010-01`) and `refine.md`'s Definition of Done specification (`T010-03`) in Wave 1 with disjoint write paths. Then implement the POSIX `sh` host delivery runner (`T010-02`) on top of `deliver.py`'s helpers in Wave 2. In Wave 3, update `autopilot.md` (`T010-04`) and build the dual-project simulation and security test suite (`.autopilot/test_delivery.py`, `T010-06`) in parallel. Finally, align `skills/sdd-lite/SKILL.md`, `README.md`, and `docs/index.html` (`T010-05`) in Wave 4. Every increment preserves existing `deliver.py` and `local`/`pr` behavior and passes `python3 .autopilot/check.py`. Review then audits both the delivered feature and PR #12 commits `1976b9b` and `a92aa1d` (`S010-07`).

## Tasks

- **T010-01 — Add deferred-integration and delivery-state helpers to `deliver.py`.**
  - **Requirements:** `S010-02`.
  - **Precondition:** Feature, Spec, and Plan approved on `feature/010-production-delivery`; `skills/sdd-lite/scripts/deliver.py` at `origin/main` baseline.
  - **Scope:** In `skills/sdd-lite/scripts/deliver.py`:
    - Add a `defer_integrate=False` parameter to `deliver(item, totals, defer_integrate=False)` and parse `--defer-integrate` in `main()`. When `defer_integrate=True`, after Review and quality gate pass, skip `private_update()` and `{number}.delivered`, write `RUN / f"{number}.ready-to-deliver"` as JSON `{"item": item, "branch": git("branch", "--show-current"), "head": git("rev-parse", "HEAD")}`, and log `f"{item}: READY_FOR_DELIVERY (<branch> <head[:7]>)"`.
    - Update `delivered(item)` so that when `PRIVATE` exists and has `refs/heads/{BASE}`, it checks ancestry directly inside `PRIVATE` (`git --git-dir <PRIVATE> merge-base --is-ancestor <marker_sha> refs/heads/{BASE}`) without reading or mutating `.git/refs/remotes/origin/{BASE}`, falling back to `is_ancestor(marker_sha, f"origin/{BASE}")` only when `PRIVATE` is absent or lacks `refs/heads/{BASE}`.
    - Add four fast, non-AI helper subcommands dispatched early in `main()` (under the existing `RUN / "lock"`, without calling `prepare()`, `quota()`, or `gate()`):
      1. `--is-delivered ITEM`: return exit code `0` if `delivered(item)` is true, `1` otherwise.
      2. `--ready-info ITEM`: read `RUN / f"{number}.ready-to-deliver"`, validate `data["item"] == item`, `data["branch"].startswith(f"feature/{number}-")`, and `git("rev-parse", "--verify", data["head"])`; print `f"{data['branch']} {data['head']}"` and return `0` (print error to stderr and return `1` if missing/invalid).
      3. `--mark-delivered ITEM HEAD`: verify `PRIVATE` has `refs/heads/{BASE}` (`old`) and `HEAD` resolves (`head_sha`); inspect `refs/remotes/origin/{BASE}`—if present, `remote_tip != old`, and `is_ancestor(old, remote_tip)`, use `target = remote_tip`, else `target = head_sha`; call `private_update(target)`, write `target` to `RUN / f"{number}.delivered"`, unlink `RUN / f"{number}.ready-to-deliver"` if present, log `f"{item}: MARKED_DELIVERED ({target[:7]})"`, and return `0`.
      4. `--delivered-list ITEM ...`: for each item (stripping `:DEPENDS_ON`), if `delivered(item)` is true, resolve its `feature/{number}-*` branch and its `{number}.delivered` SHA; sort delivered items oldest-to-newest by commit ancestry of `{number}.delivered` inside `PRIVATE` (item `A` before `B` when `A`'s SHA is a strict ancestor of `B`'s SHA in `PRIVATE`, breaking ties by CLI argument order) so the last line's branch is always at `PRIVATE`'s newest integrated tip; print `f"{item} {branch}"` and return `0`.
    - Preserve exact existing behavior when invoked without the new flags.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`.
  - **Acceptance:** given a temporary git repo with `.autopilot/autopilot.json` and `PRIVATE`, when `--defer-integrate`, `--ready-info`, `--is-delivered` (even after `.git/refs/remotes/origin/{BASE}` is reset behind `PRIVATE`), `--mark-delivered` (for fast-forward, merge/squash `origin/main`, and branch-only cases), and `--delivered-list` (including an earlier CLI item resumed on top of a later item) are called, then `private.git` and `{number}.delivered` do not advance until `--mark-delivered` succeeds, `--ready-info` prints `<branch> <head>`, `--delivered-list` orders oldest-to-newest by commit ancestry with the newest tip last, invalid/missing state exits `1`, and existing `--check`/default invocation works unchanged.
  - **TDD/characterization:** Before editing, verify `python3 skills/sdd-lite/scripts/deliver.py --is-delivered 001-a` fails with unknown/unhandled behavior; after editing, run focused Python CLI assertions against a temp git repo exercising all five flags and normal `--check` compatibility.
  - **Gate:** `python3 -m py_compile skills/sdd-lite/scripts/deliver.py`, focused temp-repo CLI verification of all five flags, and `python3 .autopilot/check.py`.
  - **Dependencies:** none.

- **T010-02 — Implement POSIX `sh` host delivery runner `host-deliver.sh`.**
  - **Requirements:** `S010-03`.
  - **Precondition:** `T010-01` is `SUCCESS` and `deliver.py` exposes `--defer-integrate`, `--mark-delivered`, `--is-delivered`, `--ready-info`, and `--delivered-list`.
  - **Scope:** Create executable POSIX `sh` script `skills/sdd-lite/scripts/host-deliver.sh` (`#!/bin/sh`, `set -eu`) with:
    - Argument parsing for optional `--check` and one or more `ITEM[:DEPENDS_ON,...]` specs.
    - Container command `SDD_DELIVER_CMD` defaulting to `docker compose -f .autopilot/compose.yml exec -T agent python3 /skill/scripts/deliver.py`.
    - Host run directory `${SDD_HOST_RUN:-${TMPDIR:-/tmp}/sdd-lite-host-<repo-hash>}` strictly outside the git working tree, with `logbook.md` and atomic `mkdir` lock cleaned via `trap`.
    - `.autopilot/delivery.sh` loader and validator: verifies file exists, passes `sh -n`, sets `DELIVERY_PACE` (`end-of-run` or `per-feature`) and non-empty `INTEGRATION_BRANCH`, defines required functions (`deliver_item` and `verify_item` for `per-feature`; `deliver_run` for `end-of-run`), and when `SDD_DELIVER_CMD` is unset and `.autopilot/compose.yml` exists, verifies `.autopilot/compose.yml` mounts `delivery.sh` with `:ro`.
    - Portable hash helper (`sha256sum` → `shasum -a 256` → `cksum` fallback) that captures `.autopilot/delivery.sh` hash before any container call and wraps every container `deliver.py` invocation so its exit status `rc` is captured without aborting under `set -e` (`rc=0; ... || rc=$?`), **always** re-verifying the `.autopilot/delivery.sh` hash immediately after every container invocation (`--check`, `end-of-run`, and `per-feature`) regardless of `rc` and aborting non-zero before running any delivery hook on mismatch.
    - `--check` flow: validates `delivery.sh` and `:ro` mount, runs optional `check_delivery`, runs `git fetch origin "$INTEGRATION_BRANCH"` (when `origin` exists), verifies in `per-feature` mode (when `origin/$INTEGRATION_BRANCH` exists) that local `$INTEGRATION_BRANCH` is an ancestor of `origin/$INTEGRATION_BRANCH` (failing preflight if unpushed setup commits would diverge from remote squash/merge commits), runs container `--check <items>` (capturing `rc` and re-verifying `delivery.sh` hash regardless of `rc`), logs `HOST_CHECK OK`.
    - `end-of-run` flow: runs preflight, executes container `deliver.py <items>` while capturing `rc` without aborting under `set -e`, immediately verifies `delivery.sh` hash regardless of `rc`, fetches `origin`, queries `--delivered-list <items>` (sorted oldest-to-newest by commit ancestry), calls `deliver_run` + optional `verify_run` whenever `--delivered-list` is non-empty (even if `rc != 0` due to another blocked item; calling `on_failure` on delivery failure), logs `HOST_FINISHED`, and exits `0` only when `rc == 0` and delivery succeeded.
    - `per-feature` flow: runs preflight, iterates items in order, skips already-delivered (`--is-delivered`) or blocked-dependency items, fetches `origin`, runs container `--defer-integrate "$item"` while capturing `rc` without aborting under `set -e`, immediately verifies `delivery.sh` hash regardless of `rc` (aborting non-zero on mismatch), marks blocked and continues only independent items if `rc != 0`, otherwise reads `branch` and `head` via `--ready-info`, runs `deliver_item` and `verify_item`—on either failure calls optional `on_failure`, logs `DELIVERY_FAILED`, and exits non-zero immediately without starting any subsequent item—and on success fetches `origin`, calls container `--mark-delivered "$item" "$head"`, and logs `DELIVERED_AND_VERIFIED`.
  - **Write paths:** `skills/sdd-lite/scripts/host-deliver.sh`.
  - **Acceptance:** given valid `.autopilot/delivery.sh` in `end-of-run` or `per-feature` mode, when `host-deliver.sh` runs with `--check` or full delivery, then `sh -n` passes, preflight validates contract and `:ro` mount, hash tamper aborts before hooks, `per-feature` stops immediately on `deliver_item`/`verify_item` failure without advancing `private.git`, and the git working tree stays clean of host logs/locks.
  - **TDD/characterization:** Before creating the file, confirm `skills/sdd-lite/scripts/host-deliver.sh` does not exist; after creating it, run `sh -n skills/sdd-lite/scripts/host-deliver.sh` and a smoke check exercising `--check`, invalid `DELIVERY_PACE`, and missing `delivery.sh` error paths.
  - **Gate:** `sh -n skills/sdd-lite/scripts/host-deliver.sh`, executable bit check (`test -x`), smoke tests of validation/error exits, and `python3 .autopilot/check.py`.
  - **Dependencies:** `T010-01`.

- **T010-03 — Update `refine.md` for project-specific Definition of Done and delivery-means readiness.**
  - **Requirements:** `S010-01`.
  - **Precondition:** Feature, Spec, and Plan approved on `feature/010-production-delivery`; `skills/sdd-lite/commands/refine.md` at `origin/main` baseline.
  - **Scope:** Edit `skills/sdd-lite/commands/refine.md`:
    - In the Compose recipe (`Prepare isolation and gate`), add `- ../.autopilot/delivery.sh:/workspace/project/.autopilot/delivery.sh:ro # when present` alongside `.git/hooks:ro` and `.git/config:ro`, note that adding or recreating `.autopilot/delivery.sh` later requires running `docker compose -f .autopilot/compose.yml up -d` (retaining volumes) to apply the `:ro` bind mount, and note that production credentials stay strictly on the host (never mounted into the container or exposed to agent processes).
    - Replace the single-line `Autopilot delivery` (`pr` or `local`) paragraph under `Models and readiness` with a **Definition of Done** procedure: study how the project is delivered today first; settle with the owner (never from a fixed list; assume no hosting, CI/CD tool, deployment method, or validation tool—mentioning GitHub Actions, Vercel, etc. only as examples) the seven fields (`Done means`, `Pace` [`end-of-run` vs `per-feature`], `Steps`, `Proof`, `On failure` [never start the next feature on top of an unproved one], `Access` [names/locations on host only, no secret values], `Autopilot may do alone`); save under `## Definition of Done` in `.specs/project-context.md` (preserving backward compatibility with existing `Autopilot delivery: local` / `pr`).
    - Require verifying that the means of delivery and proof exist and work before marking items `ready`; if something is missing, judge complexity with the owner and, when needed, suggest adding it as the first backlog item (linking dependent items with `Depends on`).
    - Update the final `ready` gate sentence to require a settled Definition of Done and working delivery means (or its prerequisite backlog item ordered first).
  - **Write paths:** `skills/sdd-lite/commands/refine.md`.
  - **Acceptance:** given `skills/sdd-lite/commands/refine.md`, when reviewed against `S010-01`, then all seven Definition of Done fields, the "study today first" and "never fixed list / no platform assumptions" rules, the delivery-means readiness / first-backlog-item rule, the `:ro` mount of `.autopilot/delivery.sh`, host-only production credentials, and `Autopilot delivery` backward compatibility are present, and `python3 .autopilot/check.py` exits `0`.
  - **TDD/characterization:** Non-behavioral documentation change; verify against `S010-01` checklist and `git diff origin/main -- skills/sdd-lite/commands/refine.md`, and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py` and manual checklist verification against `S010-01`.
  - **Dependencies:** none.

- **T010-04 — Update `autopilot.md` for end-of-run and per-feature host delivery.**
  - **Requirements:** `S010-04`.
  - **Precondition:** `T010-01`, `T010-02`, and `T010-03` are `SUCCESS`.
  - **Scope:** Edit `skills/sdd-lite/commands/autopilot.md`:
    - Update Step 1 to read `## Definition of Done` (or legacy `Autopilot delivery: local` / `pr`) from `.specs/project-context.md`, stopping and pointing to `refine` if missing.
    - Update Step 2 to write/refresh `.autopilot/delivery.sh` in place (secret-free POSIX `sh` implementing only what the user authorized in `Definition of Done`), ensure `.autopilot/compose.yml` mounts `.autopilot/delivery.sh` `:ro`, run `docker compose -f .autopilot/compose.yml up -d` (retaining volumes) so the running container applies/refreshes the `:ro` bind mount, commit `.autopilot/autopilot.json`, `.autopilot/delivery.sh`, and `.autopilot/compose.yml` on the integration branch, and—when the Definition of Done authorizes pushing/merging to `origin/<integration_branch>` (including `per-feature` production delivery)—push that setup commit to `origin/<integration_branch>` before starting `host-deliver.sh` so local `<integration_branch>`, `origin/<integration_branch>`, and `private.git` do not diverge on a remote squash/merge.
    - Update Steps 3–4 to run host preflight (`sh "$SDD_SKILL/scripts/host-deliver.sh" --check ITEM[:DEPENDS_ON,...] ...`) and detached host execution (logging to host logbook outside the repo), noting direct `deliver.py` remains supported for legacy `local` runs without `delivery.sh`.
    - Update `Loop and finish` to explain both paces: `end-of-run` (runs all items in `deliver.py`, then executes `deliver_run` once—e.g. `local` stops at branches, `pr` opens one PR for the whole run without merging unless authorized) and `per-feature` (each feature runs via `deliver.py --defer-integrate`, then host `deliver_item` + `verify_item` with host-only credentials, then `--mark-delivered` before the next feature starts; any delivery/verification failure runs `on_failure` and stops the run so no feature starts on top of an unproved one).
    - Keep the rule that backlog items are marked `delivered` only after the project's Definition of Done is proved reached and that agents never see production credentials.
  - **Write paths:** `skills/sdd-lite/commands/autopilot.md`.
  - **Acceptance:** given `skills/sdd-lite/commands/autopilot.md`, when reviewed against `S010-04`, then `.autopilot/delivery.sh` generation/authorization, `host-deliver.sh` preflight and run, `end-of-run` vs. `per-feature` pacing, host-only credentials, failure-stop behavior, and legacy `local`/`pr` compatibility are accurately documented with no broken links, and `python3 .autopilot/check.py` exits `0`.
  - **TDD/characterization:** Non-behavioral documentation change; verify against `S010-04` checklist and `git diff origin/main -- skills/sdd-lite/commands/autopilot.md`, and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py` and manual checklist verification against `S010-04`.
  - **Dependencies:** `T010-01`, `T010-02`, `T010-03`.

- **T010-05 — Align `SKILL.md`, `README.md`, and `docs/index.html` with project-specific delivery.**
  - **Requirements:** `S010-05`.
  - **Precondition:** `T010-03` and `T010-04` are `SUCCESS`.
  - **Scope:** Update the concise `refine` and `autopilot` descriptions/artifacts in `skills/sdd-lite/SKILL.md` (line 22), `README.md` (command table rows and Autopilot paragraph), and `docs/index.html` (command table rows for `refine` and `autopilot`) so all three command tables reflect project-specific Definition of Done, end-of-run vs. per-feature delivery pace, and host-only production credentials without breaking any links or command documentation checks.
  - **Write paths:** `skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** given `skills/sdd-lite/SKILL.md`, `README.md`, and `docs/index.html`, when `python3 .autopilot/check.py` runs, then it exits `0` with zero broken links and all 10 commands documented, and all three command tables align with `skills/sdd-lite/commands/refine.md` and `skills/sdd-lite/commands/autopilot.md`.
  - **TDD/characterization:** Non-behavioral documentation change; inspect `git diff origin/main -- skills/sdd-lite/SKILL.md README.md docs/index.html` for alignment and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py` and diff consistency check.
  - **Dependencies:** `T010-03`, `T010-04`.

- **T010-06 — Add dual-project delivery simulation and security test suite.**
  - **Requirements:** `S010-06`.
  - **Precondition:** `T010-01` and `T010-02` are `SUCCESS`.
  - **Scope:** Create `.autopilot/test_delivery.py` (Python 3 stdlib `unittest`, zero external dependencies, cleans up all temporary directories and local HTTP servers) exercising the real `skills/sdd-lite/scripts/host-deliver.sh` and `skills/sdd-lite/scripts/deliver.py` via `SDD_DELIVER_CMD` with a deterministic fake CLI stub (creating valid `feature.md`/`spec.md`/`plan.md`/`execution.md`/`review.md` and task commits) and isolated `GIT_CONFIG_*` redirecting `origin` to `private.git` only inside the container wrapper while keeping host `origin` pointed at a real bare `origin.git`:
    1. `test_per_feature_non_hosted`: project with NO GitHub Actions and NO hosting platform—merges into bare `origin.git`, builds/copies release to `prod/releases/<sha>`, swaps `prod/current` symlink, verifies via direct CLI check; asserts `001-alpha` is live in `prod/current` before `002-beta:001-alpha` starts, and `002-beta` builds on top of `001-alpha` and updates `prod/current`.
    2. `test_failure_rollback_and_stop`: `003-broken` fails `verify_item`; asserts `on_failure` restores `prod/current` to `002-beta`, `003-broken` is not marked delivered, `host-deliver.sh` exits non-zero, and `004-after` never starts.
    3. `test_per_feature_http_squash`: second project simulating PR squash merge onto `origin.git` + local CI deploy updating an ephemeral localhost `http.server` + HTTP verification via `urllib.request`; asserts squash-merged commits sync cleanly into `private.git` and `002-web:001-web` starts from the squash-merged tip.
    4. `test_end_of_run_batch`: project with `DELIVERY_PACE=end-of-run`; asserts two items run in one `deliver.py` invocation and `deliver_run` is called once at the end with both items and the last branch (even after host `git fetch origin`), verifies partial-batch delivery still calls `deliver_run` for delivered items before exiting non-zero when another item is blocked, and verifies an earlier CLI item resumed on top of a later item appears last in `--delivered-list` so `$last_branch` points to the newest integrated tip.
    5. `test_credential_isolation`: sets `PROD_DEPLOY_SECRET` in the host environment and strips it in the container wrapper (matching Docker isolation); asserts host `deliver_item`/`verify_item` see `PROD_DEPLOY_SECRET` while the agent process invoked by `deliver.py` never sees it.
    6. `test_delivery_script_tamper_detection`: fake agent modifies `.autopilot/delivery.sh` during the container step (tested for both exit `0` and non-zero container exit); asserts `host-deliver.sh` aborts non-zero before calling `deliver_item` or `deliver_run`.
  - **Write paths:** `.autopilot/test_delivery.py`.
  - **Acceptance:** given `skills/sdd-lite/scripts/deliver.py` and `skills/sdd-lite/scripts/host-deliver.sh`, when `python3 .autopilot/test_delivery.py` runs, then all six simulation and security tests pass, leave zero temp artifacts or background servers behind, and `git status` remains clean.
  - **TDD/characterization:** Run `python3 .autopilot/test_delivery.py` after creating it; verify each failure test (`test_failure_rollback_and_stop`, `test_credential_isolation`, `test_delivery_script_tamper_detection`) actually fails if its invariant is broken, and keep only passing tests that protect acceptance rules.
  - **Gate:** `python3 -m py_compile .autopilot/test_delivery.py`, `python3 .autopilot/test_delivery.py`, and `python3 .autopilot/check.py`.
  - **Dependencies:** `T010-01`, `T010-02`.

## Execution waves

- **Wave 1:** `T010-01`, `T010-03`.
- **Wave 2:** `T010-02`.
- **Wave 3:** `T010-04`, `T010-06`.
- **Wave 4:** `T010-05`.

## Risks and final verification

- **PR #12 unaudited commits (`S010-07`):** Commits `1976b9b` and `a92aa1d` were merged in PR #12 without a Review and introduced the `Autopilot delivery` text extended by this feature. During Review, the reviewer must explicitly audit `git show 1976b9b a92aa1d` alongside the feature diff, record the audit result in `review.md`, and raise findings if any defect from those commits remains.
- **Integrated verification:** On feature completion, run `python3 .autopilot/check.py`, `sh -n skills/sdd-lite/scripts/host-deliver.sh`, `python3 -m py_compile skills/sdd-lite/scripts/deliver.py .autopilot/test_delivery.py`, and `python3 .autopilot/test_delivery.py`, confirming all six simulation and security scenarios pass and `git status` is clean.
- **Host-only Docker Compose check:** Because the autopilot container does not have `docker`, `.autopilot/test_delivery.py` simulates container isolation via `SDD_DELIVER_CMD`, stripped host secrets, and `GIT_CONFIG_*` `private.git` redirection; actual Docker Compose `:ro` mount behavior is verified statically in `host-deliver.sh` and `refine.md` and will be exercised live on the host during the link-shortener validation run.
