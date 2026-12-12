# Code execution record — 007-backlog-command

## T007-01 — Add the `backlog` command (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S007-01 through S007-05; T007-01
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** eac2cb6; follow-up 841965b
- **Changed paths:** `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/templates/backlog.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`, `README.md`, `docs/index.html`
- **Checks and results:** `python3 .autopilot/check.py` — passed after the heading-example correction (`OK: 15 files, 8 commands`). `git diff --check origin/main...HEAD` — passed. Manual procedure review — covered prompt, short intention, Markdown path, missing/unreadable input, source matching target, missing and custom backlog paths, ID allocation, insertion and preservation, Feature intake, disabled/unresolved preferences, and backlog/context write failures. No tests added or run.
- **Decisions:** D-01 — Treat one `.md` path argument as the source file. Basis: S007-01. Reason: distinguishes the requested Markdown input form while leaving the source untouched. Alternatives: none. D-02 — Assign the lowest free three-digit ID using backlog headings and feature folders. Basis: S007-03. Reason: follows the approved ID allocation rule while preventing collisions with existing features. Alternatives: none. D-03 — Save backlog items first, then enable an unresolved preference and record the effective path; if the context write fails, report saved IDs for recovery. Basis: S007-04. Reason: avoids marking an unsuccessful backlog write enabled and gives Init enough information to recover after a partial write. Alternatives: none. D-04 — When project context is absent, create a minimal context after the successful backlog write and use English unless project documents establish another artifact language. Basis: S007-04. Reason: supports preference persistence without inventing the project's language. Alternatives: none.
- **Task review:** Orchestrator review passed after one correction round to align the template heading with S007-02; reran the Plan gate successfully.
- **Upstream deficiency:** None
- **Limits:** Docker, login, and sample-project end-to-end validation is scheduled after items 006–009; this session has no Docker or user. This is a scheduled validation limit, not a blocker or finding.
- **Remaining work / next step:** None. Docker, login, and sample-project validation is scheduled after items 006–009.

## R-01 — Protect Markdown sources and project context (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** S007-01, S007-04; T007-01; R-01
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 67d12e0
- **Changed paths:** `skills/sdd-lite/commands/backlog.md`
- **Checks and results:** Manual walkthrough before the change found that a context source with unresolved preference and a backlog path pointing to context could reach a write. After the change, both stop before a write, as does a source symlink to the backlog. A separate Markdown source still works, including a read-only source. `python3 .autopilot/check.py` passed (15 files, 8 commands). `git diff --check` passed.
- **Decisions:** D-05 — Validate resolved targets and compare file identity before writing. Basis: R-01, S007-01 and S007-04. Reason: catches aliases and applies project containment to each planned write. Alternatives: compare only the supplied path strings, which misses aliases.
- **Task review:** Orchestrator verified the correction and reran the gate (15 files, 8 commands). The planned-write check covers the source and context aliases.
- **Upstream deficiency:** None
- **Limits:** Live Docker, login, and sample-project validation is scheduled after items 006–009.
- **Remaining work / next step:** None.

## R-02 — Use saved path and avoid redundant preference writes (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** S007-03, S007-04; T007-01; R-02
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 36f8c1f
- **Changed paths:** `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/guidelines/workflow.md`
- **Checks and results:** Manual walkthrough found that the prior unresolved branch could bypass a saved missing custom path and always attempted a context write. The revised instructions create a missing custom backlog at its saved path, reject outside or non-file targets before writing, and skip the context write when both values are saved. A failed context write reports the saved path and IDs. `python3 .autopilot/check.py` passed (15 files, 8 commands). `git diff --check` passed.
- **Decisions:** D-06 — Plan the context write only when a backlog value needs recording. Basis: R-02, S007-03 and S007-04. Reason: preserves the saved target and keeps an already configured backlog write independent of context write access. Alternatives: rewrite both values after every backlog write.
- **Task review:** Orchestrator verified the correction and reran the gate (15 files, 8 commands). The custom, invalid, and already-configured path cases match the finding criteria.
- **Upstream deficiency:** None
- **Limits:** Live Docker, login, and sample-project validation is scheduled after items 006–009.
- **Remaining work / next step:** None.

## R-03 — Keep technical questions for refine (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** S007-02; T007-01; R-03
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 65a3756
- **Changed paths:** `skills/sdd-lite/commands/backlog.md`, `skills/sdd-lite/templates/backlog.md`
- **Checks and results:** Walked through a calendar export prompt with an open product question about who can export and an open technical question about delivery via the existing mail service. Before the edit, the instructions explicitly put only the product question in Open. The updated procedure and template record both in Open and leave the technical question for `refine`. `python3 .autopilot/check.py` passed (15 files, 8 commands). `git diff --check` passed.
- **Decisions:** None
- **Task review:** Orchestrator verified the correction and reran the gate (15 files, 8 commands). The mixed-question walkthrough keeps both questions in Open.
- **Upstream deficiency:** None
- **Limits:** Live Docker, login, and sample-project validation is scheduled after items 006–009.
- **Remaining work / next step:** None.

## R-04 — Show both backlog invocation forms (attempt 1)

- **Kind:** Review correction
- **Requirements / task / finding:** S007-05; T007-01; R-04
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 740266f
- **Changed paths:** `docs/index.html`
- **Checks and results:** Before the edit the command row described inputs but supplied neither invocation. Decoded the revised row's HTML entities and compared both invocation forms and the saved preference behavior with the README and command procedure. They agree. `python3 .autopilot/check.py` passed (15 files, 8 commands). `git diff --check` passed.
- **Decisions:** None
- **Task review:** Orchestrator verified the correction and reran the gate (15 files, 8 commands). Both examples and the preference behavior match the README and procedure.
- **Upstream deficiency:** None
- **Limits:** Live Docker, login, and sample-project validation is scheduled after items 006–009.
- **Remaining work / next step:** None.

## Run summary — corrections 007

- **Scope:** One correction round for R-01 through R-04.
- **Agents:** worker, with orchestrator task review.
- **Tasks:** R-01 SUCCESS (`67d12e0`), R-02 SUCCESS (`36f8c1f`), R-03 SUCCESS (`65a3756`), R-04 SUCCESS (`740266f`).
- **Pending:** None. No upstream-routed decision points.
