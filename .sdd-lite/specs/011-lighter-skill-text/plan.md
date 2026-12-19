# PLAN — Lighter skill text

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-12 · **Status:** approved

## Delivery strategy

Start with `guidelines/workflow.md` in Wave 1 because every command loads it and relies on its cross-cutting invariants. Once `workflow.md` defines the exact reduced shared baseline, run Wave 2 in parallel across five independent, non-overlapping file groups—starting with `commands/code.md` (the largest file) alongside Feature/Spec/Plan, Review/Quality, Init/Backlog/Bug, and Refine/Autopilot/POC. Each task leaves the skill valid and passing `python3 .autopilot/check.py` with strictly fewer bytes than `origin/main` and zero lost rules. Review then performs the independent rule-by-rule audit against `origin/main` to prove no needed rule was lost.

## Tasks

- **T011-01 — Deduplicate and tighten `guidelines/workflow.md`.**
  - **Requirements:** `S011-01`, `S011-06`, `S011-07`.
  - **Precondition:** Feature, Spec, and Plan approved on `feature/011-lighter-skill-text`; `skills/sdd-lite/guidelines/workflow.md` at `origin/main` baseline (`17,916` bytes).
  - **Scope:** Edit `skills/sdd-lite/guidelines/workflow.md` so it holds only the 11 cross-cutting invariant groups listed in `S011-01` (two flows & folders; project-context/implementation boundary & multi-agent premise; immutability between stages; `Status` as sole approval state + 1-line legacy normalization; compact stage write boundaries; approval & readiness gates; 1-2 line context/scope rule; user-authorized exceptions; compact branch/publication invariant; change/credential/user-work safety & economy; unattended delivery). Remove command-specific procedures already owned by `init.md`/`backlog.md` (Optional project preferences), `code.md` (Code execution records, Code and subagents), and verbose `feature.md`/`bug.md`/`review.md` restatements. Preserve all valid relative links.
  - **Write paths:** `skills/sdd-lite/guidelines/workflow.md`.
  - **Acceptance:** given `workflow.md` at `17,916` bytes on `origin/main`, when edited per `S011-01`, then `workflow.md` is strictly smaller in bytes, contains all 11 cross-cutting invariant groups with no weakened approval/safety/immutability rule, has no broken Markdown links, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Non-behavioral documentation change; before editing, capture baseline size (`wc -c skills/sdd-lite/guidelines/workflow.md`) and list the 11 invariant groups from `S011-01`, then verify each invariant in `git diff origin/main -- skills/sdd-lite/guidelines/workflow.md` and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py`, `wc -c` byte reduction check against `17,916` B, and manual rule-checklist verification against `S011-01` recorded in `execution.md`.
  - **Dependencies:** none.

- **T011-02 — Deduplicate and tighten `commands/code.md`.**
  - **Requirements:** `S011-02`, `S011-06`, `S011-07`.
  - **Precondition:** `T011-01` is `SUCCESS` and `workflow.md` reflects the reduced shared invariants; `skills/sdd-lite/commands/code.md` at `origin/main` baseline (`18,906` bytes).
  - **Scope:** Edit `skills/sdd-lite/commands/code.md` to eliminate repetition across sections 1–8 and prose already covered in `workflow.md` and `quality.md`. Preserve every operational rule listed in `S011-02`: parameters & mandatory ask; subagent capability check, refusal, and explicit `agent=none` override; folder resolution, interrupted/`PENDING` resume-first, non-blocking upstream-deficiency `PENDING`, Plan/Bug `Status: approved`, and prerequisite code/diff/check verification; `git status --porcelain -- <declared paths>` user-work protection and `commit=no` diff separation; pre-created `PENDING` slot & worker brief; worker mode (single task, TDD/characterization, `implementation.md` check, passing implementation-only feature test deletion, declared write paths + own slot only, `D-NN` format, `<type>(<task ID>)` / `wip(<task ID>)` local commits with index-lock retry, never push, final report); blockers vs. forbidden alternatives vs. Upstream deficiency routing; task review (re-run gate, max 2 rounds, trivial-skip reason, `execution.md`-only SDD write, `docs(<task ID>): record execution`); `all` wave orchestration, blocked-dependent `PENDING` entry, slot integrity check, and run summary; sequential `all <bug>`, `corrections`, and single `R-NN`/`P-NN`; and Autopilot exceptions (single-task direct `agent=none` without task review, batched correction round max 2).
  - **Write paths:** `skills/sdd-lite/commands/code.md`.
  - **Acceptance:** given `code.md` at `18,906` bytes on `origin/main`, when edited per `S011-02`, then `code.md` is strictly smaller in bytes, preserves every operational, safety, commit, slot, wave, correction, and autopilot rule in `S011-02` (including `PENDING`/`SUCCESS` slot markers), and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Non-behavioral documentation change; before editing, capture baseline size (`wc -c skills/sdd-lite/commands/code.md`), then verify every rule in `S011-02` against `git diff origin/main -- skills/sdd-lite/commands/code.md` and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py`, `wc -c` byte reduction check against `18,906` B, and rule-checklist verification against `S011-02` recorded in `execution.md`.
  - **Dependencies:** `T011-01`.

- **T011-03 — Tighten `SKILL.md` and Feature/Spec/Plan instructions.**
  - **Requirements:** `S011-03`, `S011-06`, `S011-07`.
  - **Precondition:** `T011-01` is `SUCCESS`; target files at `origin/main` baselines (`SKILL.md` `6,136` B, `commands/feature.md` `7,321` B, `commands/spec.md` `8,236` B, `guidelines/specification.md` `5,114` B, `commands/plan.md` `4,188` B, `templates/spec.md` `6,575` B).
  - **Scope:**
    - `skills/sdd-lite/SKILL.md`: keep invocation syntax, all 10 commands in the dispatch table with valid relative links, concise flows, shared rules links, and project-context/implementation pointer; cut prose duplicating the table and Init preference details.
    - `skills/sdd-lite/commands/feature.md`: keep backlog lookup/collision/symlink/read-only rules, pinpoint-bug triage, free-ID rule, declared `origin/<branch>` fetch & branch creation, template filling, and `Status: proposed` gate; cut repetitive phrasing and legacy prose.
    - `skills/sdd-lite/commands/spec.md` and `skills/sdd-lite/guidelines/specification.md`: remove word-for-word duplication; keep the 3-step procedure, readiness gate, POC trigger, and `Status` rule in `commands/spec.md`, and keep the compact criteria catalog, matrix symbol legend (`✓`, `✗`, `⚠`, no scores/totals), and credentials field schema in `guidelines/specification.md`.
    - `skills/sdd-lite/templates/spec.md`: shorten verbose angle-bracket guidance while keeping every section heading, card field, matrix structure, and `**Status:**` header intact.
    - `skills/sdd-lite/commands/plan.md`: remove `guidelines/quality.md` from the top-level mandatory read list (keep only a brief link/reference for task Gate checks); preserve Spec approval/autopilot joint-draft & readiness checks, no-POC-code rule, small-task slicing, write paths, wave audit, nested-bullet task format, and `Status` rule.
  - **Write paths:** `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/commands/feature.md`, `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/guidelines/specification.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/templates/spec.md`.
  - **Acceptance:** given the 6 files at their `origin/main` baselines, when edited per `S011-03`, then every edited file is strictly smaller in bytes, `commands/plan.md` no longer mandates reading `guidelines/quality.md` up front, `templates/spec.md` retains `**Status:**` and all required sections, `SKILL.md` documents all 10 commands, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Non-behavioral documentation change; capture baseline `wc -c` for all 6 files before editing, then verify all `S011-03` rules, `templates/spec.md` `**Status:**` header, and `git diff origin/main` plus `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py`, per-file `wc -c` reduction check, and rule-checklist verification against `S011-03` recorded in `execution.md`.
  - **Dependencies:** `T011-01`.

- **T011-04 — Deduplicate and tighten Review and Quality instructions.**
  - **Requirements:** `S011-04`, `S011-06`, `S011-07`.
  - **Precondition:** `T011-01` is `SUCCESS`; target files at `origin/main` baselines (`commands/review.md` `8,388` B, `guidelines/review.md` `4,329` B, `guidelines/quality.md` `6,049` B).
  - **Scope:**
    - `skills/sdd-lite/commands/review.md` and `skills/sdd-lite/guidelines/review.md`: eliminate word-for-word duplication; keep the 4-step audit procedure (baseline/git/diff/convention/test-retention/decision-audit, evidence gathering, `review.md` conclusion & `complete`/`corrections pending` status rule, optional `pr.md` safe-write procedure) in `commands/review.md`, and keep concise audit principles, `P-NN` blocking vs. non-blocking criteria (including POC branch non-reuse), and PR draft evidence invariants in `guidelines/review.md`.
    - `skills/sdd-lite/guidelines/quality.md`: merge overlapping top prose, "During implementation", and "Stage gates" while preserving TDD red/green, characterization, leftover-test deletion rule, Code/First Review/Later Reviews gate distinctions, task review re-run, no weakening/skipping gates, risk evidence table, and check-recording rules.
  - **Write paths:** `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/guidelines/review.md`, `skills/sdd-lite/guidelines/quality.md`.
  - **Acceptance:** given the 3 files at their `origin/main` baselines, when edited per `S011-04`, then every edited file is strictly smaller in bytes, preserves all audit, `P-NN`, POC non-reuse, test-retention, `pr.md` safe-write, and stage-gate rules, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Non-behavioral documentation change; capture baseline `wc -c` for all 3 files before editing, then verify all `S011-04` rules against `git diff origin/main` and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py`, per-file `wc -c` reduction check, and rule-checklist verification against `S011-04` recorded in `execution.md`.
  - **Dependencies:** `T011-01`.

- **T011-05 — Tighten Init, Backlog, and Bug instructions.**
  - **Requirements:** `S011-05`, `S011-06`, `S011-07`.
  - **Precondition:** `T011-01` is `SUCCESS`; target files at `origin/main` baselines (`commands/init.md` `10,562` B, `commands/backlog.md` `3,590` B, `commands/bug.md` `5,804` B).
  - **Scope:**
    - `skills/sdd-lite/commands/init.md`: tighten repetitive prose across modes and section 3 while preserving interview/analysis/refresh modes, independent backlog & PR preference precedence, immediate checkpoint persistence (`unresolved` vs. `disabled`), symlink/in-project path checks, preserving existing files/manual entries, and no `pr.md` creation.
    - `skills/sdd-lite/commands/backlog.md`: tighten prose while preserving source validation, `Decisions` vs. `Proposals` vs. `Open`, disabled-preference stop, symlink & target-collision checks, lowest unused `001`–`999` IDs, item schema, and backlog-before-context write order.
    - `skills/sdd-lite/commands/bug.md`: tighten prose while preserving 4-criterion pinpoint triage, minimal root-cause diagnosis, declared `origin/<branch>` fetch & `fix/NNN-name` creation, `bug.md` task contract, Bug readiness gate (`Open decisions: None`, credentials named without values), and `Status: open` gate.
  - **Write paths:** `skills/sdd-lite/commands/init.md`, `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/commands/bug.md`.
  - **Acceptance:** given the 3 files at their `origin/main` baselines, when edited per `S011-05`, then every edited file is strictly smaller in bytes, preserves all preference, symlink, ID, triage, branch, and readiness rules, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Non-behavioral documentation change; capture baseline `wc -c` for all 3 files before editing, then verify all `S011-05` rules against `git diff origin/main` and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py`, per-file `wc -c` reduction check, and rule-checklist verification against `S011-05` recorded in `execution.md`.
  - **Dependencies:** `T011-01`.

- **T011-06 — Tighten Refine, Autopilot, and POC instructions.**
  - **Requirements:** `S011-05`, `S011-06`, `S011-07`.
  - **Precondition:** `T011-01` is `SUCCESS`; target files at `origin/main` baselines (`commands/refine.md` `8,309` B, `commands/autopilot.md` `4,514` B, `guidelines/poc.md` `6,261` B).
  - **Scope:**
    - `skills/sdd-lite/commands/refine.md`: tighten prose while preserving backlog selection, Docker/Compose check, item settlement & bounded POC, complete Compose YAML recipe & secret/git masking & history check, quality gate check, CLI subscription logins, API-key stripping, disposable-clone probes, exact proven CLI invocation flags & persistence check, `Autopilot delivery`, model table research & format, `Depends on`, and Definition of Ready.
    - `skills/sdd-lite/commands/autopilot.md`: tighten prose while preserving selection, `autopilot.json` schema & optional fields, host fetch + `--check` + `exec -d` + logbook tail, loop summary, finish (`git fetch origin`, `local` vs. one-PR-per-run `pr`, never merge, `delivered` timing), private bare-repo CAS safety, dirty-resume rules, and network measurement note.
    - `skills/sdd-lite/guidelines/poc.md`: tighten prose and condense the Sources section to brief citations while preserving analysis-first rule, falsifiable hypothesis & pre-set criteria, cost-benefit analysis & user authorization, trivial execution on `poc/NNN-POC-NN-slug`, no secrets/user data, local commit preservation, strict non-reuse in Plan/Code, cleanup, and record rules.
  - **Write paths:** `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/guidelines/poc.md`.
  - **Acceptance:** given the 3 files at their `origin/main` baselines, when edited per `S011-05`, then every edited file is strictly smaller in bytes, preserves the Compose YAML recipe, CLI invocation flags, `autopilot.json` schema, security/isolation rules, and POC non-reuse rules, and `python3 .autopilot/check.py` exits 0.
  - **TDD/characterization:** Non-behavioral documentation change; capture baseline `wc -c` for all 3 files before editing, then verify all `S011-05` rules against `git diff origin/main` and run `python3 .autopilot/check.py`.
  - **Gate:** `python3 .autopilot/check.py`, per-file `wc -c` reduction check, and rule-checklist verification against `S011-05` recorded in `execution.md`.
  - **Dependencies:** `T011-01`.

## Execution waves

- **Wave 1:** `T011-01`.
- **Wave 2:** `T011-02`, `T011-03`, `T011-04`, `T011-05`, `T011-06`.

## Risks and final verification

- **Accidental rule loss across cross-referenced files:** Because `T011-01` removes command-specific details from `workflow.md` and Wave 2 trims command and guideline files in parallel, a rule could accidentally be dropped from both sides. Mitigation: Wave 2 runs only after `T011-01` completes, and during Review an **independent model that did not make the cuts** performs a rule-by-rule audit of `git diff origin/main -- skills/sdd-lite/` against the 10 invariant groups and every active rule in `origin/main`, filing blocking `R-NN` findings for any lost rule and verifying restoration before marking Review `complete`.
- **Parser & gate compatibility:** In final verification, run `python3 .autopilot/check.py`, compute before/after `wc -c` totals per file and per stage (`code`, `feature+spec+plan`, `review`), and confirm all `deliver.py` markers (`**Status:**`, `- **Status:** SUCCESS`, `## Findings`) remain intact.
