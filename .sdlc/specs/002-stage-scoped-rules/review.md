# REVIEW — Stage-scoped workflow rules

**Source:** [feature.md](feature.md) · [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-21 · **Status:** complete

## Baseline and limits

- **Branch and commit examined:** `feature/002-stage-scoped-rules` at `HEAD` `ec58516` (7 commits ahead of `origin/main` `82f1c03`: `fe2ca7f`, `61602b5`, `e19f515`, `874b079`, `6cfbf06`, `c85f862`, `ec58516`).
- **Workspace state (`git status --short`):** `.sdlc/specs/002-stage-scoped-rules/{feature.md,spec.md,plan.md}` are untracked local files; no modified or staged implementation files exist outside the committed diff (`16 files changed, 194 insertions(+), 162 deletions(-)` across `origin/main..HEAD`).
- **Publication:** Not proven. Local remote-tracking refs (`git branch -r --list '*002*'`) contain no `origin/feature/002-stage-scoped-rules` branch, and Review does not commit or push.
- **Execution entries verified:** All 4 entries in [execution.md](execution.md) (`T002-01` `fe2ca7f`, `T002-02` `61602b5`, `T002-03` `874b079`, `T002-04` `c85f862`, all `SUCCESS`) were independently checked against `git show --stat` commit paths, the full `origin/main..HEAD` diff, approved Spec/Plan criteria, and newly run verification checks.
- **Approved Feature deviation:** [spec.md](spec.md) (`Status: approved`) records an explicitly approved deviation from [feature.md](feature.md) ("one stage-specific rules file per stage" → stage-exclusive rules consolidated directly into `skills/sdlc-lite/commands/<stage>.md`, retiring `guidelines/specification.md` and `guidelines/review.md`). `feature.md` was preserved unmodified per SDLC Lite immutability rules.
- **Checks run now (2026-12-21, local Linux workspace):**
  - `ls -1 skills/sdlc-lite/guidelines/` → `branching.md`, `poc.md`, `quality.md`, `workflow.md` (exact 4-file set).
  - `grep -rnE 'specification\.md|guidelines/review\.md|workflow, specification|Read by spec, code, bug and review' skills/sdlc-lite/ README.md docs/index.html` → `ZERO_STALE_REFS` (0 matches).
  - Independent Python Markdown relative-link audit across `README.md` and all `.md` files under `skills/sdlc-lite/` → `MD_FILES=24 RELATIVE_LINKS=79 BROKEN=0`.
  - Independent Python `html.parser` audit on `docs/index.html` → `HTML_ERRORS=0 UNCLOSED=[] MISSING_ANCHORS=[] MISSING_CONTROLS=[]` (`#theme`, `#cmd`, `#copy` verified).
  - Direct code/diff inspection of `origin/main..HEAD` against retired `origin/main:skills/sdlc-lite/guidelines/{specification,review}.md` and pre-refactor `workflow.md`/`quality.md` confirming zero rule loss and zero cross-stage leakage.
  - `git branch --list 'poc/*'` → empty (no POC branches exist).
- **Tests not run / repository limits:** No automated test runner, linter, or CI workflow exists in this repository (`.sdlc/project-context.md`). Browser rendering of `docs/index.html` and live consumer installation (`npx skills add paulobezerra/sdlc-lite -g`) were not run; verification relies on direct file/diff inspection, automated link/grep/HTML-structure scripts, and static-map flow walkthroughs.
- **Optional feature PR draft (`pr.md`):** Skipped. `.sdlc/project-context.md` does not have an explicitly saved enabled **Feature PR drafts** preference, so no `pr.md` was created.

## Verified requirements

- **S002-01 — Fixed static stage → files map in `SKILL.md` (`T002-03`):**
  - *Execution claim:* `SUCCESS` (`874b079`), replaced `## Shared rules` with static 7-stage table and added `plan` to `.sdlc/implementation.md` readers.
  - *Independent evidence:* Direct inspection of `skills/sdlc-lite/SKILL.md` confirms `## Stage-to-files map` lists all 7 stages (`init`, `feature`, `spec`, `plan`, `bug`, `code`, `review`), declares no script or dynamic selection, marks `guidelines/poc.md` as `spec`'s sole conditional guideline ("only when analysis cannot settle a doubt"), and includes `plan` in `## Project-specific knowledge`. All links resolve (`BROKEN=0`).
  - *Pending work:* None.
- **S002-02 — Compact all-stage core in `guidelines/workflow.md` (`T002-03`):**
  - *Execution claim:* `SUCCESS` (`874b079`), reduced `workflow.md` to all-stage core rules with zero stage-exclusive rules.
  - *Independent evidence:* Direct inspection of `skills/sdlc-lite/guidelines/workflow.md` (53 lines) and its `origin/main..HEAD` diff confirms only all-stage rules remain (paths, flows, project knowledge, multi-agent premise, immutability and `Status: approved` contract, user-authorized exceptions, context guidance and request scope, high-level stage write boundaries, and general change policy with a brief pointer to `commands/code.md` for local commits). Init preferences, Feature/Bug branching, Spec/Bug readiness gates, Code slot/subagent/commit details, and Review publication/PR-draft details were cleanly removed.
  - *Pending work:* None.
- **S002-03 — Slim shared verification baseline in `guidelines/quality.md` (`T002-03`):**
  - *Execution claim:* `SUCCESS` (`874b079`), slimmed `quality.md` strictly to the shared verification baseline for `plan`, `bug`, `code`, and `review`.
  - *Independent evidence:* Direct inspection of `skills/sdlc-lite/guidelines/quality.md` (26 lines) and its `origin/main..HEAD` diff confirms only shared verification rules, the 5-row `Evidence by change type` table, and `Evidence over claims` remain. All Code-only rules (red/green, characterization tests, `During implementation`, `Code:` gate, task review, `execution.md` slots) and Review-only rules (`First Review:`, `Later Reviews:`) were removed.
  - *Pending work:* None.
- **S002-04 — Dedicated task branch creation module in `guidelines/branching.md` (`T002-01`):**
  - *Execution claim:* `SUCCESS` (`fe2ca7f`), created `guidelines/branching.md` as single source of truth for Feature/Bug branch creation.
  - *Independent evidence:* Direct inspection of `skills/sdlc-lite/guidelines/branching.md` (11 lines) confirms it covers workspace check, existing branch reuse (`feature/NNN-name`, `fix/NNN-name`), declared integration branch check in `.sdlc/project-context.md` (stop if missing, never infer), remote refresh from `origin` (refuse stale local ref if unreachable), effective branch recording, and preparation-not-task rule, with zero Review publication or Code commit rules.
  - *Pending work:* None.
- **S002-05 — Stage-exclusive rules consolidated in `commands/<stage>.md` (`T002-01`, `T002-02`, `T002-03`):**
  - *Execution claim:* `SUCCESS` (`fe2ca7f`, `61602b5`, `874b079`), moved all stage-exclusive rules into `commands/*.md` and deleted `guidelines/specification.md` and `guidelines/review.md`.
  - *Independent evidence:* Direct comparison of `origin/main:skills/sdlc-lite/guidelines/{specification,review}.md` and removed sections of `workflow.md`/`quality.md` against `commands/{init,feature,spec,plan,bug,code,review}.md` confirms every rule is preserved without loss (Init optional preferences in `init.md`; branching delegated to `../guidelines/branching.md` in `feature.md` and `bug.md` with zero verbatim duplication; 10-item criteria catalog, 6-field credentials contract, Spec readiness gate, and `poc/` branch deletion rule in `spec.md`; Bug readiness gate and clarification boundary in `bug.md`; execution slots, subagents/`agent=none`, red/green & characterization tests, boundary checks, task review, and local task commits in `code.md`; audit principles, untrusted Git publication check, `P-NN` decision audit/POC reuse, First/Later Review gates, and optional PR draft refresh in `review.md`). `ls -1 skills/sdlc-lite/guidelines/` confirms both legacy files are deleted and `ZERO_STALE_REFS` confirms no references remain.
  - *Pending work:* None.
- **S002-06 — Aligned command read headers and isolated cross-stage pointers (`T002-01`, `T002-02`, `T002-03`):**
  - *Execution claim:* `SUCCESS` (`fe2ca7f`, `61602b5`, `874b079`), 1:1 alignment of all 7 command opening read headers with `SKILL.md` and non-default cross-stage pointers.
  - *Independent evidence:* Direct 1:1 inspection of `skills/sdlc-lite/SKILL.md` against the opening paragraph of all 7 `skills/sdlc-lite/commands/*.md` files confirms an exact match for every stage (`init`, `feature`, `spec` with conditional `poc.md`, `plan`, `bug`, `code`, `review`). Cross-stage ownership pointers (`init` → `feature`/`review`, `spec` → `plan`/`review`, `code` ↔ `review`) do not add another stage's command file to any stage's default read list.
  - *Pending work:* None.
- **S002-07 — Preserve `guidelines/poc.md`, templates, and workflow semantics without regression (`T002-03`):**
  - *Execution claim:* `SUCCESS` (`874b079`), `poc.md` and `templates/*.md` untouched, all links valid, and end-to-end feature and bug walkthroughs passed.
  - *Independent evidence:* `git diff --stat origin/main..HEAD` confirms `guidelines/poc.md` and `templates/*.md` were not modified; link audit passed (`MD_FILES=24 RELATIVE_LINKS=79 BROKEN=0`). Independent static-map-only walkthrough of `feature → spec → plan → code → review` and `bug → code → review` confirms every approval gate, readiness gate, wave audit, execution slot/task-review/commit rule, decision audit, and PR-draft rule is present and unambiguous in the files loaded by each stage.
  - *Pending work:* None.
- **S002-08 — Align public documentation (`README.md` and `docs/index.html`) (`T002-04`):**
  - *Execution claim:* `SUCCESS` (`c85f862`), updated `README.md` and `docs/index.html` to reflect the 4-file `guidelines/` layout, `commands/` rule ownership, `SKILL.md` static map, and `plan` reading `.sdlc/implementation.md`.
  - *Independent evidence:* Direct inspection of `git show c85f862`, `README.md` (lines 89–98), and `docs/index.html` (lines 118, 156) confirms alignment with the live `skills/sdlc-lite/` layout and zero stale references (`ZERO_STALE_REFS`). Python `html.parser` check confirmed valid tag balance, resolved `#` anchors, and intact `#theme`, `#cmd`, and `#copy` controls (`HTML_ERRORS=0`).
  - *Pending work:* None.

## Findings

None.

## Decision audit

None. (All 4 entries in [execution.md](execution.md) recorded `Decisions: None`, `Upstream deficiency: None`, and `Task review: orchestrator, pass (0 rounds)`. `git branch --list 'poc/*'` returned no POC branches.)

## Conclusion

Feature `002-stage-scoped-rules` is **complete**. All 8 requirements (`S002-01` through `S002-08`) and all 4 Plan tasks (`T002-01` through `T002-04`) are independently verified against the repository diff, `observed` conventions in `.sdlc/implementation.md`, and newly run link, stale-reference, and HTML-structure checks, with zero open `R-NN` findings and zero `P-NN` decision-audit divergences.

**Limits:** No automated test runner or CI exists in this repository; browser rendering of `docs/index.html` and live skill installation were not executed; `.sdlc/specs/002-stage-scoped-rules/{feature.md,spec.md,plan.md,review.md}` remain uncommitted locally; and remote publication of `feature/002-stage-scoped-rules` is not proven.
