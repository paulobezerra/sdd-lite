# SPEC — Lighter skill text

**ID:** 011-lighter-skill-text · **Status:** approved · **Date:** 2026-12-12

## Problem, baseline, and goal

Every manual and `autopilot` session reads SDD Lite's Markdown instructions before starting project work. Measured on `origin/main` (`fc483a6`), the 27 Markdown files under `skills/sdd-lite/` total **148,416 bytes (1,176 lines)**:

| File | Bytes | Lines | Loaded by |
|---|---:|---:|---|
| `skills/sdd-lite/commands/code.md` | 18,906 | 91 | `code` |
| `skills/sdd-lite/guidelines/workflow.md` | 17,916 | 71 | **Every command** |
| `skills/sdd-lite/commands/init.md` | 10,562 | 61 | `init` |
| `skills/sdd-lite/commands/review.md` | 8,388 | 29 | `review` |
| `skills/sdd-lite/commands/refine.md` | 8,309 | 79 | `refine` |
| `skills/sdd-lite/commands/spec.md` | 8,236 | 24 | `spec` |
| `skills/sdd-lite/commands/feature.md` | 7,321 | 26 | `feature` |
| `skills/sdd-lite/templates/spec.md` | 6,575 | 95 | `spec` |
| `skills/sdd-lite/guidelines/poc.md` | 6,261 | 66 | `spec` (only on POC) |
| `skills/sdd-lite/SKILL.md` | 6,136 | 52 | **Every command** |
| `skills/sdd-lite/guidelines/quality.md` | 6,049 | 33 | `code`, `bug`, `review`, `plan` |
| `skills/sdd-lite/commands/bug.md` | 5,804 | 33 | `bug` |
| `skills/sdd-lite/guidelines/specification.md` | 5,114 | 24 | `spec` |
| `skills/sdd-lite/commands/autopilot.md` | 4,514 | 44 | `autopilot` |
| `skills/sdd-lite/guidelines/review.md` | 4,329 | 31 | `review` |
| `skills/sdd-lite/commands/plan.md` | 4,188 | 21 | `plan` |
| `skills/sdd-lite/commands/backlog.md` | 3,590 | 43 | `backlog` |
| Other 10 templates (`templates/*.md`) | 16,628 | 356 | Their respective commands |

Measured per-stage loaded skill totals (excluding project artifacts):
- **`code`:** `SKILL.md` + `workflow.md` + `code.md` + `quality.md` + `templates/execution.md` = **51,024 bytes** (`workflow.md` + `code.md` alone = **36,822 bytes**).
- **`feature` + `spec` + `plan` (joint autopilot session):** `SKILL.md` + `workflow.md` + `feature.md` + `spec.md` + `specification.md` + `plan.md` + `quality.md` + 3 templates (`feature.md`, `spec.md`, `plan.md`) = **64,199 bytes**.
- **`review`:** `SKILL.md` + `workflow.md` + `review.md` + `guidelines/review.md` + `quality.md` + `templates/review.md` + `templates/pr.md` = **45,723 bytes**.

**Goal:** Cut cross-file duplication, intra-file repetition, rare/legacy verbosity, and non-behavioral prose across `skills/sdd-lite/`—starting with `workflow.md` and `code.md`—and remove unnecessary guideline loads so every stage loads only the text it needs, without losing any required workflow rule, approval gate, or safety protection.

## Scope and constraints

- **Included:**
  - Single-source-of-truth deduplication and tightening of `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/SKILL.md`, all other `skills/sdd-lite/commands/*.md`, `skills/sdd-lite/guidelines/{specification,review,quality,poc}.md`, and `skills/sdd-lite/templates/spec.md`.
  - Trimming unnecessary read directives (specifically removing `quality.md` from `commands/plan.md`'s mandatory read list).
  - Recording before/after byte counts and verifying zero rule loss through an independent rule-by-rule audit in Review.
- **Out of scope:**
  - Changing command names, workflow flows, stage gates, approval semantics, or artifact status markers.
  - Editing `skills/sdd-lite/scripts/deliver.py`, `.autopilot/check.py`, `README.md`, `docs/index.html`, `agents/openai.yaml`, or the other 10 lean templates (`backlog`, `bug`, `execution`, `feature`, `implementation`, `plan`, `poc`, `pr`, `project-context`, `review`).
  - Executing the link-shortener validation run.
- **Constraints:**
  - `.specs/implementation.md` (`observed`): keep invocation routing in `SKILL.md`, command procedures in `commands/`, common rules in `guidelines/`, and output structure in `templates/`; keep the workflow usable through repository files alone.
  - `.autopilot/check.py`: all relative Markdown links in `README.md` and `skills/sdd-lite/**/*.md` (excluding `templates/`) must resolve, and all 10 command stems in `skills/sdd-lite/commands/*.md` must remain documented in `SKILL.md`, `README.md`, and `docs/index.html`.
  - `skills/sdd-lite/scripts/deliver.py`: parses `**Status:**` in `feature.md`/`spec.md`/`plan.md`/`review.md`, `- **Status:** SUCCESS` in `execution.md`, and `## Findings` in `review.md`; none of these artifact markers or template headings may break.
  - **Size target constraint (from backlog item 011):** do not set a size target unless published studies show it works. Published empirical research on coding-agent instruction files (e.g., *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?*, arXiv) confirms that verbose, redundant, or generic instruction files increase token cost (~19–20%+) and hurt task success through attention dilution, whereas concise, actionable, non-obvious rules help; however, published studies establish **no universal fixed byte, line, or token target**. Therefore, **no arbitrary size target is set**; cuts are governed by strict content rules and verified by actual byte reduction plus rule-by-rule equivalence.

## Decision brief

**Verified baseline:** Direct inspection of `skills/sdd-lite/` shows four major sources of bloat:
1. `guidelines/workflow.md` (17,916 B, loaded on every command) duplicates command-specific procedures already owned by `init.md`/`backlog.md` (Optional project preferences, ~2.1 KB), `code.md` (Code execution records + Code and subagents, ~3.0 KB), `feature.md`/`bug.md`/`review.md` (Feature and bug branches; publication before Review, ~1.6 KB), and `spec.md`/`bug.md` (readiness gates and legacy normalization prose, ~2.6 KB).
2. `commands/spec.md` (8,236 B) and `guidelines/specification.md` (5,114 B) duplicate the Decision Brief, Option Cards, Viability Matrix, and Readiness Gate rules nearly word for word, and `templates/spec.md` (6,575 B) repeats the same prose inside angle-bracket instructions.
3. `commands/review.md` (8,388 B) and `guidelines/review.md` (4,329 B) duplicate Audit Principles, Decision Audit, and Optional Feature PR Draft rules nearly word for word.
4. `commands/code.md` (18,906 B) repeats `agent=none`, `PENDING`/`SUCCESS`, commit rules, upstream deficiency routing, and `execution.md` immutability across sections 1–8, and `commands/plan.md` requires reading `guidelines/quality.md` (6,049 B) even though `plan.md` only names task gates.

**Feature decision drivers:**
- **Hard constraints:** preserve all existing behavior, approvals, stage gates, user-work protection, and credential protection; keep existing repository file layout (`SKILL.md`, `commands/`, `guidelines/`, `templates/`); pass `python3 .autopilot/check.py` and stay compatible with `deliver.py`; no arbitrary size target; prove no rule was lost via an independent rule-by-rule review.
- **Priorities:** start with `workflow.md` and `code.md`; minimize per-stage loaded bytes by ensuring each rule has a single authoritative home and each command loads only what it needs.

**Recommendation:** Proceed with the only viable solution: **in-place single-source-of-truth deduplication and tightening across the existing `skills/sdd-lite/` files**, keeping all file paths, command names, and template schemas intact.

Why relevant alternatives fail hard constraints:
- **Deleting or merging guideline files into commands** violates `.specs/implementation.md` ("common rules in `guidelines/`") and risks breaking external links or `README.md` references.
- **Adding a prompt compiler or dynamic loader script** violates `.specs/project-context.md` (no runtime/toolchain) and `.specs/implementation.md` ("Keep the workflow usable through repository files alone").
- **Trimming only `workflow.md` and `code.md`** fails the Feature outcome ("each command loads only the text it needs, and every stage starts faster and spends fewer tokens") because `spec`, `plan`, `review`, `init`, `feature`, `bug`, `refine`, `autopilot`, and `SKILL.md` carry the same duplication pattern.

**Decision requested:** None — proceed with the only viable solution.

## Technical solution

**Technical decision:** 2026-12-12 — In-place single-source-of-truth deduplication and tightening across the existing `skills/sdd-lite/` files, with no arbitrary size target.

- **Approach:** Keep all 10 command files, 5 guideline files, `SKILL.md`, and 11 templates at their existing paths. Establish one authoritative file for every rule so no command or guideline repeats another file's procedure. Cut internal repetition, verbose legacy-migration paragraphs (keeping only minimal backward-compatibility clauses where active), and generic filler prose that does not change agent behavior. Remove `quality.md` from `plan.md`'s mandatory read list.
- **Affected components:** `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/{workflow,specification,review,quality,poc}.md`, `skills/sdd-lite/commands/{code,feature,spec,plan,review,init,backlog,bug,refine,autopilot}.md`, `skills/sdd-lite/templates/spec.md`.
- **Estimated code impact:** moderate (text-only edits across 17 Markdown files; zero runtime code changes).
- **Reason for the decision:** Preserves 100% compatibility with `.specs/implementation.md`, `.autopilot/check.py`, `deliver.py`, and external links while eliminating the root cause of token bloat (cross-file and intra-file duplication).

## Open product questions

None.

## Credentials, permissions, and access

None.

## Proofs of concept

None.

## Requirements

- **S011-01 — Deduplicate and tighten `skills/sdd-lite/guidelines/workflow.md`.**
  - **Keep only cross-cutting invariants shared across commands:**
    1. Two flows (`Feature → Spec → Plan → Code → Review`; `Bug → Code → Review`) and artifact folder layout (`.specs/features/NNN-name/`, `.specs/bugs/NNN-name/`, optional `pocs/`, optional `pr.md` owned by feature Review).
    2. Project knowledge boundary (`.specs/project-context.md` read by all commands; `.specs/implementation.md` also read by `spec`, `code`, `bug`, `review`; `assumption` rules not enforced; project-agnostic skill; multi-agent premise).
    3. Immutability between stages (later stages never edit earlier artifacts; divergences recorded in current artifact and take effect only when approved).
    4. `Status` as sole approval state (`proposed`/`open`/`decision pending` → `approved` only on explicit user approval; no approval prose/logs; silence, choices, or next-command requests are not approval; 1-line legacy normalization rule: normalize unambiguous explicit legacy approval fields to `Status: approved` and remove the obsolete field at stage entry without contract edits).
    5. Stage write boundaries (compact table/list mapping each command to its permitted write targets).
    6. Approval gates (previous artifact `Status: approved` required before Spec, Plan, and first Code task; Spec and Bug readiness blockers; Code tasks follow Plan order/dependencies and do not require per-task approval).
    7. Context and scope rule (1-2 concise lines: never inspect, warn, or block on conversation context cleanliness; execute only requested scope; completing one task does not authorize the rest).
    8. User-authorized exceptions (explain rule, quality purpose, and concrete risk; if user insists, proceed within authorized scope, note exception, never invent validation/tests/gates; never waive destructive-op or external restrictions).
    9. Branch & publication invariant (compact 2-3 lines: Feature/Bug create local `feature/NNN-name` or `fix/NNN-name` from refreshed `origin/<declared-branch>` without inferring from current checkout or basing on stale ref if unreachable; Review inspects branch/diff/remote without committing or pushing).
    10. Change policy & safety (never commit, push, publish, deploy, send messages, or run destructive ops without explicit request, except Code's local task commits unless `commit=no`, never pushed, never sweeping pre-existing user changes; never add credentials, real `.env`, tokens, sensitive logs, or dumps; check need/compatibility before adding dependencies; no unauthorized subagents/loops; economy rule).
    11. Unattended delivery (`autopilot` joint draft passes proposed Feature/Spec to next drafting stage with Spec readiness gate still active; separate read-only approver on a different model approves all three together; Review owns re-audits and at most two batched correction rounds; manual commands keep normal gates).
  - **Remove from `workflow.md` (already owned by their command files):** full `Optional project preferences` interview/resolution prose (owned by `init.md` and `backlog.md`), full `Code execution records` and `Code and subagents` procedures (owned by `code.md`), and verbose restatements of `feature.md`/`bug.md`/`review.md` branch and PR procedures.
  - Affected consumers: all 10 commands.

- **S011-02 — Deduplicate and tighten `skills/sdd-lite/commands/code.md`.**
  - Eliminate repetition across sections 1–8 and text already stated in `workflow.md`/`quality.md` while preserving every operational rule:
    - Parameters (`<task ID>`, `all [target]`, `corrections <target>`, single `R-NN`/`P-NN`, `agent=<name>`, `agent=none`, `reviewer=<name>`, `commit=no`) and mandatory pre-write ask when scope or agent is missing/ambiguous.
    - Subagent capability check, refusal when unavailable or unknown (writing nothing), and explicit `agent=none` override (warning about lost parallelism/growing context, recording `Agent: none (orchestrator, user-authorized)`, never silent fallback).
    - Folder resolution, interrupted/`PENDING` resume-first rule, non-blocking `PENDING` upstream-deficiency rule, Plan/Bug `Status: approved` check before first Code task, prerequisite verification against code/diff/checks (not status alone).
    - Declared write paths check (`git status --porcelain -- <declared paths>` before commits; stop and ask on pre-existing user changes; with `commit=no`, inspect diff and separate pre-existing changes).
    - Pre-created `PENDING` slot in `execution.md` (with `Limits: Interrupted` marker, `Agent`, `Commit: none`, `Decisions: None`, `Task review: pending`, `Upstream deficiency: None`) and worker brief contents.
    - Worker mode: single task only; TDD red/green & characterization; follow `.specs/implementation.md` (conflict → Upstream deficiency); remove passing implementation-only feature tests before completion and record deletions; write only declared write paths + own slot; `D-NN` decision format; local commits (`<type>(<task ID>): <summary>`, `wip(<task ID>): …` when `PENDING`, retry on git index lock, never push); final report mirroring slot.
    - Blockers vs. forbidden alternatives (no illicit means, no weakening/skipping tests or gates, no unapproved credentials/destructive ops) vs. Upstream deficiency routing (Spec for feature, `bug.md` for bug).
    - Task review (orchestrator or `reviewer=`, re-run task gate, verify commit/diff matches declared write paths, max 2 correction rounds, skip allowed only for trivial/repetitive tasks with recorded reason), `execution.md`-only SDD artifact write rule, `docs(<task ID>): record execution` commit, matching final response status.
    - `all` run: wave execution (concurrent within wave, next wave only after all tasks reach `SUCCESS`/`PENDING`, blocked dependents get `Agent: none (not delegated)` `PENDING` entry), slot integrity check after wave, wave `execution.md` commit, orchestrator-only run summary, interruption recovery.
    - Bug runs (`all <bug>`) and Review corrections (`corrections <target>`, single `R-NN`/`P-NN`): sequential execution, upstream-routed `P-NN` excluded and listed in summary, contract/write-path derivation, `fix(R-NN)`/`fix(P-NN)` commits, `Kind: bug task` / `Review correction`.
    - Autopilot exceptions: single approved Plan task runs directly with `agent=none` and `Task review: skipped (independent Review follows)`; multi-task runs use workers or sequential `agent=none` when CLI lacks delegation; correction round batches all findings into one slot/worker/check/commit/entry, max 2 rounds.
  - Affected consumers: `code`, `autopilot`.

- **S011-03 — Deduplicate and tighten `SKILL.md` and Feature/Spec/Plan files (`commands/feature.md`, `commands/spec.md`, `guidelines/specification.md`, `commands/plan.md`, `templates/spec.md`).**
  - `SKILL.md`: keep exact invocation syntax, 10-command dispatch table (with valid relative links and artifact paths), concise flow list, shared rules links, and project-context/implementation pointer; remove prose that repeats the table or Init preference rules.
  - `commands/feature.md`: keep backlog lookup (exact ID / unique 3-digit match, collision/ambiguity stop before writes, symlink-safe in-project path, read-only backlog preservation, relative citation), pinpoint-bug triage, free-ID assignment, declared `origin/<branch>` fetch & branch creation, template filling, and `Status: proposed` gate; cut repetitive phrasing and redundant legacy prose.
  - `commands/spec.md` + `guidelines/specification.md`: remove word-for-word duplication. `commands/spec.md` owns the 3-step procedure (baseline & `Status: approved` / autopilot joint-draft check, technical decision & decision brief workflow, POC trigger, contract writing, readiness gate, `Status` rule); `guidelines/specification.md` owns the compact reference criteria catalog, viability matrix symbol rules (`✓`, `✗`, `⚠`, legend, no scores/totals), and credentials field schema (`what`, `purpose`, `scope/permission`, `provider`, `how Code receives it`, `verified`, no secret values).
  - `templates/spec.md`: shorten verbose angle-bracket guidance while preserving every section heading, field name, card field, matrix structure, and `**Status:**` header.
  - `commands/plan.md`: remove `guidelines/quality.md` from its mandatory top-level read list (keep only a concise reference when defining task Gate checks); preserve Spec `Status: approved` / autopilot joint-draft & readiness-gate checks, no-POC-code rule, small-task slicing (medium model, one session, all decisions closed), write paths, non-overlapping wave audit, exact nested-bullet task format, and `Status` rule.
  - Affected consumers: `feature`, `spec`, `plan`, `autopilot`, `.autopilot/check.py`.

- **S011-04 — Deduplicate and tighten Review and Quality files (`commands/review.md`, `guidelines/review.md`, `guidelines/quality.md`).**
  - `commands/review.md` + `guidelines/review.md`: remove word-for-word duplication. `commands/review.md` owns the 4-step procedure (baseline/git/diff/convention/test-retention/decision-audit, evidence gathering, `review.md` conclusion & `complete`/`corrections pending` status rule, optional `pr.md` safe-write procedure); `guidelines/review.md` owns the compact audit principles, `P-NN` blocking vs. non-blocking classification criteria (including POC branch non-reuse check), and PR draft evidence invariants.
  - `guidelines/quality.md`: merge overlapping top paragraphs, "During implementation", and "Stage gates" into one concise structure preserving TDD red/green, characterization, leftover-test deletion rule (passing implementation-only feature tests only; preserve failing/pre-existing; log deletions), stage gate rules (Code vs. First Review vs. Later Reviews; task review re-run; no weakening/skipping gates), risk evidence table, and check-recording rules.
  - Affected consumers: `review`, `code`, `bug`, `autopilot`.

- **S011-05 — Tighten remaining commands and POC guideline (`commands/init.md`, `commands/backlog.md`, `commands/bug.md`, `commands/refine.md`, `commands/autopilot.md`, `guidelines/poc.md`).**
  - `commands/init.md`: keep 3 modes (interview, analysis, refresh), independent backlog & PR draft preference precedence, immediate checkpoint persistence (`unresolved` vs. `disabled`), symlink/in-project path verification, preserving existing files/manual entries, no `pr.md` creation; tighten repetitive prose.
  - `commands/backlog.md`: keep source validation, `Decisions` vs. `Proposals` vs. `Open`, disabled-preference stop, symlink & target-collision checks, lowest unused `001`–`999` ID assignment, item format, write-backlog-before-context order; tighten prose.
  - `commands/bug.md`: keep 4-criterion pinpoint triage, minimal diagnosis with root-cause evidence, `origin/<branch>` fetch & `fix/NNN-name` branch creation, `bug.md` template & `BNNN-01` task contract, Bug readiness gate (`Open decisions: None`, credentials named without values), `Status: open` gate; tighten prose.
  - `commands/refine.md`: keep backlog selection, Docker/Compose check, item settlement & bounded POC, complete Compose recipe & secret masking (`.env.local`, `.git/hooks:ro`, `.git/config:ro`, history check), quality gate check, CLI subscription logins & API-key stripping & disposable-clone probes & persistence check, `Autopilot delivery` (`pr`/`local`), model table research & format, `Depends on` & Definition of Ready; tighten prose without altering the YAML recipe or proven CLI commands.
  - `commands/autopilot.md`: keep selection, `autopilot.json` schema & fields, host fetch + `--check` + detached `exec -d` + logbook tail, script loop summary, finish (`git fetch origin`, `local` vs. `pr` one-PR-per-run, never merge, mark `delivered` only at delivery level), private bare-repo CAS safety, resume/dirty-tree rules, and network activity note; tighten prose.
  - `guidelines/poc.md`: keep analysis-first rule, falsifiable hypothesis & pre-set criteria, cost-benefit analysis & user authorization, trivial/throwaway execution on `poc/NNN-POC-NN-slug` worktree/branch, no secrets/user data, local commit preservation, strict non-reuse in Plan/Code, cleanup & record rules; condense academic background/Sources list to brief citations.
  - Affected consumers: `init`, `backlog`, `bug`, `refine`, `autopilot`, `spec` (POC).

- **S011-06 — Preserve repository compatibility, links, and quality gate.**
  - All 10 files in `skills/sdd-lite/commands/` keep their filenames and remain documented in `SKILL.md`, `README.md`, and `docs/index.html`.
  - Every relative Markdown link in `skills/sdd-lite/**/*.md` and `README.md` resolves (`python3 .autopilot/check.py` exits 0).
  - All artifact status and section markers parsed by `skills/sdd-lite/scripts/deliver.py` (`**Status:**`, `- **Status:** SUCCESS`, `## Findings`) remain intact across templates and instructions.
  - Affected consumers: `.autopilot/check.py`, `skills/sdd-lite/scripts/deliver.py`, all commands.

- **S011-07 — Measurable reduction and independent rule-by-rule verification.**
  - Every modified file in `skills/sdd-lite/` is strictly smaller in bytes than its `origin/main` baseline (no fixed size target).
  - Code records before/after byte counts per edited file in `execution.md`.
  - During Review, an independent model that did not make the cuts compares the full diff (`git diff origin/main -- skills/sdd-lite/`) against the original text **rule by rule** across every modified file, verifies all 10 invariant groups (approvals/Status, immutability/write boundaries, Spec/Bug readiness gates, user-work protection, credential/secret protection, `origin/<branch>` rules, Code worker/slot/commit/deficiency/wave/autopilot rules, test retention, `P-NN`/POC audit & `pr.md` gate, compatibility/links), reports any accidentally dropped rule as a blocking `R-NN` finding, and verifies its restoration before marking Review `complete`.
  - Affected consumers: `code`, `review`, `autopilot`.

## Contracts, data, and security

- **Quality gate contract:** `python3 .autopilot/check.py` must exit 0 with `OK: 17 files, 10 commands` (or exact matching file/command count if unchanged).
- **Autopilot parser contract (`skills/sdd-lite/scripts/deliver.py`):**
  - Feature, Spec, Plan, Review headers keep `**Status:** <value>` in English (`proposed`, `approved`, `complete`, `corrections pending`, `open`, `decision pending`).
  - Execution entries keep `- **Status:** SUCCESS` / `PENDING`.
  - Review template keeps `## Findings`.
- **Security & user-work invariants:** No cut may weaken credential protection (`.env.local` masking, API key stripping, no secrets in repo/artifacts/logs), user-work protection (`git status --porcelain` check before Code commits, no sweeping pre-existing changes, no unrequested commits/pushes/deploys/destructive ops, symlink/in-project path checks in Init/Backlog/Feature), or approval/readiness gates.

## Acceptance and verification criteria

- **Success (reduction & single-source-of-truth):** given the `origin/main` baseline (`148,416` bytes total; `workflow.md` `17,916` B; `code.md` `18,906` B), when all tasks complete, then every edited file is strictly smaller in bytes than its baseline, `commands/plan.md` no longer mandates reading `guidelines/quality.md`, and no rule is duplicated across `workflow.md` and command procedures or between `spec.md`/`specification.md` and `review.md`/`guidelines/review.md`. Verification: `wc -c` comparison against `origin/main` and diff inspection.
- **Success (rule preservation):** given the complete `git diff origin/main -- skills/sdd-lite/`, when an independent Review model compares every edited file rule by rule against `origin/main`, then all 10 invariant groups and every active operational rule are preserved (or any accidental loss is flagged and corrected before Review completes). Verification: rule-by-rule audit recorded in `review.md`.
- **Failure/boundary (broken links or dropped command docs):** given any edited Markdown link or `SKILL.md` table change, when `python3 .autopilot/check.py` runs, then it exits 0 with zero broken links and all 10 commands verified. Verification: run `python3 .autopilot/check.py` after each task and in Review.
- **Integration/compatibility (`deliver.py` & templates):** given the edited templates and instructions, when checked against `skills/sdd-lite/scripts/deliver.py` regexes (`\*\*Status:\*\*`, `- \*\*Status:\*\* *`?SUCCESS`?`, `## Findings`) and `.specs/implementation.md` directory boundaries, then all patterns and boundaries remain intact. Verification: targeted `grep`/diff inspection in Code and Review.

**Applicable gate:** `python3 .autopilot/check.py` after each task and in Review, plus manual consistency, byte-count comparison (`wc -c`), and independent rule-by-rule diff review against `origin/main` (per `.specs/project-context.md` and `.specs/implementation.md`).

## Decisions and history

- 2026-12-12 — Decided in-place single-source-of-truth deduplication across `skills/sdd-lite/` with no arbitrary size target (published studies confirm bloat hurts agent performance and token cost but define no universal fixed target; backlog item 011). Independent rule-by-rule verification is fulfilled by Review's separate model comparing the diff against `origin/main` and correcting any accidental loss.
