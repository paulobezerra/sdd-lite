# REVIEW — Project goal and four values in README, docs page, and skill entry point

**Source:** [feature.md](feature.md) · [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-21 · **Status:** complete

## Baseline and limits

- **Branch and commits examined:** `feature/000-goal-and-values` at `HEAD` `5f5b4f7`, 5 commits ahead of `origin/main` (`eb49e0e`):
  - `a35c567` — `docs(T000-02): frame SKILL.md with canonical goal and values` (`skills/sdd-lite/SKILL.md`, +12/-0)
  - `7ee5e10` — `docs(T000-01): frame README opening with canonical goal and values` (`README.md` +10/-0; also included pre-staged `sdd-lite-backlog-de-melhorias.md` +191/-0 — see `R-01`, resolved by explicit user authorization)
  - `44cd661` — `docs(T000-03): mirror canonical goal and values in docs page` (`docs/index.html`, +13/-1)
  - `3add33f` — `docs(T000-01, T000-02, T000-03): record execution` (`.specs/features/000-goal-and-values/execution.md`, +58/-0)
  - `5f5b4f7` — `docs(000): commit feature, spec, and plan artifacts` (`.specs/features/000-goal-and-values/{feature.md,spec.md,plan.md}`, +237/-0; committed on explicit user request)
- **Working tree state (`git status --short`):** Only `.specs/features/000-goal-and-values/review.md` is untracked (`??`); no modified tracked files.
- **Remote / publication state:** Not verified. `git ls-remote --heads origin feature/000-goal-and-values` failed in this environment (`Bad owner or permissions on /etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf` / `fatal: Could not read from remote repository`). Publication is unproven (audit limit; Review does not push).
- **POC branches:** `git branch --list 'poc/*'` returned empty (no POC branches exist).
- **Execution entries checked:** `T000-01` (`7ee5e10`), `T000-02` (`a35c567`), and `T000-03` (`44cd661`) in [execution.md](execution.md) (all marked `SUCCESS` on attempt 1) were independently compared against approved criteria, `git show --stat`, `git diff origin/main..HEAD`, and independent verification scripts.
- **Checks run (2026-12-21):**
  - *First audit (local Linux environment):* `git status --short`, `git branch -vv`, `git branch --list 'poc/*'`, `git log --oneline -n 15`, `git diff --stat origin/main..HEAD`, `git show --stat a35c567 7ee5e10 44cd661 3add33f`, `git diff origin/main..HEAD -- README.md skills/sdd-lite/SKILL.md docs/index.html` — **PASS** for content parity and placement; `R-01` opened for `sdd-lite-backlog-de-melhorias.md` in `7ee5e10` (now resolved by explicit user authorization).
  - *First audit (local Linux environment):* Independent Python documentation gate script (exact canonical wording parity across `spec.md`, `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html`; `README.md` placement & relative links; `SKILL.md` YAML frontmatter, `+12/-0` conciseness target `<= 12`, and 14 relative links; `docs/index.html` `html.parser` tag balance, `<nav>` anchor resolution, section order, heading hierarchy, zero external assets, `#theme`/`#copy` script preservation) — **PASS** (all checks passed, 0 errors; no target files changed since this run).
  - *Re-audit (user-reported headless browser check, 2026-12-21):* Visual inspection of `docs/index.html` in a headless browser across light and dark themes and desktop and mobile viewports confirmed the `#values` section renders OK; a pre-existing mobile `<nav>` overflow at 400 px width was noted as an out-of-scope open point (to be tracked as a separate bug).
- **Checks not run / environment limits:**
  - No automated test runner, linter, formatter, or CI workflow exists in this repository (`.specs/project-context.md`, `.specs/implementation.md`).
  - Remote branch publication could not be checked due to SSH/network restriction in the execution environment.
- **Optional feature PR draft:** Not created. `.specs/project-context.md` does not have an enabled `Feature PR drafts` preference saved.

## Verified requirements

- **S000-01 — README opening framing (`T000-01`):**
  - **Execution claim:** `SUCCESS` (`7ee5e10`), `README.md` +10/-0 before `## Install`, 0 deletions from `## Install` onward.
  - **Independent evidence:** Direct inspection of [README.md](../../../README.md#L1-L15), `git diff origin/main..HEAD -- README.md`, and Python parity check confirm 6/6 exact canonical strings (Goal, Economical, Agile, Efficient, Effective, Decision rule) appear immediately after `# SDD Lite` and before `## Install`; all existing sections from `## Install` onward and `./LICENSE` link remain intact.
  - **Pending work:** None (`R-01` resolved by explicit user authorization).
- **S000-02 — Skill entry point framing (`T000-02`):**
  - **Execution claim:** `SUCCESS` (`a35c567`), `skills/sdd-lite/SKILL.md` +12/-0, frontmatter and 14 relative links intact.
  - **Independent evidence:** Direct inspection of [SKILL.md](../../../skills/sdd-lite/SKILL.md#L1-L24), `git diff origin/main..HEAD -- skills/sdd-lite/SKILL.md`, and Python check confirm YAML frontmatter (`name`, `description`, `license`, `metadata`) is intact, `## Goal and values` with stage-criterion framing ("Apply these criteria at every stage of the workflow:") and 6/6 exact canonical strings appear before `Invocation:` / `## Dispatch` in `+12/-0` lines (within `<= 12` target), all 14 relative links resolve, and all downstream sections are untouched.
  - **Pending work:** None.
- **S000-03 — Public docs page mirroring (`T000-03`):**
  - **Execution claim:** `SUCCESS` (`44cd661`), `docs/index.html` +13/-1, valid HTML/anchors/headings, `#theme` and `#copy` intact.
  - **Independent evidence:** Direct inspection of [docs/index.html](../../../docs/index.html#L61-L86), `git diff origin/main..HEAD -- docs/index.html`, and Python `html.parser` check confirm `<a href="#values">Values</a>` precedes `Install` in `<nav>`, `<section id="values">` immediately follows `<header class="hero">` and precedes `<section id="install">`, 6/6 exact canonical strings match verbatim, 0 HTML parse errors, all 6 `<nav>` anchors (`#values`, `#install`, `#flows`, `#commands`, `#rules`, `#artifacts`) resolve to element IDs, heading levels (`h1` → `h2` → `h3`) have no skips, zero external scripts/links were added, and `#theme`/`#copy` scripts and existing sections are untouched.
  - **Pending work:** None (user-reported headless browser check across light/dark themes and desktop/mobile viewports confirmed `#values` renders OK; pre-existing mobile `<nav>` overflow recorded below as an out-of-scope open point).
- **S000-04 — Zero behavioral or template drift (`T000-01`, `T000-02`, `T000-03`):**
  - **Execution claim:** `SUCCESS` across all three tasks, with a caveat in `T000-01` that pre-staged `sdd-lite-backlog-de-melhorias.md` was swept into `7ee5e10`.
  - **Independent evidence:** `git diff --stat origin/main..HEAD` confirms zero files under `skills/sdd-lite/commands/`, `guidelines/`, `templates/`, or `agents/` were touched, and pre-existing contradictory statements in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` remain unmodified. However, `git diff --stat origin/main..HEAD` includes `sdd-lite-backlog-de-melhorias.md` (+191) inside `7ee5e10`, violating the `S000-04` diff-scope boundary and `workflow.md`'s rule never to sweep pre-existing user changes into a task commit.
  - **Pending work:** None (`R-01` resolved by explicit user authorization on 2026-12-21 to keep `sdd-lite-backlog-de-melhorias.md` on `feature/000-goal-and-values`).
- **S000-05 — Contradiction inventory in Review (Review-owned):**
  - **Execution claim:** Deferred to Review per `spec.md` and `plan.md`.
  - **Independent evidence:** Completed below in the **Contradiction inventory (S000-05, non-blocking open points)** section, mapping every existing contradictory statement in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` to backlog items `001`–`013` in [sdd-lite-backlog-de-melhorias.md](../../../sdd-lite-backlog-de-melhorias.md).
  - **Pending work:** None for `000` (fixing the listed contradictions is explicitly out of scope for `000` and tracked in backlog items `001`–`013`).

## Findings

- **R-01 — Pre-existing staged file `sdd-lite-backlog-de-melhorias.md` swept into `T000-01` commit `7ee5e10`.** **Status:** resolved. **Evidence:** `git show --stat 7ee5e10` shows `README.md` (+10) and `sdd-lite-backlog-de-melhorias.md` (+191); `git diff --stat origin/main..HEAD` reports `sdd-lite-backlog-de-melhorias.md`. [execution.md](execution.md) (`T000-01` Task review and Limits) confirms the file was pre-staged in the git index before `code all 000` and swept into `7ee5e10`. **Impact:** Violates `skills/sdd-lite/guidelines/workflow.md` ("a worker commits only its declared write paths ... Never sweep pre-existing user changes into a commit") and `S000-04` acceptance (`git diff --stat` should contain only `README.md`, `skills/sdd-lite/SKILL.md`, `docs/index.html`, and `.specs/features/000-goal-and-values/execution.md`). **Correction:** Remove `sdd-lite-backlog-de-melhorias.md` from the feature branch diff, or obtain explicit user authorization to keep `sdd-lite-backlog-de-melhorias.md` committed on `feature/000-goal-and-values`. **Acceptance and test:** `git diff --stat origin/main..HEAD` shows only `000-goal-and-values` deliverables (or user explicitly approves keeping `sdd-lite-backlog-de-melhorias.md`), while `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` keep exact canonical parity. **Re-audit (2026-12-21):** User explicitly authorized keeping `sdd-lite-backlog-de-melhorias.md` on `feature/000-goal-and-values` (user-authorized exception to `S000-04`'s diff-scope boundary); finding closed.

## Out-of-scope observations (non-blocking)

- **O-01 — Pre-existing mobile `<nav>` overflow in `docs/index.html` (400 px viewport).** **Status:** open (out of scope; to be tracked as a separate bug). **Evidence:** User-reported headless browser visual check on a 400 px mobile viewport showed the top `<nav>` already overflowed horizontally before feature `000` (522 px wide before, 586 px wide after adding the `Values` link), pushing the `#theme` toggle button off-screen. **Impact:** Pre-existing mobile usability defect exacerbated slightly by the extra `<nav>` link; `#values` section itself renders OK in both light and dark themes on desktop and mobile. **Disposition:** Non-blocking for `000`; user will open a separate bug item.

## Contradiction inventory (S000-05, non-blocking open points)

Per `feature.md` and `spec.md` (`S000-05`), existing statements in `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html` that contradict the canonical goal, four values, or decision rule were preserved unmodified and are recorded here as **non-blocking** open points linked to [sdd-lite-backlog-de-melhorias.md](../../../sdd-lite-backlog-de-melhorias.md):

- **C-01 — Legacy compatibility and `.specs/` + `features/` layout kept active across all invocations.**
  - **Where:** `README.md` (`## Code: orchestrator and workers` — "Missing preferences leave legacy commands usable"; `## What lands in your project` — `.specs/`, `features/NNN-name/`); `skills/sdd-lite/SKILL.md` (`## Dispatch` and `## Project-specific knowledge` — `.specs/`, `features/NNN-name/`, "missing preferences preserve legacy behavior"); `docs/index.html` (`#commands` and `#artifacts` — `.specs/`, `features/NNN-name/`, "missing preferences preserve legacy command behavior").
  - **Contradicts:** **Economical**, **Efficient** — forces agents to re-evaluate legacy compatibility branches on every run instead of migrating once.
  - **Backlog item:** `001` (Migrar para `.sdd/` e `specs/` e remover legado).
- **C-02 — Monolithic `workflow.md` loaded on every command.**
  - **Where:** `skills/sdd-lite/SKILL.md` (`## Shared rules` — "`guidelines/workflow.md` ... **Every command applies it.**"); `README.md` (`## Repository layout` — single `guidelines/workflow`).
  - **Contradicts:** **Economical**, **Effective** — every stage loads rules belonging to other stages, spending extra tokens and risking rule misapplication.
  - **Backlog item:** `002` (Cada etapa recebe só as próprias regras).
- **C-03 — Mandatory split `feature` → `spec` → `plan` stages and default option cards / viability matrix.**
  - **Where:** `README.md` (`## Quick start`, `## Commands`, `## Flows` — separate `feature`, `spec`, `plan`; `spec` "presents complete cards and a viability matrix"); `skills/sdd-lite/SKILL.md` (`## Dispatch`, `## Flows` — separate `feature`, `spec`, `plan`); `docs/index.html` (`#flows`, `#commands`, `#artifacts`, `#rules` — five core artifacts, three separate approvals for Feature, Spec, and Plan, and option cards/viability matrix by default).
  - **Contradicts:** **Agile**, **Economical**, **Decision rule** — adds extra documents, approvals, and design ceremony even for small, low-risk changes.
  - **Backlog item:** `003` (Spec única e proporcional).
- **C-04 — Approval represented only by `Status: approved` without commit/version binding or `blocked`/`cancelled` states.**
  - **Where:** `README.md` (`## Rules in short` — "represented only by `Status: approved` in that artifact"); `docs/index.html` (`#rules` — "The artifact header `Status: approved` is the only approval record").
  - **Contradicts:** **Effective** — does not bind approval to a specific spec commit, does not automatically invalidate approval on post-approval contract edits, and lacks `blocked`/`cancelled` lifecycle states.
  - **Backlog item:** `004` (Estados e aprovação).
- **C-05 — `code` mandates orchestrator + worker subagents (`agent=<name>`), refuses without subagents unless overridden with `agent=none`, and runs per-task review loops.**
  - **Where:** `README.md` (`## Quick start`, `## Commands` `code`, `## Code: orchestrator and workers`, `## Rules in short`); `skills/sdd-lite/SKILL.md` (`Invocation:`, `## Dispatch` `code`, `## Flows`); `docs/index.html` (`#commands` `code`, `#rules` — "task review that re-runs its gate", "Subagents start only with the `agent` parameter").
  - **Contradicts:** **Agile**, **Economical**, **Efficient**, **Decision rule** — adds extra user prompts, subagent overhead, and per-task review loops that cost more than direct implementation on small tasks without adding effectiveness beyond Review.
  - **Backlog item:** `005` (`code` direto com registro mínimo).
- **C-06 — `review` lacks fixed objective verdicts (`pass` / `changes_requested` / `blocked`), out-of-scope check, and self-review disclosure, focusing instead on `P-NN` decision audits.**
  - **Where:** `README.md` (`## Commands` `review`, `## Code: orchestrator and workers` — `P-NN` decision audit); `skills/sdd-lite/SKILL.md` (`## Dispatch` `review`); `docs/index.html` (`#commands` `review`).
  - **Contradicts:** **Effective** — without per-task review in `code`, Review needs a deterministic verdict against the approved spec commit, explicit out-of-scope detection, and self-review disclosure.
  - **Backlog item:** `006` (`review` com resultado objetivo).
- **C-07 — Mechanical operations (ID allocation, reserved-number skipping, branch creation, state validation, evidence collection) specified in prose for manual agent execution.**
  - **Where:** `README.md` (`## Commands` `feature`/`bug`, `## Code: orchestrator and workers` — manual ID collision and reserved-number skipping before branch creation); `skills/sdd-lite/SKILL.md` (`## Flows`); `docs/index.html` (`#commands` `feature`/`bug`).
  - **Contradicts:** **Efficient**, **Economical** — violates "nothing mechanical decided or performed by hand by the agent; no rework".
  - **Backlog item:** `007` (Ferramenta `sdd` e índice gerado).
- **C-08 — Mutable project state and preference interviews stored in `project-context.md` / `init` refresh mode.**
  - **Where:** `README.md` (`## Quick start`, `## Commands` `init`, `## Code: orchestrator and workers`); `skills/sdd-lite/SKILL.md` (`## Dispatch` `init`, `## Project-specific knowledge`); `docs/index.html` (`#install`, `#commands` `init`, `#artifacts` — "`project-context.md`: ... current state, open questions, and independent backlog and feature PR draft preferences").
  - **Contradicts:** **Efficient**, **Economical** — mixing mutable progress state into static project context causes recurring edits and repeated `init` prompts instead of tracking state in a generated index.
  - **Backlog item:** `008` (Contexto do projeto sem estado).
- **C-09 — Global `.specs/backlog.md` gated by `init` preference interviews instead of an optional per-track `backlog` command.**
  - **Where:** `README.md` (`## Quick start`, `## Commands` `init`, `## Code: orchestrator and workers`, `## What lands in your project`); `skills/sdd-lite/SKILL.md` (`## Dispatch` `init`, `## Project-specific knowledge`); `docs/index.html` (`#commands` `init`/`feature`, `#artifacts`).
  - **Contradicts:** **Agile** — adds setup ceremony and a single global backlog file rather than lightweight optional per-track backlogs.
  - **Backlog item:** `009` (Backlog opcional por frente).
- **C-10 — No `doc` command for maintaining current-state capability documentation.**
  - **Where:** `README.md` (`## Commands`), `skills/sdd-lite/SKILL.md` (`## Dispatch`), `docs/index.html` (`#commands`) — list only 7 commands (`init`, `feature`, `spec`, `plan`, `bug`, `code`, `review`).
  - **Contradicts:** **Effective** — delivered specs are historical artifacts; without `doc`, living capability documentation and architectural decisions have no dedicated workflow.
  - **Backlog item:** `010` (Comando `doc`).
- **C-11 — No rule against leftover/excess tests in `code` and `review`.**
  - **Where:** `docs/index.html` (`#commands` `plan`/`bug` mention only first-failing and regression tests); `README.md` and `skills/sdd-lite/SKILL.md` omit any guard against leftover tests.
  - **Contradicts:** **Economical**, **Agile** — allows unnecessary test bloat beyond meaningful coverage and mandatory bug regression tests.
  - **Backlog item:** `011` (Regra contra testes de sobra).
- **C-12 — No versioned machine-readable extension contract (`--json` and frozen states/headers/paths).**
  - **Where:** `README.md`, `skills/sdd-lite/SKILL.md`, `docs/index.html` — describe only Markdown artifacts without a versioned JSON/schema contract for external consumers.
  - **Contradicts:** **Effective** — external integrations must parse prose Markdown instead of a stable contract.
  - **Backlog item:** `012` (Contrato para extensões).
- **C-13 — Comparative market claims lack end-to-end benchmark measurements.**
  - **Where:** `README.md` (lines 3–11), `skills/sdd-lite/SKILL.md` (lines 11–20), `docs/index.html` (`#values`) — state comparative targets against Spec Kit, OpenSpec, and Kiro without measured baseline data yet.
  - **Contradicts:** **Effective** (reference across all four values) — claims remain directional targets until measured end-to-end.
  - **Backlog item:** `013` (Medição ponta a ponta por funcionalidade).

## Decision audit

None

All three `execution.md` entries recorded `Decisions: None` and `Upstream deficiency: None`, had completed orchestrator task reviews (0 correction rounds, none skipped or capped), and no `poc/*` branches exist.

## Conclusion

- **Feature state:** `complete` (all requirements `S000-01`–`S000-05` verified; `R-01` closed by explicit user authorization).
- **Verified gate:** Documentation/guidelines-only gate passed for exact canonical wording parity across `README.md`, `skills/sdd-lite/SKILL.md`, and `docs/index.html`, Markdown/YAML/HTML structure, link/anchor resolution, non-modification of commands, guidelines, templates, adapters, and pre-existing contradictory statements, plus user-reported headless browser visual verification of `#values` in light/dark themes on desktop and mobile.
- **Blockers:** None (`R-01` resolved by explicit user authorization; no blocking `P-NN` points).
- **Non-blocking open points:** Contradiction inventory `C-01`–`C-13` (deferred to backlog items `001`–`013`) and pre-existing mobile `<nav>` overflow `O-01` in `docs/index.html` (to be tracked as a separate bug).
- **Limits:** No automated test runner, linter, or CI exists in this repository; remote publication could not be verified due to SSH/network access failure in this environment.
