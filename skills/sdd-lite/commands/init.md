# SDD Lite · Init

Create or refresh `.specs/project-context.md` ([template](../templates/project-context.md)) and `.specs/implementation.md` ([template](../templates/implementation.md)), resolve independent **project backlog** and **feature PR drafts** preferences, and initialize an enabled backlog if needed. Read [workflow](../guidelines/workflow.md) first. Init documents the project; it never modifies source code, starts features, or invents facts. End after Init unless other stages were explicitly requested.

## 1. Detect mode

Inspect manifests, source/test dirs, CI/deploy files, docs, git history, agent-rules files (`AGENTS.md`, `CLAUDE.md`), and any existing `.specs/project-context.md` / `.specs/implementation.md` (read existing docs before refreshing to retain preferences and evidence):
- **New/empty project:** **interview mode**.
- **Existing project:** **analysis mode**.
- **Artifacts exist:** **refresh mode** (verify statements against repo; update only what changed/is wrong; keep user decisions; list changes).
- Ask if ambiguous; combine analysis + interview when partially scaffolded.

## 2a. Interview mode (new project)

Ask **one question at a time** (with options when possible), skipping what is already known:
1. Purpose, users, and problem solved.
2. Stack and versions (on "decide for me", propose with 1-line reasons and record `decided` only after confirmation).
3. Deployment/hosting, external services, hard constraints.
4. Intended structure, layering, dependency direction.
5. Quality expectations (test levels, lint/format/static checks, passing gate).
6. Security/data rules and operations requiring authorization.
7. Implementation conventions (layering, errors/validation, auth/data, migrations, testing, anti-patterns; offer defaults and mark `decided` only after confirmation).
8. SDD artifact language.

Do not turn the interview into a Spec; put unanswered items in **Open questions** and uncreated commands as `"to be defined"`.

## 2b. Analysis mode (existing project)

Use search tools and manifests rather than full repo reads (lockfile headers only):
1. **Purpose & stack:** README/docs, manifests, Docker/CI/deploy configs.
2. **Structure & boundaries:** observed top-level layout, layering, cross-layer imports, enforced architecture/lint rules.
3. **Commands:** install, run, test/focused test, lint/format/static checks, migrate, full gate from manifests/Makefile/CI/README; verify only with safe read-only commands (`--version`, `--help`, test list; never start services, install deps, or run destructive/slow commands; note unverified commands and required host/container/services).
4. **Implementation conventions** (`implementation.md`): naming, errors, validation, tests, API/contracts, migrations, security (auth, CSRF, sessions, rate limiting), dependency policy—each marked `observed` with multi-file/lint/review evidence (single occurrences are not conventions).
5. **Current state & risks:** 1-line feature areas, tech debt, fragile/untested areas, doc/code gaps.
6. **Authorization limits:** destructive operations specific to this project.

Reference existing agent-rules files rather than copying them; flag doc/code contradictions in **Open questions**. Never record secrets, `.env` values, tokens, or personal data. Mark inferred rules `assumption` (not enforced by Review).

## 3. Resolve optional artifact preferences (all modes)

Resolve **project backlog** and **feature PR drafts** independently (accepting localized labels):
1. **Saved value wins:** `enabled` or `disabled` in project context prevails (including `disabled` alongside an existing file); missing or `unresolved` is unknown.
2. **Evidence check (only when unknown):** Inspect pre-refresh `project-context.md` and `implementation.md`. A reference in either document to an existing in-project file actively used for that purpose enables the preference (resolve relative links from the containing file and root paths from repo root; missing targets, templates/examples, or unreferenced files do not count; retain documented active backlog paths without relocating; ask if competing active paths exist).
3. **Ask separately:** For each still-unknown preference, ask one yes/no question at a time in the conversation language (“Use a project backlog for feature intake?” / “Generate a feature PR draft during Review?”).

**Immediate checkpointing:** Resolve artifact language first if unknown, then persist **each** resolved preference immediately in `.specs/project-context.md` before asking the next question (creating a minimal context for new projects, preserving the other preference, leaving unanswered ones `unresolved` rather than `disabled`).

**Backlog initialization:** When enabled, verify the project-relative path (default `.specs/backlog.md` if no documented active path) resolves inside the project including symlinks (never write outside; resolve invalid paths with the user without deleting files). Preserve existing `.specs/backlog.md` or documented backlogs, manual entries, IDs, and statuses; if absent, create it from [the backlog template](../templates/backlog.md) in the artifact language with location-appropriate relative links (keep distributed template in English). Disabling never deletes files. Init creates no `pr.md` or feature folders.

## 4. Write, confirm, deliver

1. Write `.specs/project-context.md` and `.specs/implementation.md` (plus enabled backlog if absent) without duplicating content between them, using `date +%Y-%m-%d`, dropping inapplicable sections, and keeping preference checkpoints/paths.
2. Present a short summary, assumptions, and open questions; apply user corrections immediately (unconfirmed items remain `assumption`).
3. Suggest (without editing unless agreed) adding one line to the project's agent-rules file pointing to `.specs/project-context.md`, `.specs/implementation.md`, and `$sdd-lite`. Deliver links, mode, both preferences, effective backlog path, assumptions, and open questions. Never commit.
