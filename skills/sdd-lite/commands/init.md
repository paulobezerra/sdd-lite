# SDD Lite · Init

Create or refresh `.sdd-lite/project-context.md` ([template](../templates/project-context.md)) and `.sdd-lite/implementation.md` ([template](../templates/implementation.md)), resolve independent **project backlog** and **spec PR drafts** preferences, and initialize an enabled backlog if needed. Read [workflow](../guidelines/workflow.md) first. Init documents the project; it never modifies source code, starts specs, or invents facts. End after Init unless other stages were explicitly requested.

## 0. Recover or migrate the legacy layout before setup

Run this step before refresh, questions, setup, or writes. Treat `.specs/` as the legacy root, `.sdd-lite/` as the destination and `.sdd-lite-migration.json` in the project root as the migration journal. A fresh project with neither root, or a new-only root with no journal, proceeds normally. If both roots exist without a journal, stop: report the collision and leave both untouched. If the journal exists, resume only its recorded migration as below; do not initialize anything else first.

### Prepare and preflight

For a legacy-only root, resolve the saved backlog preference and configured project-relative path from the legacy context before moving anything. Preserve disabled and custom preferences and manual PR-draft preference. Resolve each symlink in its full in-project chain without following links outside the project; reject dangling, cyclic, escaping or ambiguous chains. If no configured path exists, use the legacy default only when applicable. Record each link's location, literal old target and mapped new target, preserving absolute versus relative representation. Map both link location and resolved target through `.specs/` → `.sdd-lite/` and then `.sdd-lite/features/` → `.sdd-lite/specs/`; calculate relative targets from the mapped link parent. An external-to-root but in-project link remains at its configured location; an unaffected custom target and its configured path stay unchanged. For example `.specs/backlog.md -> features/backlog.md` becomes `.sdd-lite/backlog.md -> specs/backlog.md`.

Preflight destination root and nested `specs/` for collisions, including symlinks and case/path aliases; never overwrite. Require an unambiguous interpretation of the backlog's introductory command instructions and status legend. Prepare the new backlog contents by changing only those live instructions to `spec` and the legend to `spec created`; preserve every item entry, including 020, byte for byte. Prepare context and implementation content by changing only paths required by the moves, including the effective backlog path when its location moves; preserve all other decisions and preferences. Historical workflow files, including completed and unfinished items, are immutable bytes. Record a manifest and hashes sufficient to verify them. If any preflight fails, stop without creating a journal or modifying files and describe the collision or invalid path.

Before any move, atomically create the journal (exclusive creation; never replace an existing journal). Record version, source and destination, ordered phases, current phase, manifest, original and expected link targets, original and prepared configuration contents and digests, and original and prepared backlog contents and digests. Store no credentials or secret values. Use byte-preserving encoding for prepared contents. If these contents cannot safely be recorded, stop before mutation and explain the recovery need. Flush the journal before each subsequent mutation and update its phase atomically after verification.

### Apply and resume

1. Move the legacy root to the absent destination. Inspect the actual source and destination on resume: accept exactly the recorded before state or recorded after state, including a move completed before its phase update; reject both present, both absent, unexpected content or any ambiguity.
2. Move `features/` to absent `specs/` within the new root. Apply the same before/after inspection, including absent legacy features when the manifest recorded none. Never merge directories.
3. Retarget each affected recorded symlink atomically at its mapped location, accepting only its recorded literal before or after target on every retry. Preserve links' relative or absolute form. Verify each resolves to its recorded mapped in-project target. Never replace an unexpected or pre-existing link or file.
4. Verify each active configuration and backlog target against its recorded before or after digest; replace before-state files atomically with the prepared bytes, using a temporary file in the same directory and rename. An already-after digest is complete. A third value, missing target, changed link or failed write stops the migration without overwriting it. Do not alter backlog entries or historical artifacts.
5. Verify the complete manifest, expected paths, link targets, prepared configuration and backlog digests, absence of the legacy root, and preservation of historical artifact and item-entry bytes. Atomically record completion only after all checks pass, then remove the journal. A completed journal left by interruption is verified again before removal. Any unexpected edit or failure keeps the journal and all remaining files, reports the exact phase and paths, and gives recovery instructions to inspect and restore the recorded before or after state before rerunning Init; never guess, delete user files, or force a move.

## 1. Detect mode

Inspect manifests, source/test dirs, CI/deploy files, docs, git history, agent-rules files (`AGENTS.md`, `CLAUDE.md`), and any existing `.sdd-lite/project-context.md` / `.sdd-lite/implementation.md` (read existing docs before refreshing to retain preferences and evidence):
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

Resolve **project backlog** and **spec PR drafts** independently (accepting localized labels):
1. **Saved value wins:** `enabled` or `disabled` in project context prevails (including `disabled` alongside an existing file); missing or `unresolved` is unknown.
2. **Evidence check (only when unknown):** Inspect pre-refresh `project-context.md` and `implementation.md`. A reference in either document to an existing in-project file actively used for that purpose enables the preference (resolve relative links from the containing file and root paths from repo root; missing targets, templates/examples, or unreferenced files do not count; retain documented active backlog paths without relocating; ask if competing active paths exist).
3. **Ask separately:** For each still-unknown preference, ask one yes/no question at a time in the conversation language (“Use a project backlog for spec intake?” / “Generate a spec PR draft during Review?”).

**Immediate checkpointing:** Resolve artifact language first if unknown, then persist **each** resolved preference immediately in `.sdd-lite/project-context.md` before asking the next question (creating a minimal context for new projects, preserving the other preference, leaving unanswered ones `unresolved` rather than `disabled`).

**Backlog initialization:** When enabled, verify the project-relative path (default `.sdd-lite/backlog.md` if no documented active path) resolves inside the project including symlinks (never write outside; resolve invalid paths with the user without deleting files). Preserve existing `.sdd-lite/backlog.md` or documented backlogs, manual entries, IDs, and statuses; if absent, create it from [the backlog template](../templates/backlog.md) in the artifact language with location-appropriate relative links (keep distributed template in English). Disabling never deletes files. Init creates no `pr.md` or spec folders.

## 4. Write, confirm, deliver

1. Write `.sdd-lite/project-context.md` and `.sdd-lite/implementation.md` (plus enabled backlog if absent) without duplicating content between them, using `date +%Y-%m-%d`, dropping inapplicable sections, and keeping preference checkpoints/paths.
2. Present a short summary, assumptions, and open questions; apply user corrections immediately (unconfirmed items remain `assumption`).
3. Suggest (without editing unless agreed) adding one line to the project's agent-rules file pointing to `.sdd-lite/project-context.md`, `.sdd-lite/implementation.md`, and `$sdd-lite`. Deliver links, mode, both preferences, effective backlog path, assumptions, and open questions. Never commit.
