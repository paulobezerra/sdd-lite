# FEATURE — Migrate artifacts to `.sdlc/` and `specs/`, and remove legacy compatibility

**ID:** 001-migrate-sdlc-and-remove-legacy · **Status:** approved · **Date:** 2026-12-21

**Branch:** `feature/001-migrate-sdlc-and-remove-legacy`

## Business need

SDLC Lite's instructions and public documentation currently carry widespread compatibility rules for older artifact formats (18 explicit legacy compatibility clauses across the README, skill entry point, commands, guidelines, and docs page) and store project artifacts under `.specs/` with feature workflows under `.specs/features/`. On every execution, agents must read and evaluate fallback branches for historical formats, wasting tokens (**Economical**) and re-evaluating mechanical compatibility rules by hand (**Efficient**).

## Desired outcome

- All SDLC Lite instructions and public documentation (`README.md`, `skills/sdlc-lite/SKILL.md`, command procedures, shared guidelines, templates, and `docs/index.html`) use `.sdlc/` as the project artifact directory, rename `features/` to `specs/` (bugs remain under `.sdlc/bugs/`), and contain zero legacy format compatibility rules, fallback branches, `.specs/` guards, or migration notes.
- The skill (`skills/sdlc-lite/`) remains completely free of scripts and legacy compatibility: no script is bundled inside `skills/sdlc-lite/`, `skills/sdlc-lite/SKILL.md` has no `.specs/` check, no skill instruction mentions migration, and neither `README.md` nor `docs/index.html` includes a migration note.
- A root `CHANGELOG.md` (Keep a Changelog format) serves as the sole breaking-change notice outside the skill, clearly documenting the incompatible path change, the removal of legacy compatibility, and the location of the one-time migration tool, with text directly reusable as the GitHub Release notes.
- A standalone Python migration script (standard library only) lives outside the skill at `tools/migrate-v1.py` in the repository root, with its usage documented only inside `tools/` (including guidance to finish in-progress features before migrating). It is not installed with the skill.
- `tools/migrate-v1.py` separates historical artifacts from living files by location:
  - Moves all tracked files under `.specs/` via `git mv` (`.specs/features/` → `.sdlc/specs/`, other `.specs/` → `.sdlc/`), preserving Git history without modifying the content of historical feature or bug artifacts.
  - Updates old `.specs/` references and relative `features/<folder>` links pointing to migrated feature folders inside all living files at the root of `.specs/` (such as `project-context.md`, `implementation.md`, and `backlog.md`) that agents keep reading, without altering unrelated `features/` mentions.
  - Warns on `.specs/` references in living tracked files outside `.specs/` (such as `AGENTS.md`, `CLAUDE.md`, `.gitignore`), explains what should be updated and shows the exact proposed change, and applies those external updates only with separate explicit permission (`--update-external` alongside `--apply`).
  - Previews everything by default without modifying any file, executes only with `--apply`, refuses to run when the Git working tree has uncommitted changes, stages all applied changes ready for commit (reviewable with `git diff --staged`) without committing, and never deletes files.
- The improvement backlog (`sdlc-lite-backlog-de-melhorias.md`) reflects these revised decisions for items `001` and `007` (updated directly alongside this feature).
- After validating `tools/migrate-v1.py` on a separate representative V1 test project, and after the user removes this repository's old features and bugs in a separate commit (to avoid ID collisions with the improvement backlog), the script is used to migrate what remains in this repository's `.specs/` (`project-context.md`, `implementation.md`, and the `001` folder) to `.sdlc/` and `.sdlc/specs/` as the final `code` task of item `001`.
- Existing workflow stages, template structures (beyond path and legacy-rule updates), and lifecycle states remain unchanged.

## Boundaries and context

- **Source:** Improvement backlog item `001` in [sdlc-lite-backlog-de-melhorias.md](../../../sdlc-lite-backlog-de-melhorias.md), refined on 2026-12-21 so the skill carries zero legacy compatibility, the standalone migration script lives outside the skill under `tools/`, `CHANGELOG.md` carries the sole breaking-change notice, migration updates only living files (leaving historical feature/bug contents untouched), and the user removes old repository specs/bugs before self-migration.
- **Included:**
  - Removing all legacy compatibility rules and fallback wording from `README.md`, `skills/sdlc-lite/SKILL.md`, `commands/`, `guidelines/`, `templates/`, and `docs/index.html`.
  - Updating documented artifact paths from `.specs/` to `.sdlc/` and from `features/` to `specs/` across those same files.
  - Creating `CHANGELOG.md` at the repository root in Keep a Changelog format (`## [Unreleased]`) as the sole breaking-change notice (reusable as GitHub Release notes).
  - Implementing the standalone, standard-library-only Python migration script at `tools/migrate-v1.py` (with usage documented only inside `tools/`, advising users to finish in-progress features first): preview-only by default, `--apply` to move `.specs/` → `.sdlc/` via `git mv` and update living files directly at `.specs/` root (including relative links to migrated feature folders) without altering `features/`/`bugs/` contents, separate explicit `--update-external` opt-in (with `--apply`) to also apply and stage proposed updates to external files, clean-working-tree guard, full staging for `git diff --staged` without committing, and zero deletions.
  - Validating `tools/migrate-v1.py` on a separate representative V1 test project (both without and with explicit external-update permission), and then running it to migrate this repository's remaining `.specs/` files (`project-context.md`, `implementation.md`, and `001`) to `.sdlc/` and `.sdlc/specs/` as the final `code` task of item `001`.
- **Out of scope:**
  - Any legacy compatibility layer inside `skills/sdlc-lite/`, any `.specs/` check in `SKILL.md`, any migration note in `README.md` or `docs/index.html`, or any script bundled inside `skills/sdlc-lite/`.
  - Rewriting text or links inside historical feature or bug artifacts (`features/` and `bugs/`), or special handling for in-progress features.
  - Deleting old features/bugs inside the migration script (that cleanup on this repository is a separate manual commit by the user before self-migration).
  - Three-agent installation alert testing (moved to backlog item `007`, because `skills/sdlc-lite/` still contains no scripts).
  - Changing workflow stages, splitting `workflow.md` per stage (`002`), merging `feature` and `spec` (`003`), changing template structures or lifecycle states (`004`), or building a general `sdlc` CLI (`007`).
- **Product constraints and value alignment:**
  - Directly advances **Economical** (stops spending tokens on legacy compatibility rules and guards on every invocation), **Agile** (keeps `skills/sdlc-lite/` script-free and avoids unnecessary rewriting of disposable historical specs), and **Efficient** (deterministic migration focused strictly on living files agents keep reading) while preserving **Effective** parity.
  - **Repository context note:** `.specs/project-context.md` and `.specs/implementation.md` currently place this repository's own artifacts under `.specs/`; after the user removes old features/bugs in a separate commit, `tools/migrate-v1.py` migrates `project-context.md`, `implementation.md`, and the `001` folder to `.sdlc/` and `.sdlc/specs/` as the final `code` task of `001`.

## Success signals

- Zero legacy compatibility rules or fallback clauses remain in `README.md`, `skills/sdlc-lite/SKILL.md`, commands, guidelines, templates, or `docs/index.html`, and all artifact paths consistently reference `.sdlc/` and `.sdlc/specs/`.
- `skills/sdlc-lite/` contains no scripts and no migration references; `README.md` and `docs/index.html` contain no migration notes; `tools/migrate-v1.py` and its documentation live solely under `tools/`; and `CHANGELOG.md` (Keep a Changelog) documents the breaking change, path changes, and migration tool location in a form ready for GitHub Release notes.
- A separate test project in the old `.specs/` + `features/` format is migrated by `tools/migrate-v1.py` with an accurate default preview, all living files at `.specs/` root (`project-context.md`, `implementation.md`, and an additional root file such as `backlog.md`) updated including relative links to migrated feature folders (without altering unrelated `features/` mentions), historical `features/` and `bugs/` file contents preserved byte-for-byte with Git history (`git log --follow`), external `.specs/` files (`AGENTS.md`, `CLAUDE.md`, `.gitignore`) left untouched with warning without `--update-external` and updated + staged with `--apply --update-external`, refusal on uncommitted Git changes, all applied changes staged for `git diff --staged` without committing, and zero deleted files.
- After the user's separate cleanup commit of old repository specs/bugs, this repository's remaining `.specs/` files (`project-context.md`, `implementation.md`, and `001`) are migrated to `.sdlc/` and `.sdlc/specs/` via `tools/migrate-v1.py` as the final `code` task, with Git history intact.
- Workflow stages, template structures, and lifecycle states behave identically before and after this change.
