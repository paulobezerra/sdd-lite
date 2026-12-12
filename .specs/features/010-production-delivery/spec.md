# SPEC — Project-specific production delivery

**ID:** 010-production-delivery · **Status:** approved · **Date:** 2026-12-12

## Problem, baseline, and goal

**Affected users:** Project owners using `refine` and `autopilot` whose Definition of Done goes beyond local branches or a single open pull request (for example, merging, deploying, and validating each feature in production, or releasing via custom non-hosted pipelines).

**Verified baseline:**
- `skills/sdd-lite/commands/refine.md` (lines 64–66) only asks once for a binary `Autopilot delivery` setting: `pr` (one PR per run, never merged by agent) or `local` (branches only). It does not study how the project is delivered today, does not capture delivery steps, proof, failure handling, access, or authorizations, and does not verify that delivery means exist and work before marking items `ready`.
- `skills/sdd-lite/commands/autopilot.md` (lines 25–34) always runs `deliver.py` for the full list of ready items in one detached container call, then stops at `local` branches or opens one `pr` for the whole run on the host.
- `skills/sdd-lite/scripts/deliver.py` (lines 575–576, 614–620, 689–691) always calls `private_update(HEAD)` and writes `{number}.delivered` immediately after Review and quality gate pass inside the container, so item `N+1` always starts on top of item `N` inside the container before any host-side merge, deploy, or live validation occurs.
- `.specs/project-context.md` (line 33) currently stores `- **Autopilot delivery:** \`pr\` (one pull request per run; the user merges)`, added alongside `skills/sdd-lite/commands/refine.md` and `skills/sdd-lite/commands/autopilot.md` in PR #12 commits `1976b9b` and `a92aa1d` (which were merged without a Review).
- `README.md` (line 104) and `docs/index.html` (lines 111–112) describe `refine` and `autopilot` as stopping at local branches with separate host publication.
- Inside the container, `.env.local` is masked with `/dev/null:ro`, `.git/hooks` and `.git/config` are mounted `:ro`, `origin` is redirected to `/workspace/run/private.git`, and the Docker socket is never mounted.

**Goal:** Enable `refine` to work out and record each project's own Definition of Done (without assuming any hosting, CI/CD tool, deployment method, or validation tool), verify that delivery means exist and work, and enable `autopilot` to execute either end-of-run or per-feature delivery unattended on the host—keeping production credentials strictly outside the container and never starting a subsequent feature on top of an unproved delivery.

## Scope and constraints

- **Included:**
  - `skills/sdd-lite/commands/refine.md`: Definition of Done discovery, settlement, delivery-means readiness check, `.specs/project-context.md` recording, and `:ro` mount of `.autopilot/delivery.sh` in the Compose recipe.
  - `skills/sdd-lite/scripts/deliver.py`: `--defer-integrate`, `--mark-delivered`, `--is-delivered`, `--ready-info`, and `--delivered-list` flags for safe host-coordinated delivery without breaking existing invocation.
  - `skills/sdd-lite/scripts/host-deliver.sh`: POSIX `sh` host-side runner that enforces `.autopilot/delivery.sh` integrity, coordinates `end-of-run` and `per-feature` delivery paces, runs host-side delivery/verification/failure hooks with host credentials, and stops immediately if a feature cannot be proved done.
  - `skills/sdd-lite/commands/autopilot.md`: generating/refreshing `.autopilot/delivery.sh` from `.specs/project-context.md` (including backward compatibility with legacy `Autopilot delivery: local` / `pr`), running preflight and unattended delivery via `host-deliver.sh`, and marking backlog items `delivered` only after the project's Definition of Done is proved reached.
  - `skills/sdd-lite/SKILL.md`, `README.md`, and `docs/index.html`: brief alignment of `refine` and `autopilot` descriptions and artifacts with project-specific Definition of Done.
  - `.autopilot/test_delivery.py`: automated simulation proving delivery across two materially different projects (one without GitHub Actions or any hosting platform, one simulating PR/CI/HTTP delivery), `end-of-run` compatibility, failure/rollback stop behavior, credential isolation, and tamper detection.
  - Review audit of PR #12 commits `1976b9b` and `a92aa1d`.
- **Out of scope:**
  - Any built-in adapter for a specific hosting provider, CI/CD platform, or deployment tool (GitHub Actions, Vercel, etc. may appear only as illustrative examples).
  - Running the real link-shortener project (deferred until after this feature is delivered).
  - Changing `.autopilot/check.py` or adding new SDD Lite commands.
- **Constraints:**
  - Hard constraint: agents inside the container must never see production credentials.
  - Hard constraint: `autopilot` executes only actions explicitly authorized in that project's Definition of Done.
  - Hard constraint: if a feature cannot be proved done, the next feature must never start on top of it.
  - Hard constraint: the Definition of Done is worked out per project with the user, never chosen from a fixed list; the skill text assumes no hosting, CI/CD, deployment, or validation tool.
  - Compatibility constraint: existing projects with `Autopilot delivery: local` or `pr` and direct `deliver.py [--check] ITEM...` invocations must continue to work.
  - Host constraint (from item 009): keep host prerequisites minimal (POSIX `sh`, `git`, `docker`, plus whatever delivery tools the project itself uses).

## Decision brief

**Verified baseline:** `deliver.py` runs inside the Docker container where `origin` points to `/workspace/run/private.git` and `.env.local` is masked. Host-side credentials (SSH keys, cloud tokens, deploy keys, real `.env.local`, CLI auth) exist only on the host. Any container-side deployment option is excluded up front because it violates the hard constraint that agents never see production credentials.

**Feature decision drivers:**
- **Hard constraints:** no production credentials in container/agent processes (`feature.md` Boundaries); no fixed platform/tool assumptions (`feature.md` Boundaries); per-feature merge/deliver/validate before next feature starts (`feature.md` Desired outcome); no next feature on top of an unproved delivery (`feature.md` Boundaries); backward compatibility with `local`/`pr` (`feature.md` Product constraints).
- **Preferences and engineering drivers:** minimal host prerequisites (POSIX `sh`, `git`, `docker` — no host Python/`jq` required); protection against container agents tampering with host-executed delivery commands; readability and maintainability of arbitrary project-specific delivery/verification/rollback steps.

### Option cards

#### Option A — Host-side POSIX `sh` runner (`host-deliver.sh`) + secret-free `.autopilot/delivery.sh` + `deliver.py` deferred-integration hooks

- **Approach:** Add minimal flags (`--defer-integrate`, `--mark-delivered`, `--is-delivered`, `--ready-info`, `--delivered-list`) to `skills/sdd-lite/scripts/deliver.py`. Ship a POSIX `sh` host runner `skills/sdd-lite/scripts/host-deliver.sh` that sources a project-local, secret-free `.autopilot/delivery.sh` (generated by `autopilot` from the user-approved Definition of Done in `.specs/project-context.md`, mounted `:ro` in the container, and SHA-256 verified before and after every container run). In `per-feature` pace, `host-deliver.sh` runs one item at a time in `deliver.py --defer-integrate`, executes host `deliver_item` + `verify_item`, and only then calls `deliver.py --mark-delivered` to advance `private.git` and `{number}.delivered`. In `end-of-run` pace, it runs all items in one `deliver.py` call and then executes `deliver_run` (and optional `verify_run`).
- **Affected components:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh` (new), `skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`, `.autopilot/test_delivery.py` (new).
- **Estimated code impact:** moderate.
- **Fit to Feature:** Meets all hard constraints and desired outcomes: arbitrary delivery/verification/failure logic is written naturally as shell functions with zero platform assumptions; production credentials stay strictly on the host; `private.git` never advances until `verify_item` succeeds; works with only POSIX `sh`, `git`, and `docker` on the host.
- **Benefits:** Preserves 009's Docker+Git-only host requirement; multi-step shell deploy/verify/rollback procedures are clear, inspectable, and syntax-checked with `sh -n`; `:ro` mount plus SHA-256 hash verification prevents container-to-host privilege escalation; `SDD_DELIVER_CMD` override enables full end-to-end local simulations without Docker.
- **Costs and risks:** POSIX `sh` requires careful quoting and portable helpers (no bashisms, portable `sha256sum`/`shasum`/`cksum` hash helper, `mkdir`-based lock).
- **Constraints or conditions:** `.autopilot/delivery.sh` must be committed on the integration branch, contain no secrets, and be mounted `:ro` in `.autopilot/compose.yml`.
- **Evidence:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/commands/refine.md` (lines 15–52 showing `:ro` mounts for `.git/hooks` and `.git/config`), `.specs/backlog.md` (item 009 host constraint and item 010 decisions).

#### Option B — Host-side Python runner (`host-deliver.py`) + JSON delivery commands in `.autopilot/autopilot.json` + `deliver.py` deferred-integration hooks

- **Approach:** Same `deliver.py` deferred-integration hooks, but the host runner is written in Python 3 (`skills/sdd-lite/scripts/host-deliver.py`) and reads delivery/verification/failure shell command strings from `.autopilot/autopilot.json` (mounted `:ro` and hash-verified).
- **Affected components:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.py` (new), `README.md`, `docs/index.html`, `.autopilot/test_delivery.py` (new).
- **Estimated code impact:** moderate.
- **Fit to Feature:** Meets all security, pacing, and platform-agnostic constraints, but **partially** fits host-environment minimalism (requires Python 3 on the host, departing from 009's "host needs only Docker and Git" design) and makes multi-line delivery/rollback scripts harder to read and edit inside JSON string escaping.
- **Benefits:** Native JSON parsing and `hashlib` on the host without POSIX shell portability concerns.
- **Costs and risks:** Adds a host Python 3 prerequisite; multi-line shell commands escaped inside JSON are error-prone for owners and agents to audit; `.autopilot/autopilot.json` would have to be mounted `:ro` (still safe, since agents never edit it).
- **Constraints or conditions:** Requires Python 3 installed on the host.
- **Evidence:** `.specs/backlog.md` item 009 ("so the host needs only Docker and Git"); `skills/sdd-lite/scripts/deliver.py`.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| Credential isolation & tamper protection | ✓ | ✓ |
| Platform-agnostic Definition of Done & pacing | ✓ | ✓ |
| Minimal host prerequisites (Docker + Git + POSIX `sh`) | ✓ | ⚠ |
| Readability & maintainability of multi-step delivery hooks | ✓ | ⚠ |
| Backward compatibility (`local` / `pr` / `deliver.py`) | ✓ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. The option cards explain the evidence and implications behind every ⚠ and ✗. No scores or totals.

**Recommendation:** Option A. It meets every hard constraint, preserves the Docker+Git-only host prerequisite established in item 009, and keeps project-specific delivery/verification/failure steps readable and syntax-checkable as plain shell functions in `.autopilot/delivery.sh`. Accepted tradeoff: `host-deliver.sh` must be written in strict, well-quoted POSIX `sh`.

**Decision requested:** None — in this unattended autopilot run for ready backlog item 010, the simplest solution (Option A) is selected and recorded below for joint approver review.

## Technical solution

**Technical decision:** Option A selected on 2026-12-12 (unattended autopilot technical decision per backlog item 010).

- **Selected — Option A (`host-deliver.sh` + `.autopilot/delivery.sh` + `deliver.py` deferred-integration hooks):** Moderate code impact across `refine.md`, `autopilot.md`, `deliver.py`, new `host-deliver.sh`, `SKILL.md`, `README.md`, `docs/index.html`, and new `.autopilot/test_delivery.py`. Meets all hard constraints and host minimalism.
- **Alternative — Option B (`host-deliver.py` + JSON commands in `autopilot.json`):** Moderate code impact; viable on functionality and security, but adds a host Python 3 requirement and forces multi-line delivery scripts into JSON strings.

**Reason for the decision:** Option A is the simplest host/container split that guarantees production credentials never enter the container, protects host execution against container tampering (`:ro` mount + SHA-256 check), supports arbitrary non-hosted and hosted delivery workflows with zero platform assumptions, and keeps host dependencies limited to POSIX `sh`, `git`, and `docker`.

## Open product questions

None.

## Credentials, permissions, and access

None. (This repository has no production environment; acceptance is verified with local simulations using dummy host-only secrets that never enter the repository or agent processes. Consuming projects record their own host-only access requirements by name/location—never secret values—in their `.specs/project-context.md` under `Definition of Done`.)

## Proofs of concept

None.

## Requirements

- **S010-01 — Project-specific Definition of Done in `refine` (`skills/sdd-lite/commands/refine.md`).**
  - Replace the binary `Autopilot delivery` (`pr` or `local`) prompt in `refine.md` with a **Definition of Done** section that:
    1. Instructs `refine` to first study how the project is currently delivered (existing scripts, CI/CD workflows, hosting config, docs, git remotes).
    2. Settles with the owner—never picking from a fixed list and assuming no hosting provider, CI/CD tool, deployment method, or validation tool (mentioning GitHub Actions, Vercel, and similar tools only as illustrative examples):
       - **Done means:** what state proves a feature is finished in this project.
       - **Pace:** `end-of-run` (run all ready items, then deliver once at the end—e.g. local branches or one open PR for the whole run) or `per-feature` (merge, deliver, and validate each feature before the next one starts—e.g. production).
       - **Steps:** the ordered host-side steps that take a reviewed feature branch to Done.
       - **Proof:** the concrete command or observable check that proves Done was reached.
       - **On failure:** what to do if delivery or proof fails (rollback/cleanup/stop); explicitly state that the next feature never starts on top of an unproved feature.
       - **Access:** host-side credentials, permissions, or tools needed (names/locations only, never secret values); agents inside the container never see production credentials.
       - **Autopilot may do alone:** explicit list of authorized host actions (for example, push, open PR, merge, deploy, verify, mark backlog `delivered`).
    3. Saves the settled answers under `## Definition of Done` in `.specs/project-context.md` (preserving backward compatibility when an existing project already has a legacy `Autopilot delivery: local` or `pr` line, unless the owner chooses to expand it).
    4. Checks that the means of delivery and verification exist and work before marking items `ready`. If something is missing, judges its complexity with the owner and, when needed, suggests adding it as the first backlog item (ordering dependent items after it via `Depends on`).
    5. Updates the Compose recipe in `refine.md` to mount `.autopilot/delivery.sh` read-only (`- ../.autopilot/delivery.sh:/workspace/project/.autopilot/delivery.sh:ro # when present`) alongside `.git/hooks:ro` and `.git/config:ro`, notes that adding or recreating `.autopilot/delivery.sh` later requires running `docker compose -f .autopilot/compose.yml up -d` (retaining volumes) so the running container applies the `:ro` bind mount, and states that production credentials stay on the host only.
    6. Updates the Definition of Ready condition so items stay `pending` until the Definition of Done is settled and its delivery means exist and work (or the prerequisite delivery item is ordered first).
  - *Affected consumers:* `refine` command users, `autopilot` command, `.specs/project-context.md`.

- **S010-02 — Deferred integration and delivery-state helpers in `deliver.py` (`skills/sdd-lite/scripts/deliver.py`).**
  - Preserve 100% of existing behavior when `deliver.py` is called as `deliver.py [--check] ITEM[:DEPENDS_ON,...] ...`.
  - Add `--defer-integrate` mode flag:
    - When passed with one or more items, `deliver()` runs the exact same Feature/Spec/Plan, Approver, Code, Review, and quality gate checks, but at the end does **not** call `private_update()` and does **not** write `{number}.delivered`.
    - Instead, it writes `RUN / f"{number}.ready-to-deliver"` as JSON `{"item": item, "branch": <current branch>, "head": <HEAD sha>}` and logs `f"{item}: READY_FOR_DELIVERY (<branch> <head[:7]>)"`.
  - Update `delivered(item)` so that when `PRIVATE` exists and has `refs/heads/{BASE}`, it checks ancestry directly inside `PRIVATE` (`git --git-dir <PRIVATE> merge-base --is-ancestor <marker_sha> refs/heads/{BASE}`) without reading or mutating `.git/refs/remotes/origin/{BASE}`, falling back to `is_ancestor(marker_sha, f"origin/{BASE}")` only when `PRIVATE` is absent or lacks `refs/heads/{BASE}`. This prevents host `git fetch origin` from clobbering `.git/refs/remotes/origin/{BASE}` and breaking `--is-delivered` or `--delivered-list`.
  - Add four fast, non-AI helper subcommands (each handled under the existing run lock without invoking `prepare()`, `quota()`, or `gate()`):
    - `--is-delivered ITEM`: exits `0` if `delivered(item)` is true, `1` otherwise.
    - `--ready-info ITEM`: reads `RUN / f"{number}.ready-to-deliver"`, verifies `item` matches, `branch` starts with `f"feature/{number}-"`, and `git rev-parse --verify <head>` succeeds; prints `<branch> <head>` to stdout and exits `0` (exits `1` with error message if missing or invalid).
    - `--mark-delivered ITEM HEAD`: verifies `PRIVATE` has `refs/heads/{BASE}` (`old`) and `HEAD` resolves to a valid commit (`head_sha`). Checks `refs/remotes/origin/{BASE}` in the project repo: if it exists, differs from `old`, and `is_ancestor(old, remote_tip)` is true (covering fast-forward, merge commit, and squash merge on real `origin`), sets `target = remote_tip`; otherwise sets `target = head_sha`. Calls `private_update(target)`, writes `target` to `RUN / f"{number}.delivered"`, removes `RUN / f"{number}.ready-to-deliver"` if present, and logs `f"{item}: MARKED_DELIVERED ({target[:7]})"`. Exits `0` on success, `1` on failure.
    - `--delivered-list ITEM ...`: for each item argument (stripping any `:DEPENDS_ON`), if `delivered(item)` is true, resolves its branch (`feature/{number}-*`) and its `{number}.delivered` SHA; sorts the delivered items by commit ancestry of their `{number}.delivered` SHA from oldest to newest (item `A` before `B` when `A`'s SHA is a strict ancestor of `B`'s SHA in `PRIVATE`, breaking ties by CLI argument order) so the last line's branch is always at `PRIVATE`'s newest integrated tip (even when a previously blocked earlier item was resumed on top of later items); prints `<item> <branch>` (one per line) to stdout and exits `0`.
  - *Affected consumers:* `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.

- **S010-03 — Host-side delivery runner (`skills/sdd-lite/scripts/host-deliver.sh`) and `.autopilot/delivery.sh` contract.**
  - Create a portable POSIX `sh` script `skills/sdd-lite/scripts/host-deliver.sh` (executable, `#!/bin/sh`, `set -eu`) invoked from the project root on the host: `host-deliver.sh [--check] ITEM[:DEPENDS_ON,...] ...`.
  - Container invocation command: defaults to `docker compose -f .autopilot/compose.yml exec -T agent python3 /skill/scripts/deliver.py`, overridable via `SDD_DELIVER_CMD` (for testing/simulation).
  - Host state & logbook: writes host logbook and lock directory to `${SDD_HOST_RUN:-${TMPDIR:-/tmp}/sdd-lite-host-<repo-hash>}` (strictly outside the git working tree so `git status --porcelain` stays clean). Uses atomic `mkdir` lock with `EXIT`/`INT`/`TERM` trap cleanup.
  - `.autopilot/delivery.sh` contract:
    - Required variables: `DELIVERY_PACE` (`end-of-run` or `per-feature`), `INTEGRATION_BRANCH` (non-empty string, e.g. `main`).
    - Required functions for `per-feature`: `deliver_item` (receives `$1=item $2=branch $3=head`) and `verify_item` (receives `$1=item $2=branch $3=head`).
    - Required function for `end-of-run`: `deliver_run` (receives `$1=delivered_items_space_sep $2=last_branch`).
    - Optional functions: `check_delivery` (host-side non-destructive prerequisite check run during `--check`), `verify_run` (receives `$1=delivered_items_space_sep $2=last_branch` after `deliver_run`), `on_failure` (receives `$1=item $2=branch $3=stage $4=reason`).
  - Integrity and security enforcement:
    - Validates `.autopilot/delivery.sh` exists and passes `sh -n`.
    - When using default Docker Compose (`SDD_DELIVER_CMD` unset) and `.autopilot/compose.yml` exists, verifies `.autopilot/compose.yml` mounts `delivery.sh` read-only (`:ro`).
    - Computes a hash of `.autopilot/delivery.sh` before any container call (portable `sha256sum` → `shasum -a 256` → `cksum` fallback) and captures every container `deliver.py` exit status without aborting under `set -e` (`rc=0; run_container ... || rc=$?`), so it **always** re-verifies the `.autopilot/delivery.sh` hash immediately after every container invocation (`--check`, `end-of-run`, and `per-feature`) regardless of `rc`; if the hash changed, logs an error and aborts immediately without executing any delivery hook.
  - `--check` mode:
    - Validates `.autopilot/delivery.sh` contract and `:ro` mount, runs `check_delivery` if defined, runs `git fetch origin "$INTEGRATION_BRANCH"` if remote `origin` exists, verifies in `per-feature` mode (when `origin/$INTEGRATION_BRANCH` exists) that local `$INTEGRATION_BRANCH` is an ancestor of `origin/$INTEGRATION_BRANCH` (failing preflight clearly if unpushed local setup commits on `$INTEGRATION_BRANCH` would diverge from remote squash/merge commits), runs container `deliver.py --check <items>` (capturing `rc` and re-verifying the `delivery.sh` hash regardless of `rc`), and logs `HOST_CHECK OK` or error and exits accordingly.
  - `end-of-run` mode:
    - Runs preflight (`--check` logic), executes container `deliver.py <items>` for the whole batch while capturing its exit code `rc` without aborting under `set -e`, immediately re-verifies `.autopilot/delivery.sh` hash (aborting on mismatch regardless of `rc`), runs `git fetch origin` (if `origin` exists), and queries delivered items via `deliver.py --delivered-list <items>` (which checks `PRIVATE` directly and returns delivered items sorted oldest-to-newest by commit ancestry so the last line's branch is `PRIVATE`'s newest tip).
    - If `--delivered-list` is non-empty (even when `rc != 0` because another item in the batch was blocked), calls `deliver_run "$delivered_items" "$last_branch"` and (if defined) `verify_run "$delivered_items" "$last_branch"`. If either fails, calls `on_failure "run" "$last_branch" "<stage>" "<reason>"` if defined, logs `DELIVERY_FAILED`, and exits non-zero.
    - If nothing was delivered, skips `deliver_run`. Logs `HOST_FINISHED` and exits `0` only if `rc == 0` (no items blocked) and delivery succeeded (exiting non-zero when `rc != 0`).
  - `per-feature` mode:
    - Runs preflight (`--check` logic), then processes `ITEM[:DEPENDS_ON,...]` arguments in order, tracking `blocked` items:
      1. If `deliver.py --is-delivered "$item"` exits `0`, logs already delivered and continues.
      2. If any dependency is in `blocked` or `deliver.py --is-delivered "$dep"` exits non-zero, marks `$item` blocked, logs skip, and continues.
      3. Runs `git fetch origin` (if `origin` exists) so the container sees the latest real `origin/$INTEGRATION_BRANCH`.
      4. Runs container `deliver.py --defer-integrate "$item"` while capturing its exit code `rc` without aborting under `set -e`, and immediately re-verifies `.autopilot/delivery.sh` hash (aborting non-zero on mismatch regardless of `rc`). If `rc != 0`, marks `$item` blocked (integration/production are untouched, so independent later items may still run) and continues.
      5. Reads `branch` and `head` via `deliver.py --ready-info "$item"`.
      6. Calls `deliver_item "$item" "$branch" "$head"`. If non-zero: calls `on_failure "$item" "$branch" "deliver" "deliver_item failed"` if defined, logs `DELIVERY_FAILED $item`, and **stops immediately** (exits non-zero; no subsequent feature starts).
      7. Calls `verify_item "$item" "$branch" "$head"`. If non-zero: calls `on_failure "$item" "$branch" "verify" "verify_item failed"` if defined, logs `DELIVERY_FAILED $item`, and **stops immediately** (exits non-zero; no subsequent feature starts).
      8. Runs `git fetch origin` (if `origin` exists), calls `deliver.py --mark-delivered "$item" "$head"`, and logs `DELIVERED_AND_VERIFIED $item`.
    - Logs `HOST_FINISHED` with blocked summary and exits `0` iff no item was blocked.
  - *Affected consumers:* `skills/sdd-lite/commands/autopilot.md`, `.autopilot/test_delivery.py`.

- **S010-04 — Autopilot command alignment (`skills/sdd-lite/commands/autopilot.md`).**
  - Update `skills/sdd-lite/commands/autopilot.md` so:
    1. Step 1 reads `Definition of Done` from `.specs/project-context.md` (with backward compatibility for legacy `Autopilot delivery: local` / `pr`) and stops pointing to `refine` if neither exists.
    2. Step 2 writes/refreshes `.autopilot/delivery.sh` in place (secret-free POSIX `sh` implementing only what the user authorized in `Definition of Done`), ensures `.autopilot/compose.yml` mounts `.autopilot/delivery.sh` read-only (`:ro`), runs `docker compose -f .autopilot/compose.yml up -d` (retaining volumes) so the running container applies/refreshes the `:ro` bind mount, commits `.autopilot/autopilot.json`, `.autopilot/delivery.sh`, and `.autopilot/compose.yml` on the integration branch, and—when the Definition of Done authorizes pushing/merging to `origin/<integration_branch>` (including `per-feature` production delivery)—pushes that setup commit to `origin/<integration_branch>` before starting `host-deliver.sh` so local `<integration_branch>`, `origin/<integration_branch>`, and `private.git` never diverge on a remote squash/merge.
    3. Step 3 runs host preflight via `sh "$SDD_SKILL/scripts/host-deliver.sh" --check ITEM[:DEPENDS_ON,...] ...` (and notes that direct `deliver.py` remains valid for legacy `local` runs without `delivery.sh`).
    4. Step 4 runs `host-deliver.sh` detached on the host (logging to host logbook outside the repo) and explains how to follow both host and container logbooks.
    5. Loop and finish clearly distinguish `end-of-run` pace (runs all items in `deliver.py`, then executes `deliver_run` once—e.g. `local` stops at branches, `pr` opens one PR for the whole run without merging unless authorized) and `per-feature` pace (merges, delivers, and validates each feature on the host before starting the next; stops immediately on failure so no feature starts on top of an unproved one).
    6. States that backlog items are marked `delivered` only after the project's Definition of Done is proved reached, and that agents inside the container never see production credentials.
  - *Affected consumers:* `autopilot` command users and agents.

- **S010-05 — Public documentation and skill index alignment (`skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`).**
  - Update the `refine` and `autopilot` descriptions/artifacts in `skills/sdd-lite/SKILL.md` (line 22), `README.md` (lines 29–30, 104), and `docs/index.html` (lines 111–112) to reflect project-specific Definition of Done, end-of-run vs. per-feature delivery pace, and host-only production credentials, keeping all three command tables aligned per `.specs/implementation.md` and passing `python3 .autopilot/check.py`.
  - *Affected consumers:* skill routing index, skill users, and GitHub Pages documentation site.

- **S010-06 — Dual-project delivery simulation and security verification suite (`.autopilot/test_delivery.py`).**
  - Add a self-contained Python 3 stdlib test script `.autopilot/test_delivery.py` that creates disposable temporary git repositories and fake CLI stubs (zero external dependencies, zero network/AI calls, cleans up temp dirs) and verifies:
    1. **Simulation 1 — No GitHub Actions, no hosting platform (`per-feature`):** bare `origin.git` + local release directory (`prod/releases/<sha>` + atomic `prod/current` symlink) + direct CLI smoke check. Proves `001-alpha` is merged, deployed, and verified in `prod/current` **before** `002-beta:001-alpha` starts; proves `002-beta` builds on top of `001-alpha` and updates `prod/current`.
    2. **Failure & rollback isolation (`per-feature`):** `003-broken` passes container review/gate, fails `verify_item`, triggers `on_failure` (rolling `prod/current` back to `002-beta`), is **not** marked delivered, and `004-after` never starts.
    3. **Simulation 2 — Hosted / CI-style delivery (`per-feature` with squash/merge commit + local HTTP server):** bare `origin.git` + simulated PR squash merge + local CI deploy hook serving the built artifact over an ephemeral localhost HTTP server + HTTP verification (`urllib`/`curl`). Proves the exact same `deliver.py` and `host-deliver.sh` serve a completely different delivery model including non-fast-forward/squash integration on `origin/main`.
    4. **End-of-run pace, partial delivery & ancestry ordering (`end-of-run`):** runs multiple items in one container call (including a scenario where an item is blocked in run 1 and resumed in run 2 on top of a later item, and a scenario where one item in a batch fails while another succeeds); asserts `deliver_run` is called once at the end with delivered items ordered oldest-to-newest by commit ancestry so `$last_branch` points to the newest integrated tip, and exits non-zero when any item was blocked.
    5. **Credential isolation:** sets `PROD_DEPLOY_SECRET` in the host environment; asserts `deliver_item`/`verify_item` receive it on the host while the agent process invoked by `deliver.py` never sees it (verified by inspecting the agent's dumped environment).
    6. **Tamper detection:** simulates a rogue container modifying `.autopilot/delivery.sh` (both when the container exits `0` and when it exits non-zero); asserts `host-deliver.sh` aborts with non-zero exit before calling `deliver_item` or `deliver_run`.
  - *Affected consumers:* Code verification, Review audit, future regressions.

- **S010-07 — Review audit of PR #12 commits `1976b9b` and `a92aa1d`.**
  - During the Review stage of feature `010-production-delivery`, the reviewer explicitly audits commits `1976b9b` and `a92aa1d` (merged with PR #12 without a Review) in `review.md` alongside the feature diff, verifying the `Autopilot delivery` text they introduced and how item 010 extends/supersedes it, and filing findings if any issue remains.
  - *Affected consumers:* Review stage (`review.md`).

## Contracts, data, and security

- **`## Definition of Done` format in `.specs/project-context.md`** (written by `refine`, read by `autopilot`):
  ```markdown
  ## Definition of Done

  - **Done means:** <what state proves a feature is finished>
  - **Pace:** <end-of-run | per-feature>
  - **Steps:** <ordered host-side steps to reach Done>
  - **Proof:** <concrete command or observable check proving Done>
  - **On failure:** <rollback/cleanup/stop policy; never start next feature on top of an unproved one>
  - **Access:** <host-only credentials/permissions/tools by name/location; never secret values; never exposed to container agents>
  - **Autopilot may do alone:** <explicit list of authorized actions, e.g. push, open PR, merge, deploy, verify, mark delivered>
  ```
  Legacy single-line `- **Autopilot delivery:** \`local\`` or `\`pr\`` remains valid as an `end-of-run` Definition of Done (`local`: stop at branches, no push; `pr`: push last delivered branch and open one PR for the run, never merge).
- **`.autopilot/delivery.sh` contract:** secret-free POSIX `sh` file committed on the integration branch and mounted `:ro` into `/workspace/project/.autopilot/delivery.sh` in `.autopilot/compose.yml`. Exports/sets `DELIVERY_PACE` and `INTEGRATION_BRANCH`, and defines `deliver_item`/`verify_item` (`per-feature`) or `deliver_run` (`end-of-run`), plus optional `check_delivery`, `verify_run`, and `on_failure`.
- **`deliver.py` new flags:** `--defer-integrate`, `--mark-delivered ITEM HEAD`, `--is-delivered ITEM`, `--ready-info ITEM`, `--delivered-list ITEM ...`. All existing flags and arguments remain unchanged.
- **Security invariants:**
  - Production credentials live ONLY on the host and are NEVER mounted into the container, written into `.autopilot/delivery.sh`, written into `.specs/`, or passed to agent processes.
  - `.autopilot/delivery.sh` is mounted `:ro` in the container AND SHA-256 verified by `host-deliver.sh` before and after every container invocation.
  - `host-deliver.sh` writes its lock and logbook outside the git working tree (`SDD_HOST_RUN` / `$TMPDIR`), never dirtying `git status`.
  - In `per-feature` pace, `private.git` and `{number}.delivered` never advance until `verify_item` exits `0`; any `deliver_item` or `verify_item` failure runs `on_failure` and halts the run immediately.

## Acceptance and verification criteria

- **Success (non-hosted per-feature):** given a project with bare `origin.git`, local release directory (`prod/current`), no GitHub Actions or hosting platform, and two dependent items (`001-alpha`, `002-beta:001-alpha`), when `host-deliver.sh` runs, then `001-alpha` is merged, deployed, and verified before `002-beta` starts, and `002-beta` then merges, deploys, and verifies on top of `001-alpha`. Test: `.autopilot/test_delivery.py` (`test_per_feature_non_hosted`).
- **Success (hosted/CI-style per-feature):** given a second project using simulated PR squash merge + local CI deploy + live HTTP server verification, when the exact same `host-deliver.sh` and `deliver.py` run, then each feature is squash-merged, deployed, verified over HTTP, and synced into `private.git` before the next starts. Test: `.autopilot/test_delivery.py` (`test_per_feature_http_squash`).
- **Success (end-of-run compatibility):** given a project with `DELIVERY_PACE=end-of-run`, when `host-deliver.sh` runs two items, then both execute in one `deliver.py` call and `deliver_run` is invoked once at the end with both items and the last branch. Test: `.autopilot/test_delivery.py` (`test_end_of_run_batch`).
- **Failure/boundary (unproved delivery stops run):** given `003-broken` fails `verify_item` and `004-after` follows it, when `host-deliver.sh` runs, then `on_failure` rolls back `prod/current`, `003-broken` is not marked delivered, `host-deliver.sh` exits non-zero, and `004-after` never starts. Test: `.autopilot/test_delivery.py` (`test_failure_rollback_and_stop`).
- **Failure/boundary (credential isolation & tamper detection):** given `PROD_DEPLOY_SECRET` set on the host, agent processes inside `deliver.py` never see it while host hooks do; given `.autopilot/delivery.sh` modified during a container step, `host-deliver.sh` aborts before running any delivery hook. Test: `.autopilot/test_delivery.py` (`test_credential_isolation`, `test_delivery_script_tamper_detection`).
- **Integration/compatibility:** all Markdown links and command docs pass `python3 .autopilot/check.py`, `sh -n skills/sdd-lite/scripts/host-deliver.sh` passes, and Review explicitly audits commits `1976b9b` and `a92aa1d`.

**Applicable gate:** `python3 .autopilot/check.py`, `sh -n skills/sdd-lite/scripts/host-deliver.sh`, `python3 -m py_compile skills/sdd-lite/scripts/deliver.py .autopilot/test_delivery.py`, and `python3 .autopilot/test_delivery.py`. Review also audits commits `1976b9b` and `a92aa1d`.

## Decisions and history

- 2026-12-12 — Selected Option A (`host-deliver.sh` + secret-free `.autopilot/delivery.sh` + `deliver.py` deferred-integration hooks) as the simplest solution preserving Docker+Git+POSIX-`sh` host prerequisites, strict host-only production credentials, and platform-agnostic delivery.
