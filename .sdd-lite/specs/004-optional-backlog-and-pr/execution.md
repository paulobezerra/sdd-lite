# Code execution record — 004-optional-backlog-and-pr

## T004-01 — Remember project preferences and initialize the backlog (attempt 1)

- **Kind:** feature task
- **Requirements / task:** T004-01, S004-01, S004-02, S004-04
- **Status:** SUCCESS
- **Changed paths:** skills/sdd-lite/{commands/init.md,templates/project-context.md,templates/backlog.md,SKILL.md,guidelines/workflow.md}, README.md, docs/index.html.
- **Checks and results:** Manual scratch walkthroughs exercised all four answer combinations, pt-BR rendering, interrupted and repeated Init, custom-path reuse and content preservation. An independent agent exercised 12 scratch fixtures plus recreation at a saved custom path. A separate process reread persisted preferences. Checksums confirmed preservation. The agent traced stale, illustrative and unreferenced evidence and a saved decline. Checked the source diff, actual templates and stage boundaries. git diff --check passed and 55 local link targets resolved across 23 files.
- **Limits:** Markdown workflow without an automated repository gate.
- **Remaining work / next step:** None for this task.

## T004-02 — Start a feature from a backlog item (attempt 1)

- **Kind:** feature task
- **Requirements / task:** T004-02, S004-02, S004-04
- **Status:** SUCCESS
- **Changed paths:** skills/sdd-lite/commands/feature.md, README.md, docs/index.html.
- **Checks and results:** Agent walkthroughs in temporary Git repositories fetched a local origin, created branches for a custom backlog and free-text and legacy requests, and checked proposed artifacts. Missing and duplicate numeric or full IDs left trees and branch lists unchanged. Independently followed the documented feature 012 example in a both-enabled pt-BR project: feature/012-exportar-agenda matched refreshed origin/main; feature.md cited the source entry and the backlog SHA-256 was unchanged. Reviewed numeric/full ID and collision handling, examples and diff; git diff --check passed.
- **Limits:** Markdown workflow without an automated repository gate.
- **Remaining work / next step:** None for this task.

## T004-03 — Generate and refresh the feature PR draft during Review (attempt 1)

- **Kind:** feature task
- **Requirements / task:** T004-03, S004-03, S004-04
- **Status:** SUCCESS
- **Changed paths:** skills/sdd-lite/{commands/review.md,guidelines/review.md,guidelines/workflow.md,templates/pr.md,SKILL.md}, README.md, docs/index.html.
- **Checks and results:** Manual Review walkthroughs covered enabled feature drafts with and without findings, an independent disabled backlog, and preservation of drafts for disabled, legacy and bug flows. Re-audit preserved a contributor section and corrected stale check results. A real permission-denied write in a temporary directory preserved the audit and prior draft; retry succeeded. In the both-enabled scratch project, a seeded two-test gate deliberately failed one test: the resulting pt-BR audit and PR draft accurately reported the failure, the open finding and local verification limits. The original backlog checksum remained unchanged. A separate legacy Review preserved the manual draft. Final git diff --check passed, all 59 local link references resolved across 24 files, and whitespace checks included both new templates.
- **Limits:** Markdown workflow without an automated repository gate.
- **Remaining work / next step:** None for this task.

## R-01 — Numeric request can select an unrelated feature (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** R-01, T004-02, S004-02
- **Status:** SUCCESS
- **Changed paths:** skills/sdd-lite/commands/feature.md, README.md, docs/index.html.
- **Checks and results:** Red: traced the previous text against scratch state `{011-agenda}` plus pending backlog `012-exportar-agenda`. Free text was allocated `012`, then `feature 012` continued the unrelated `012-calendar`. Green: traced the new text against the same states. Free text now skips reserved `012` and gets `013`. Starting backlog item `012` itself still reuses `012`. With `{011, 012-calendar}` and backlog `012-exportar-agenda`, a bare `012` asks the user before any branch switch, fetch or write. `012-calendar` continues that feature, and `012-exportar-agenda` takes backlog intake, where the existing numeric-collision rule gives it a new feature ID. A feature folder equal to the backlog full ID continues that feature. With the backlog disabled, behavior is unchanged. Both records are preserved because the failed paths write nothing. `git diff --check` passed; 67 local references resolved across 29 files; docs/index.html parsed.
- **Limits:** Markdown workflow without an automated repository gate. The walkthroughs were manual traces of the procedure text, not agent runs in scratch Git repositories.
- **Remaining work / next step:** None; Review re-audit.

## R-02 — Adopted manual draft lacks a preservation rule on first Review (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** R-02, T004-03, S004-03
- **Status:** SUCCESS
- **Changed paths:** skills/sdd-lite/commands/review.md, skills/sdd-lite/guidelines/review.md, README.md, docs/index.html.
- **Checks and results:** Red: in the previous text, an enabled feature with a hand-written `pr.md` and no `review.md` reached step 2 only, because the reconciliation rule was limited to re-audits. Green: the new step 3 applies whenever `pr.md` exists, so the first audit reads the draft and keeps the compatible manual note. It also corrects the stale check result, and step 2 keeps the sibling link to `review.md`. With no existing draft, the template is still used. Disabled or missing preferences and bug audits are unchanged in step 1. The public docs now describe first-audit refresh. `git diff --check` passed; references and HTML were checked as in R-01.
- **Limits:** Markdown workflow without an automated repository gate. The walkthrough was a manual trace of the procedure, not a live Review run with PR drafts enabled.
- **Remaining work / next step:** None; Review re-audit.
