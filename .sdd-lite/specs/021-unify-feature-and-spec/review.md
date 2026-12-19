# REVIEW — Unify feature and spec

**Source:** [feature.md](feature.md) · [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-19 · **Status:** complete

## Baseline and limits

- **Branch & HEAD:** `feature/021-unify-feature-and-spec` at `ad0b86c90cd276a98fbd06afe344c8baebb48020` (`ad0b86c`, `wip(021): blocked`, which normalized commit fields in `execution.md`). Working tree clean before Review; no `poc/*` branches exist (`git branch --list 'poc/*'`).
- **Diff baseline:** `$(git merge-base release/v2.0 HEAD)..HEAD` (`304c83ac`..`ad0b86c`), 37 changed files (`+3433/-325`). Repository `.specs/` files outside `.specs/features/021-unify-feature-and-spec/` (`.specs/project-context.md`, `.specs/implementation.md`, `.specs/backlog.md`) remain unmodified as required by `S021-08` and the release bootstrap constraint.
- **Publication:** `git ls-remote origin feature/021-unify-feature-and-spec` returned empty (local branch only; unverified remote publication is an audit limit, and Review neither commits nor pushes).
- **Execution baseline:** All 31 tasks (`T021-01` through `T021-31`) in [execution.md](execution.md) have `SUCCESS` entries (with `T021-14` and `T021-30` showing interrupted `PENDING` attempt 1 entries superseded by `SUCCESS` attempt 2 entries).
- **Checks run during this Review (2026-12-19, Linux workspace):**
  - `python3 .autopilot/check.py` → passed (`OK: 16 files, 9 commands`).
  - `python3 .autopilot/test_delivery.py` → passed (`Ran 37 tests in 241.304s`, `OK`). Note: tests in `.autopilot/test_delivery.py` exercise runner/host delivery, migration guards, replacements, projections, draft ownership, and v1 bootstrap handoff using local fixture remotes and fake agent/hook runners rather than a live Docker container or remote GitHub Pages/PR host.
  - `git diff --check $(git merge-base release/v2.0 HEAD)..HEAD` → passed (exit 0).
  - `sh -n skills/sdd-lite/scripts/host-deliver.sh` → passed (`syntax ok`).
- **Environment limits:** Live container execution (`docker compose`), host-only remote push to `origin/release/v2.0`, and real v1 host logbook/checkpoint files were not run here and remain bounded to the fixture coverage above.

## Verified requirements

- **S021-01, S021-02, S021-03, S021-05, S021-08 (Unified `spec` stage, templates, commands, guidelines, docs — `T021-01`, `T021-04`, `T021-06`–`T021-12`, `T021-22`, `T021-23`, `T021-28`, `T021-29`):**
  - Verified `skills/sdd-lite/commands/feature.md` and `skills/sdd-lite/templates/feature.md` are deleted.
  - Verified `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/agents/openai.yaml`, `README.md`, and `docs/index.html` document the unified `spec` flow (`spec → plan → code → review`), `.sdd-lite/` paths, `spec/NNN-name` branches, and `spec created` legend while keeping migration/bootstrap and `per-feature` pace notes.
  - Verified `skills/sdd-lite/templates/spec.md` includes the required sections (Objective, Users and context, Scope, Acceptance criteria, Constraints, Architecture and approach, Contracts and interfaces, Data and state, Credentials/permissions/access, Open product questions, Risks, Proofs of concept, Decision brief, Technical solution, Requirements, Contracts/data/security, Acceptance/verification, Decisions and history) with a single `Status: proposed` → `approved` gate and optional `Original backlog ID` / `Legacy source` fields.
  - Verified all 8 non-Init commands (`autopilot`, `backlog`, `bug`, `code`, `plan`, `refine`, `review`, `spec`) begin with the early **Migration guard** before configuration, setup, or writes, and `bug.md` preserves the separate `.sdd-lite/bugs/NNN-name/bug.md` on `fix/NNN-name`.
- **S021-04 (Recoverable Init migration & entry guards — `T021-02`, `T021-04`, `T021-05`):**
  - Verified `skills/sdd-lite/commands/init.md` specifies `.sdd-lite-migration.json` creation before mutation, preflight collision/symlink checks, in-project symlink retargeting (`.specs/backlog.md -> features/backlog.md` to `.sdd-lite/backlog.md -> specs/backlog.md`), byte-preserving historical artifacts and backlog entries (including 020), and atomic config/backlog replacement.
  - Verified `skills/sdd-lite/scripts/deliver.py` (`guard_migration_layout()` at module import, lines 22–35) and `skills/sdd-lite/scripts/host-deliver.sh` (lines 5–8 and 41–50) reject `.sdd-lite-migration.json`, legacy-only `.specs/`, and unexplained dual roots before config loading, locks, hook sourcing, or Git operations.
- **S021-05, S021-06, S021-07 (Unattended runner, mapped replacements, projections, release drafts, v1 bootstrap — `T021-13`–`T021-21`, `T021-24`–`T021-27`, `T021-30`, `T021-31`):**
  - Verified `deliver.py` implements unified `spec` + `plan` joint drafting and independent approval, `replacement_for()` and `verify_seed()` for mapped legacy replacements, `release_slug()` and host `INTEGRATION_BRANCH` agreement in `host-deliver.sh`, `SDD_LITE_DELIVERY_SUMMARY` export, locked projection journal (`projections.json` / `projections.owner`) with suspend/resume around `run_deliver`, worktree-scoped draft parking/restoration/atomic write (`sdd-lite-release-draft/<slug>`), per-item and end-of-run host proof recording, and v1 `021` bootstrap import (`--bootstrap-import` and `bootstrap_guard()`) plus `BOOTSTRAP_PAUSE` / `INTERRUPTED` exit handling.
  - Verified all 37 tests in `.autopilot/test_delivery.py` and `python3 .autopilot/check.py` pass after the last commit (`ad0b86c`).

## Findings

None.

## Decision audit

None. All `D-NN` decisions (`D-01` through `D-34`, noting `D-32` was reused as a label in `T021-22`), `Upstream deficiency: None` entries, and skipped/orchestrator-authorized `Task review` entries in [execution.md](execution.md) are consistent with `spec.md`, `plan.md`, and `.specs/implementation.md` (`observed`/`decided` rules), and all deliverables were independently audited here.

## Conclusion

- **Status:** `complete` — no `R-NN` findings or blocking `P-NN` points remain open.
- **Audited HEAD:** `ad0b86c90cd276a98fbd06afe344c8baebb48020` (`feature/021-unify-feature-and-spec`).
- **Verified gates:** `python3 .autopilot/check.py` (`OK: 16 files, 9 commands`), `python3 .autopilot/test_delivery.py` (`Ran 37 tests in 241.304s`, `OK`), `git diff --check`, and `sh -n skills/sdd-lite/scripts/host-deliver.sh`.
- **Limits:** Remote branch publication (`origin/feature/021-unify-feature-and-spec` absent), live Docker container execution, and real host-side `release/v2.0` v1 logbook/push steps are outside this local review environment.
