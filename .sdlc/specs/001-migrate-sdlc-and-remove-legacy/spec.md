# SPEC — Migrate artifacts to `.sdlc/` and `specs/`, and remove legacy compatibility

**ID:** 001-migrate-sdlc-and-remove-legacy · **Status:** approved · **Date:** 2026-12-21

## Problem, baseline, and goal

SDLC Lite currently stores project artifacts under `.specs/` (with feature folders under `.specs/features/`) and embeds compatibility fallbacks for older artifact formats across its instructions and public documentation. On every invocation, agents read and evaluate historical compatibility branches, spending tokens and mechanical effort on formats SDLC Lite no longer supports. Guiding principle: either migrate or maintain compatibility — the skill carries zero legacy compatibility (neither in instructions nor in scripts); migration is a standalone one-time tool outside the skill that updates only living files agents keep reading, while moving historical specs/bugs untouched.

**Verified baseline (branch `feature/001-migrate-sdlc-and-remove-legacy` from `origin/main`):**
- **Path references (`.specs/` and `features/`):** 54 occurrences across 17 files: `README.md` (8), `docs/index.html` (6), `skills/sdlc-lite/SKILL.md` (4), `skills/sdlc-lite/commands/{bug,code,feature,init,plan,review,spec}.md` (25 total), `skills/sdlc-lite/guidelines/{poc,quality,review,specification,workflow}.md` (9 total), and `skills/sdlc-lite/templates/{project-context,spec}.md` (2 total).
- **Legacy compatibility rules:** 18 explicit clauses across 12 files (`README.md`, `docs/index.html`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/guidelines/{workflow,review}.md`, `skills/sdlc-lite/commands/{feature,spec,plan,code,review}.md`), covering:
  - missing `init` preferences preserving legacy behavior (`README.md`, `docs/index.html`, `SKILL.md`, `guidelines/workflow.md`, `commands/review.md`);
  - old validation / redundant approval field normalization (`guidelines/workflow.md`);
  - older Spec/Bug artifacts lacking readiness/credentials/open-decisions sections (`guidelines/workflow.md`, `commands/plan.md`);
  - older Plans without `"Execution waves"` or using task checkboxes (`guidelines/workflow.md`, `guidelines/review.md`, `commands/code.md`, `commands/review.md`);
  - older Features/Bugs without a recorded branch (`guidelines/workflow.md`, `commands/feature.md`, `commands/spec.md`);
  - legacy `code` tasks without declared `Write paths` (`commands/code.md`);
  - legacy `execution.md` entries without decision fields (`guidelines/review.md`, `commands/review.md`).
  - Note: `skills/sdlc-lite/templates/plan.md:17` contains `"legacy behavior to preserve, if any"` referring to existing target-application behavior in characterization tests; the user approved changing it to `"existing behavior to preserve, if any"`.
- **Scripts / tools / changelog:** Neither `skills/sdlc-lite/scripts/`, `tools/`, nor `CHANGELOG.md` exists today. Python `3.13.3` is installed on the host.
- **Git tags and versioning:** `git tag -l` shows `v1-autopilot` and `v2.0.0` (`1d4a73a`); `skills/sdlc-lite/SKILL.md` declares `metadata.version: "1.0"`. User confirmed `## [Unreleased]` in `CHANGELOG.md` and leaving `SKILL.md`'s `metadata.version` untouched in `001`.
- **Repository working tree and tracked state (`git status --short --ignored`):**
  - `sdlc-lite-backlog-de-melhorias.md` is tracked in Git and was updated on 2026-12-21 (per user authorization during Spec) for items `001` and `007`.
  - `.env.local` and `.idea/` are gitignored (`!!`, invisible to `git status --porcelain`).
  - `.specs/` currently contains `project-context.md`, `implementation.md`, old bugs `001..004/`, old features `{000,003,004,005}/`, and the untracked `001-migrate-sdlc-and-remove-legacy/` folder. The user will remove the old features (`000`, `003`, `004`, `005`) and old bugs (`001`–`004`) in a separate manual commit before `S001-06` runs.
- **Tooling:** No automated test runner or CI workflow is configured (`.specs/project-context.md`, `.specs/implementation.md`).

**Expected outcome:** All SDLC Lite instructions and public docs use `.sdlc/` and `.sdlc/specs/` with zero legacy compatibility rules, zero `.specs/` mentions, and zero scripts or migration references inside `skills/sdlc-lite/`, `README.md`, or `docs/index.html`. A root `CHANGELOG.md` (Keep a Changelog format, `## [Unreleased]`) serves as the sole breaking-change notice (reusable as GitHub Release notes), leaving `SKILL.md`'s `metadata.version` untouched. A standalone stdlib-only Python migration script lives outside the skill at `tools/migrate-v1.py` (documented only in `tools/README.md`), moves all tracked `.specs/` files via `git mv`, rewrites old path references (including relative links to migrated feature folders) in all living files directly at `.specs/` root while keeping historical `features/` and `bugs/` contents untouched, warns on external `.specs/` references with proposed fixes and applies them only with separate explicit consent (`--update-external`), stages everything without committing, is validated on a separate V1 test project, and migrates this repository's remaining `.specs/` files (`project-context.md`, `implementation.md`, and `001`) as the final `code` task.

## Scope and constraints

- **Included:**
  - Updating `.specs/` → `.sdlc/` and `features/` → `specs/` across `README.md`, `docs/index.html`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/commands/*`, `skills/sdlc-lite/guidelines/*`, and `skills/sdlc-lite/templates/*`.
  - Removing all 18 SDLC Lite legacy compatibility clauses and fallback wording from those same files (and changing `"legacy behavior"` to `"existing behavior"` in `skills/sdlc-lite/templates/plan.md:17`).
  - Creating `CHANGELOG.md` at repository root in Keep a Changelog format (`## [Unreleased]`) as the sole breaking-change notice (reusable as GitHub Release notes).
  - Creating `tools/migrate-v1.py` (Python standard library only, tested on Python `3.13`, outside `skills/sdlc-lite/`) and `tools/README.md` (sole documentation for the script, including guidance to finish in-progress features before migrating).
  - Validating `tools/migrate-v1.py` on a separate representative V1 test project (dirty-tree refusal, preview accuracy, living root-file path updates across `project-context.md`, `implementation.md`, and `backlog.md` including relative links to migrated feature folders without altering unrelated `features/` mentions, byte-for-byte untouched `features/` and `bugs/` contents with preserved Git history, external `.specs/` warnings and proposed fixes in `AGENTS.md`/`CLAUDE.md`/`.gitignore`, `--apply` leaving external files untouched without consent, `--apply --update-external` updating and staging external files with consent, full staging for `git diff --staged`, no auto-commit, zero deletions).
  - Running `tools/migrate-v1.py` to migrate this repository's remaining `.specs/` files (`project-context.md`, `implementation.md`, and `001-migrate-sdlc-and-remove-legacy/`) to `.sdlc/` and `.sdlc/specs/` as the final `code` task of item `001` (after the user's separate commit removing old features and bugs).
- **Out of scope:**
  - Any legacy compatibility layer inside `skills/sdlc-lite/`, any `.specs/` guard in `SKILL.md`, any migration note in `README.md` or `docs/index.html`, or any script bundled in `skills/sdlc-lite/`.
  - Rewriting text or links inside historical feature or bug artifacts (`features/` and `bugs/`), or special handling for in-progress features.
  - Deleting old features/bugs inside `tools/migrate-v1.py` (the cleanup of old repository specs/bugs is a separate manual commit by the user).
  - Compatibility promises for older Python versions (verified only on the tested Python `3.13` runtime).
  - Three-agent installation alert testing (moved to backlog item `007`, since `skills/sdlc-lite/` remains script-free).
  - Changing workflow stages, splitting `workflow.md` (`002`), merging `feature` and `spec` (`003`), changing template structures or lifecycle states (`004`), or building a general `sdlc` CLI (`007`).
- **Constraints:**
  - Python standard library only; zero external dependencies; tested on Python `3.13` (`feature.md`).
  - `skills/sdlc-lite/` contains no scripts and no migration references; `README.md` and `docs/index.html` contain no migration notes (`feature.md`).
  - `tools/migrate-v1.py` never modifies historical `features/` or `bugs/` file contents, never modifies files outside `.specs/` → `.sdlc/` without explicit separate consent (`--update-external` with `--apply`), never deletes files, and never auto-commits or pushes (`feature.md`, `guidelines/workflow.md`).
  - Workflow stages, template structures (beyond path/legacy updates), and lifecycle states remain unchanged (`feature.md`).

## Decision brief — complete before asking the user to choose

**Verified baseline:** All technical and product decisions for `001` have been explicitly resolved by the user on 2026-12-21: Option A (preview-only by default, `--apply` to execute) with full staging for `git diff --staged` review and no commit; script placed outside the skill at `tools/migrate-v1.py` (documented only in `tools/README.md`); clear position-based separation between living files (all files directly at `.specs/` root updated automatically on `--apply`, including relative links to migrated feature folders; external files updated only with separate `--update-external` consent) and historical artifacts (`features/` and `bugs/` moved via `git mv` with content untouched); `CHANGELOG.md` (`## [Unreleased]`, `SKILL.md` `metadata.version` untouched) as the sole breaking-change notice; backlog items `001` and `007` updated; user removes old repository specs/bugs in a separate commit prior to self-migration; verified on Python `3.13`.

**Feature decision drivers:**
- **Hard constraints (from `feature.md`):**
  1. Zero legacy compatibility rules, `.specs/` guards, migration notes, or executable scripts inside `skills/sdlc-lite/`, `README.md`, or `docs/index.html`.
  2. All documented artifact paths use `.sdlc/` and `.sdlc/specs/` (bugs remain under `.sdlc/bugs/`).
  3. `CHANGELOG.md` (Keep a Changelog, `## [Unreleased]`) at repo root is the sole breaking-change notice, directly reusable for GitHub Release notes.
  4. Standalone stdlib-only Python migration script at `tools/migrate-v1.py` (documented only inside `tools/`, tested on Python `3.13`): preview-only by default, `--apply` moves all tracked `.specs/` files via `git mv`, rewrites old paths (including relative `features/<folder>` links to migrated feature folders) in all living files directly at `.specs/` root (never modifying `features/` or `bugs/` file contents), warns on external `.specs/` occurrences with proposed fixes and updates external files only with separate explicit `--update-external` consent (alongside `--apply`), refuses on dirty Git working tree, stages all applied changes without committing, never deletes files.
  5. Validate `tools/migrate-v1.py` on a separate V1 test project (with and without external-update consent), then run it to migrate this repository's remaining `.specs/` files (`project-context.md`, `implementation.md`, and `001`) as the final `code` task after the user's separate cleanup commit of old specs/bugs.

**Recommendation:** Proceed with the resolved solution (`tools/migrate-v1.py` with position-based living-vs-historical separation, `--apply` + separate `--update-external` opt-in, `tools/README.md`, `CHANGELOG.md`, and clean skill/docs updates).

**Decision requested:** None — all technical and product decisions were resolved by the user on 2026-12-21. This does not approve the Spec.

## Technical solution

**Technical decision:** 2026-12-21 — User selected **Option A (preview-only by default, explicit `--apply` to execute)** with full staging (`git add`, no commit) for `git diff --staged` review, placed outside the skill at `tools/migrate-v1.py` (documented only in `tools/README.md`, advising users to finish in-progress features before migrating), position-based living-vs-historical separation (rewrite `.specs/` paths and relative `features/<folder>` links to migrated feature folders in all living files directly at `.specs/` root; move `features/` and `bugs/` with `git mv` leaving their contents untouched; warn on external `.specs/` files with proposed fixes and update them only with separate `--update-external` consent alongside `--apply`), `CHANGELOG.md` (`## [Unreleased]`, `SKILL.md` `metadata.version` untouched), zero legacy compatibility or migration references in `skills/sdlc-lite/`, `README.md`, or `docs/index.html`, Python `3.13` as the verified runtime, `"legacy behavior"` → `"existing behavior"` in `skills/sdlc-lite/templates/plan.md:17`, and user-executed cleanup of old repository specs/bugs in a separate commit prior to self-migration.

- **Selected solution — Clean skill/docs + `CHANGELOG.md` + standalone `tools/migrate-v1.py` (living-vs-historical separation, Option A with full staging):**
  - **Estimated code impact:** moderate (mechanical edits across 17 documentation/instruction files; new `CHANGELOG.md`; small stdlib-only script + README in `tools/`; self-migration of remaining `.specs/` files).
  - **Affected components:** `README.md`, `docs/index.html`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/commands/*`, `skills/sdlc-lite/guidelines/*`, `skills/sdlc-lite/templates/*`, `CHANGELOG.md` (new), `tools/migrate-v1.py` (new), `tools/README.md` (new), and this repository's remaining `.specs/` → `.sdlc/` files (`project-context.md`, `implementation.md`, and `001-migrate-sdlc-and-remove-legacy/`).
  - **Fit and caveats:** Meets every hard constraint with minimal script complexity and zero risk of corrupting historical feature/bug records. Self-migration (`S001-06`) relies on the pre-migration preconditions (including the user's separate commit removing old specs/bugs and committing planning artifacts + `sdlc-lite-backlog-de-melhorias.md`).
  - **Non-applicable criteria:** Network/API routes, authentication/CSRF, databases, external secrets, agent install-alert testing (moved to `007`), older Python version compatibility, and runtime performance at scale do not apply.
- **Rejected alternatives:**
  - *Bundling the script in `skills/sdlc-lite/scripts/` with a `SKILL.md` guard and README/docs notes:* Rejected by user on 2026-12-21 to keep `skills/sdlc-lite/` completely free of legacy compatibility and scripts.
  - *Interactive `[y/N]` prompt (Option B):* Rejected by user on 2026-12-21 in favor of deterministic preview-by-default + `--apply`.
  - *Rewriting text inside migrated `features/` and `bugs/` artifacts:* Rejected by user on 2026-12-21 because specs are disposable historical records (permanent docs belong to `010`), rewriting them risks corrupting records (including `001`'s own spec), and adds code/test complexity with no efficiency or effectiveness gain.

**Reason for the decision:** Keeps `skills/sdlc-lite/` completely clean of legacy logic and executable scripts, gives V1 users an explicit breaking-change notice (`CHANGELOG.md`), and focuses `tools/migrate-v1.py` strictly on what agents continue reading (living files at `.specs/` root and consented external files) while moving historical specs/bugs intact with preserved Git history.

## Open product questions

None

## Credentials, permissions, and access

None

## Proofs of concept

None

## Requirements

- **S001-01 — Update all documented artifact paths to `.sdlc/` and `.sdlc/specs/`.**
  Update every `.specs/` and `features/` artifact-path reference across `README.md`, `docs/index.html`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/commands/{bug,code,feature,init,plan,review,spec}.md`, `skills/sdlc-lite/guidelines/{poc,quality,review,specification,workflow}.md`, and `skills/sdlc-lite/templates/{project-context,spec}.md` so that:
  - the project artifact directory is `.sdlc/`;
  - feature workflow folders live under `.sdlc/specs/NNN-name/` (and `specs/NNN-name/` in relative directory trees);
  - bug workflow folders remain under `.sdlc/bugs/NNN-name/`.
  Preserve all existing workflow stages, template structures (beyond path and legacy-rule updates), and lifecycle states.
  *Affected consumers:* skill instructions, templates, README, GitHub Pages docs.

- **S001-02 — Remove all SDLC Lite legacy compatibility rules and fallback wording.**
  Remove all 18 identified legacy-format compatibility clauses and fallback branches from `README.md`, `docs/index.html`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/commands/*`, `skills/sdlc-lite/guidelines/*`, and `skills/sdlc-lite/templates/*`:
  - missing `init` preferences preserving legacy behavior (`README.md`, `docs/index.html`, `SKILL.md`, `guidelines/workflow.md`, `commands/review.md`);
  - old validation / redundant approval field normalization (`guidelines/workflow.md`);
  - older Spec/Bug artifacts lacking readiness/credentials/open-decisions sections (`guidelines/workflow.md`, `commands/plan.md`);
  - older Plans without `"Execution waves"` or using task checkboxes (`guidelines/workflow.md`, `guidelines/review.md`, `commands/code.md`, `commands/review.md`);
  - older Features/Bugs without a recorded branch (`guidelines/workflow.md`, `commands/feature.md`, `commands/spec.md`);
  - legacy `code` tasks without declared `Write paths` (`commands/code.md`);
  - legacy `execution.md` entries without decision fields (`guidelines/review.md`, `commands/review.md`).
  Also update `skills/sdlc-lite/templates/plan.md:17` from `"legacy behavior to preserve, if any"` to `"existing behavior to preserve, if any"`.
  Do **not** add any `.specs/` guard in `SKILL.md`, any migration note in `README.md` or `docs/index.html`, or any script inside `skills/sdlc-lite/`.
  *Affected consumers:* skill instructions, templates, README, GitHub Pages docs.

- **S001-03 — Create `CHANGELOG.md` (Keep a Changelog) as the sole breaking-change notice.**
  Create `CHANGELOG.md` at the repository root following the Keep a Changelog format (`# Changelog`, Keep a Changelog reference, `## [Unreleased]` section; leave `skills/sdlc-lite/SKILL.md`'s `metadata.version` untouched in `001` — the release version number is decided at publication). The entry must:
  - explicitly flag the change as a **breaking / incompatible change**;
  - state the exact artifact path changes (`.specs/` → `.sdlc/`, `.specs/features/` → `.sdlc/specs/`, `.specs/bugs/` → `.sdlc/bugs/`) and that all legacy compatibility rules were removed from the skill;
  - state where the one-time migration tool lives (`tools/migrate-v1.py`, documented in `tools/README.md`) and that V1 projects must migrate rather than run mixed `.specs/` and `.sdlc/` directories;
  - be self-contained so the exact same entry text can be used verbatim as the GitHub Release notes.
  *Affected consumers:* V1 users upgrading SDLC Lite; GitHub Release publication.

- **S001-04 — Implement standalone Python migration script (`tools/migrate-v1.py`) and tool documentation (`tools/README.md`).**
  Implement `tools/migrate-v1.py` (outside `skills/sdlc-lite/`) using Python standard library only (verified on Python `3.13`; zero third-party dependencies; no compatibility promises for older Python versions), following the CLI, preconditions, living-vs-historical file separation, external `.specs/` opt-in (`--update-external`), preview-by-default mode, and `--apply` full-staging contract in **Contracts, data, and security** below. Document its usage concisely in `tools/README.md` only, including clear guidance to finish any in-progress features before running the migration.
  *Affected consumers:* repository maintainers and V1 users running the tool directly from `tools/`; self-migration (`S001-06`).

- **S001-05 — Validate `tools/migrate-v1.py` on a separate representative V1 test project.**
  *Dependency:* `S001-04`.
  Execute an isolated verification suite (against temporary Git repositories in `/tmp`, outside this repository, on Python `3.13`) covering every success and failure scenario in **Acceptance and verification criteria** below — verifying that all living files directly at `.specs/` root (`project-context.md`, `implementation.md`, and an additional root file `backlog.md`) have `.specs/` paths and relative `features/<folder>` links to migrated feature folders rewritten without altering unrelated `features/` mentions, `features/` and `bugs/` file contents remain byte-for-byte untouched with preserved Git history, and external `.specs/` references in `AGENTS.md`, `CLAUDE.md`, and `.gitignore` are handled both without consent (`--apply` leaves them untouched and warns) and with separate consent (`--apply --update-external` updates and stages them alongside the folder migration) — proving zero lost artifacts, accurate default preview, clean-tree enforcement, full staging for `git diff --staged`, no auto-commit, and zero file deletions.
  *Affected consumers:* `execution.md` and `review.md` evidence.

- **S001-06 — Migrate this repository's remaining `.specs/` files to `.sdlc/` and `.sdlc/specs/` using `tools/migrate-v1.py` (final `code` task).**
  *Dependency:* `S001-01`, `S001-02`, `S001-03`, `S001-04`, `S001-05`.
  Once the pre-migration preconditions below are met on `feature/001-migrate-sdlc-and-remove-legacy` (including the user's separate commit removing old features `000`, `003`, `004`, `005` and old bugs `001`–`004`), run `python3 tools/migrate-v1.py` (preview) and `python3 tools/migrate-v1.py --apply` (without `--update-external`, because the only external `.specs/` mentions in this repo belong to `CHANGELOG.md`, `tools/`, and `sdlc-lite-backlog-de-melhorias.md` which must remain untouched), inspect `git diff --staged` (verifying `project-context.md`, `implementation.md`, and `001-migrate-sdlc-and-remove-legacy/` moved cleanly, only `project-context.md` and `implementation.md` had path updates, and `001` artifacts' contents were untouched), commit the staged migration as the final task's local commit, verify `git log --follow`, and record the final task's execution entry in `.sdlc/specs/001-migrate-sdlc-and-remove-legacy/execution.md`.
  *Affected consumers:* this repository's `.sdlc/` artifacts (`project-context.md`, `implementation.md`, `specs/001-migrate-sdlc-and-remove-legacy/`).

## Contracts, data, and security

### CLI contract — `tools/migrate-v1.py`

- **Runtime:** Python standard library only; verified on Python `3.13` (no promise of compatibility with older Python versions).
- **Invocation:** `python3 tools/migrate-v1.py [repo_path] [--apply] [--update-external]`
  - `repo_path`: optional path to target repository (defaults to `.`).
  - `--apply`: optional flag. When omitted, runs in read-only preview mode. When provided, migrates `.specs/` → `.sdlc/`, updates path references in all living files directly at `.specs/` root, and stages those changes without committing (leaving historical `features/`/`bugs/` contents and files outside `.specs/` untouched unless `--update-external` is also passed).
  - `--update-external`: optional flag, **separate explicit consent** to also apply and stage the proposed `.specs/` path updates in tracked UTF-8 files outside `.specs/`. Valid only together with `--apply`; passing `--update-external` without `--apply` fails with exit code `2` and zero changes.
- **Exit codes:**
  - `0`: preview completed (default) or migration applied and staged (`--apply` / `--apply --update-external`).
  - `1`: precondition failed (not a Git repo, `.specs/` missing, `.sdlc/` already exists, dirty Git working tree, no tracked files under `.specs/`, or `git` subprocess error).
  - `2`: invalid CLI arguments or invalid flag combination (`--update-external` without `--apply`).

### Preconditions (enforced identically in preview and `--apply`)

1. `git rev-parse --show-toplevel` succeeds inside `repo_path`; all operations target the resolved repository root.
2. `<repo_root>/.specs` exists and is a directory.
3. `<repo_root>/.sdlc` does **not** exist (prevents overwriting or merging into an existing `.sdlc/` directory).
4. `git status --porcelain` at `<repo_root>` is empty (refuses to run if any tracked file is modified/staged or any untracked non-ignored file exists).
5. `git ls-files -z .specs` returns at least one tracked file.

### Move mapping and living-vs-historical separation

- **Move mapping (all tracked files under `.specs/`):**
  - If `src` starts with `.specs/features/`: `dst = ".sdlc/specs/" + src[len(".specs/features/"):]`
  - Otherwise (`src` starts with `.specs/`): `dst = ".sdlc/" + src[len(".specs/"):]`
  - In `--apply` mode, create destination parent directories and move every tracked file via `git mv -- <src> <dst>` (preserving Git rename history). Never call `os.remove`, `os.unlink`, `Path.unlink`, `shutil.rmtree`, or `git rm`. If any gitignored files exist under `.specs/` (`git ls-files --others --ignored --exclude-standard .specs`), leave them untouched and report them in the output.
- **Historical artifacts (files inside subdirectories of `.specs/`, such as `.specs/features/...` and `.specs/bugs/...`):**
  - Moved via `git mv` only; **their content is never modified**.
- **Living files at `.specs/` root (any tracked UTF-8 file directly at `.specs/<file>`, depth 1, such as `project-context.md`, `implementation.md`, `backlog.md`):**
  - Collect the set of migrated feature folder names (`<folder>` from `.specs/features/<folder>/...`).
  - Moved via `git mv` to `.sdlc/<file>`, and updated line-by-line with these deterministic substitutions in order:
    1. `.specs/features/` → `.sdlc/specs/`
    2. `(?<![A-Za-z0-9_.-])\.specs/features(?![A-Za-z0-9_/-])` → `.sdlc/specs`
    3. `.specs/` → `.sdlc/`
    4. `(?<![A-Za-z0-9_.-])\.specs(?![A-Za-z0-9_/-])` → `.sdlc`
    5. For each migrated feature folder name `<folder>`: replace relative `(?<![A-Za-z0-9_./-])(\./)?features/<folder>(?=/|$|[^A-Za-z0-9_.-])` with `\1specs/<folder>` so relative links to migrated feature folders (e.g., `features/001-sample/feature.md` or `./features/001-sample/`) update cleanly while unrelated `features/` mentions (such as `src/features/auth.py` or prose) are never altered.
  - Staged via `git add -- <dst>` after rewriting. Any non-UTF-8 file at `.specs/` root is moved via `git mv` without text modification.
- **In-progress features:** No special handling in the script; `tools/README.md` advises users to finish in-progress features before running the migration.

### External `.specs/` references (living files outside `.specs/`, opt-in with separate consent)

- The script **never modifies** any file outside `.specs/` → `.sdlc/` without explicit separate consent (`--update-external` alongside `--apply`).
- Scan all tracked UTF-8 text files outside `.specs/` (`git ls-files -z` excluding `.specs/...`) using the same four `.specs/` / `.specs/features/` substitutions above (do **not** rewrite bare `features/` outside `.specs/`). Non-UTF-8 files outside `.specs/` are skipped silently.
- **In preview mode (default) and in `--apply` without `--update-external`:**
  - Leave all external files completely untouched.
  - Print a dedicated **"External `.specs` references (outside `.specs/`)"** warning section explaining why each occurrence should be updated and showing the exact proposed line replacement (`<rel_path>:<line_no>: <old_line> -> <new_line>`), plus a clear note that external files were not modified and how to opt in (`--apply --update-external`).
- **In `--apply --update-external` mode:**
  - Apply the shown replacements to each matching external file and stage every modified external file via `git add -- <rel_path>`, leaving all changes (folder moves, living context updates, and external updates) staged together for `git diff --staged` review, without committing.

### Preview and staging output contract

- **Preview output (default):** lists (1) every planned move (`<src> -> <dst>`), noting that historical `features/` and `bugs/` contents are not modified, (2) every planned line-level path update in living files at `.specs/` root (`<dst>:<line_no>: <old_line> -> <new_line>`), (3) any gitignored files under `.specs/`, (4) external `.specs` warnings outside `.specs/` with explanation and proposed line-level fixes (`<rel_path>:<line_no>: <old_line> -> <new_line>`), and (5) summary counts plus the exact `--apply` (folder + living root files only) and `--apply --update-external` (folder + living root + external files) commands.
- **Staging contract (`--apply` / `--apply --update-external`):** after writing rewritten text to each modified file in scope, run `git add -- <path>` for every modified file. Do **not** run `git commit` or `git push`. After execution finishes, `git diff` (unstaged) is empty and `git diff --staged` displays all applied changes ready for review and commit. Without `--update-external`, external files remain untouched and the external warning remains in the output.

### Self-migration preconditions (`S001-06`)

- Verified on 2026-12-21 via `git status --short --ignored`:
  - `sdlc-lite-backlog-de-melhorias.md` is tracked in Git (updated during Spec on 2026-12-21; uncommitted until planning artifacts are committed).
  - `.env.local` and `.idea/` are gitignored (`!!`), so they do not appear in `git status --porcelain` and do not trip the clean-tree guard.
  - The only untracked files are `.specs/features/001-migrate-sdlc-and-remove-legacy/{feature.md,spec.md}` (and later `plan.md`).
- **Required before `S001-06` runs:**
  1. **User cleanup commit (outside `tools/migrate-v1.py`):** the user removes this repository's old features (`000-goal-and-values`, `003-scope-integrity`, `004-optional-backlog-and-pr`, `005-plan-run-with-subagents`) and old bugs (`001`–`004`) in a separate commit on `feature/001-migrate-sdlc-and-remove-legacy` so only `.specs/project-context.md`, `.specs/implementation.md`, and `.specs/features/001-migrate-sdlc-and-remove-legacy/` remain under `.specs/` (full history stays in Git and tags).
  2. **Planning artifacts commit:** commit `sdlc-lite-backlog-de-melhorias.md` and `.specs/features/001-migrate-sdlc-and-remove-legacy/{feature.md,spec.md,plan.md}` on `feature/001-migrate-sdlc-and-remove-legacy` before running `S001-06`.
  3. **Prior `code` task commits:** all preceding `code` tasks (`S001-01`–`S001-05`, including `CHANGELOG.md`, `tools/migrate-v1.py`, `tools/README.md`, and their `execution.md` entries) end in local per-task commits per `commands/code.md`.
  4. **Clean-tree check:** before invoking `tools/migrate-v1.py`, `S001-06` verifies `git status --porcelain` is empty; no modified or untracked files remain at repo root or under `.specs/`.

### Security and boundaries

- `skills/sdlc-lite/` remains purely Markdown instructions/templates plus `agents/openai.yaml`; no scripts directory or migration references are added inside `skills/sdlc-lite/`.
- `tools/migrate-v1.py` operates strictly inside the resolved Git repository root, uses `subprocess.run([...], shell=False)` with `--` separators for all `git` calls, never modifies historical `features/` or `bugs/` file contents, never modifies files outside `.specs/` → `.sdlc/` without explicit separate consent (`--update-external` with `--apply`), never deletes files, and requires no credentials, network access, or external packages.

## Acceptance and verification criteria

- **Success — Documentation & instructions (`S001-01`, `S001-02`):**
  - Given the updated `README.md`, `docs/index.html`, and `skills/sdlc-lite/`:
    - grep for `\.specs` and `features/` across `README.md`, `docs/index.html`, and `skills/sdlc-lite/` returns zero artifact-path references;
    - grep for `migrate-v1` and `tools/` across `README.md`, `docs/index.html`, and `skills/sdlc-lite/` returns zero migration references;
    - all 18 baseline legacy-format compatibility clauses (missing `init` preferences preserving legacy behavior, old validation field normalization, older Spec/Bug missing readiness/credentials/open-decisions sections, older Plans without `"Execution waves"` or with task checkboxes, older Features/Bugs without a recorded branch, legacy `code` tasks without declared `Write paths`, legacy `execution.md` entries without decision fields) are verified removed by diff inspection and targeted phrase checks; any incidental word occurrence (if any) is verified not to be a legacy-format compatibility rule or fallback branch;
    - `skills/sdlc-lite/templates/plan.md:17` reads `"existing behavior to preserve, if any"`;
    - no `scripts/` directory or executable script exists under `skills/sdlc-lite/`.
  - *Test:* targeted grep checks and manual consistency, link, and diff review across `README.md`, `docs/index.html`, and `skills/sdlc-lite/`.

- **Success — Breaking-change notice (`S001-03`):**
  - Given `CHANGELOG.md` at the repository root, when inspected against Keep a Changelog structure and `S001-03`, then it uses `## [Unreleased]`, clearly marks the breaking/incompatible change, lists the `.specs/` → `.sdlc/` and `features/` → `specs/` path changes and legacy-rule removal, points to `tools/migrate-v1.py` and `tools/README.md`, is self-contained for verbatim reuse as GitHub Release notes, and `skills/sdlc-lite/SKILL.md` keeps `metadata.version` unchanged.
  - *Test:* manual review of `CHANGELOG.md`, `SKILL.md` frontmatter check, and link check to `tools/migrate-v1.py` / `tools/README.md`.

- **Success — Migration script preview, living-vs-historical separation, and external opt-in (`S001-04`, `S001-05`):**
  - Given a clean temporary V1 Git repository on Python `3.13` containing living root files `.specs/project-context.md`, `.specs/implementation.md`, and `.specs/backlog.md` (with `.specs/` references, `.specs/features/001-sample/` references, a relative link `features/001-sample/feature.md`, and an unrelated `src/features/auth.py` mention), historical files `.specs/features/001-sample/{feature,spec,plan,execution,review}.md` (with `.specs/` and `.specs/features/` mentions that must NOT be rewritten) and `.specs/bugs/001-fix/{bug,execution,review}.md` (with `.specs/` mentions that must NOT be rewritten), **and** tracked external files `AGENTS.md`, `CLAUDE.md`, and `.gitignore` each containing `.specs/` references:
    1. **Preview (default):** When running `python3 tools/migrate-v1.py <tmp_repo>`, then exit code is `0`, stdout lists every planned `git mv`, lists planned line-level path updates **only** for living files at `.specs/` root (`.sdlc/project-context.md`, `.sdlc/implementation.md`, `.sdlc/backlog.md`, including the relative `features/001-sample/feature.md` → `specs/001-sample/feature.md` update and excluding `src/features/auth.py` and `features/`/`bugs/` files), **and** warns on every external `.specs/` occurrence in `AGENTS.md`, `CLAUDE.md`, and `.gitignore` with explanation and proposed line-level fix; `git status --porcelain` remains empty; and `.specs/` plus all external files are unchanged.
    2. **Apply without external consent (`--apply`):** When running `python3 tools/migrate-v1.py <tmp_repo> --apply`, then exit code is `0`, every tracked file under `.specs/` is moved to `.sdlc/` (with `.specs/features/` → `.sdlc/specs/`), all three living root files (`.sdlc/project-context.md`, `.sdlc/implementation.md`, `.sdlc/backlog.md`) have their `.specs/`, `.specs/features/`, and relative `features/001-sample/` paths updated to `.sdlc/`, `.sdlc/specs/`, and `specs/001-sample/` while `src/features/auth.py` remains unchanged, **all `features/` and `bugs/` files have byte-for-byte identical contents** to before the migration, `git diff` (unstaged) is empty, `git diff --staged` shows the folder renames and living root-file updates ready for commit, `AGENTS.md`, `CLAUDE.md`, and `.gitignore` remain **completely unmodified** (`git diff --staged -- AGENTS.md CLAUDE.md .gitignore` is empty) while the external warning remains in stdout, `git rev-list --count HEAD` is unchanged (no commit created), after committing `git log --follow -- .sdlc/specs/001-sample/feature.md` preserves prior history, and zero files were deleted.
    3. **Apply with external consent (`--apply --update-external`):** Given a fresh copy of the same V1 test repository, when running `python3 tools/migrate-v1.py <tmp_repo> --apply --update-external`, then exit code is `0`, all `.specs/` files move and living root files update identically to (2) while `features/` and `bugs/` contents stay byte-for-byte identical, **and** `AGENTS.md`, `CLAUDE.md`, and `.gitignore` have their `.specs/` references updated to `.sdlc/` (and `.specs/features/` to `.sdlc/specs/`) and staged (`git diff` unstaged is empty; `git diff --staged` includes folder moves, living root-file updates, and external file updates), `git rev-list --count HEAD` is unchanged (no commit created), and zero files were deleted.
  - *Test:* isolated Python `3.13` test run against temporary Git repos in `/tmp`.

- **Failure / boundary — Migration script guards (`S001-04`, `S001-05`):**
  - Given the same V1 test repository when:
    1. a tracked file is modified (unstaged or staged) or an untracked non-ignored file exists; OR
    2. `.sdlc/` already exists at repo root; OR
    3. `.specs/` does not exist at repo root; OR
    4. target path is not a Git repository; OR
    5. `--update-external` is passed without `--apply`;
    when running `tools/migrate-v1.py`, then exit code is non-zero (`1` for preconditions, `2` for invalid flag combination), stderr explains the exact blocker, and zero files or Git index entries are modified.
  - *Test:* isolated Python `3.13` test cases in `/tmp`.

- **Integration — Self-migration (`S001-06`):**
  - Given this repository on `feature/001-migrate-sdlc-and-remove-legacy` after the user's separate commit removing old features/bugs (`000`, `003`, `004`, `005`, bugs `001`–`004`) and with `git status --porcelain` empty (planning artifacts, `sdlc-lite-backlog-de-melhorias.md`, and `S001-01`–`S001-05` committed), when running `python3 tools/migrate-v1.py` and then `python3 tools/migrate-v1.py --apply` (without `--update-external`), then `.specs/project-context.md`, `.specs/implementation.md`, and `.specs/features/001-migrate-sdlc-and-remove-legacy/` move to `.sdlc/` and `.sdlc/specs/001-migrate-sdlc-and-remove-legacy/`, only `.sdlc/project-context.md` and `.sdlc/implementation.md` have path updates, `001`'s artifact contents remain byte-for-byte intact, external `.specs/` mentions (`CHANGELOG.md`, `tools/`, `sdlc-lite-backlog-de-melhorias.md`) are warned and left untouched, `git diff --staged` is clean, zero files are lost, and `git log --follow` is intact after the task commit.
  - *Test:* real execution on this repository in the final `code` task, verified with `git status`, `git diff --staged`, and `git log --follow`.

**Applicable gate:** Isolated Python `3.13` verification suite for `tools/migrate-v1.py` (stdlib only, run on temporary V1 repos in `/tmp`), targeted grep and diff checks for `.specs`, `features/`, `migrate-v1`, and all 18 legacy compatibility clauses across `README.md`, `docs/index.html`, and `skills/sdlc-lite/`, `git diff --staged` + `git log --follow` check on self-migration, and manual consistency, link, and diff review per `.specs/project-context.md` and `.specs/implementation.md`.

## Decisions and history

- 2026-12-21 — Initial decision brief and proposed Spec drafted with a bundled migration script (`skills/sdlc-lite/scripts/migrate.py`), `SKILL.md` guard, README/docs notes, and three-agent install alert test.
- 2026-12-21 — User selected Option A (preview-only by default, `--apply` to execute) with staging adjustment (stage `git mv` and updated files via `git add` without committing, reviewable via `git diff --staged`) and approved `"legacy behavior"` → `"existing behavior"` in `skills/sdlc-lite/templates/plan.md`.
- 2026-12-21 — User refined scope of `001`: `skills/sdlc-lite/` carries zero legacy compatibility and no scripts (`SKILL.md` guard, README/docs migration notes, and three-agent install alert test removed — install alert test moves to `007`); the migration script moves outside the skill to `tools/migrate-v1.py` (documented only in `tools/README.md`).
- 2026-12-21 — Six Spec/Feature refinements applied per user review (kept `Status: proposed`):
  1. Added `sdlc-lite-backlog-de-melhorias.md` alignment for items `001` and `007` (subsequently applied directly during Spec per user authorization).
  2. Added `S001-03` for root `CHANGELOG.md` (Keep a Changelog format) as the sole breaking-change notice, reusable verbatim as GitHub Release notes; opened **Q1** due to existing Git tag `v2.0.0`.
  3. Verified repository tracking state (`sdlc-lite-backlog-de-melhorias.md` is tracked; `.env.local` and `.idea/` are gitignored) and documented the explicit clean-tree precondition before `S001-06`.
  4. Added external `.specs/` reference detection (`AGENTS.md`, `CLAUDE.md`, `.gitignore`, etc.) to `tools/migrate-v1.py` preview and V1 test scenarios.
  5. Narrowed legacy-removal verification from broad isolated-word bans to the 18 actual legacy-format compatibility clauses and fallback branches.
  6. Removed the unverified Python `3.9+` compatibility promise; pinned verification to Python `3.13` (`3.13.3` on host).
- 2026-12-21 — Two targeted updates applied per user review (kept `Status: proposed`):
  1. Revised external `.specs/` handling to preview warning + explanation + proposed line-level fix + separate explicit opt-in (`--update-external` alongside `--apply`) that updates and stages external files without committing; updated boundary rule to "never modify outside `.specs/` without explicit consent"; added without-consent and with-consent scenarios (plus `--update-external` without `--apply` guard) to `S001-05`.
  2. Closed **Q1** per user decision: `CHANGELOG.md` uses `## [Unreleased]` and `skills/sdlc-lite/SKILL.md` keeps `metadata.version` untouched in `001` (release version decided at publication). `Open product questions` is `None`.
- 2026-12-21 — Updated `sdlc-lite-backlog-de-melhorias.md` (items `001` and `007`) directly during Spec per user authorization, renumbering requirements to `S001-01`–`S001-06`.
- 2026-12-21 — Final Spec, Feature, and backlog (`001` only) refinement per user review (kept `Status: proposed`):
  1. Separated living files from historical artifacts in `tools/migrate-v1.py`: `.specs/project-context.md` and `.specs/implementation.md` have `.specs/` and `.specs/features/` path references rewritten on `--apply`; historical `features/` and `bugs/` artifacts are moved via `git mv` with contents completely untouched (removed text-rewriting rules, binary-file handling, and ID/link-rewriting criteria for `features/`/`bugs/`); external living files continue to require separate `--update-external` consent; `tools/README.md` advises finishing in-progress features before migrating.
  2. Added user's separate commit removing this repository's old features (`000`, `003`, `004`, `005`) and old bugs (`001`–`004`) as a precondition for `S001-06`, so self-migration moves only `project-context.md`, `implementation.md`, and `001-migrate-sdlc-and-remove-legacy/` while `tools/migrate-v1.py` continues never deleting anything.
  3. Updated item `001` in `sdlc-lite-backlog-de-melhorias.md` (no other items touched), removed leftover "manual cleanup" wording in `spec.md`, and aligned all requirement ID references in `Decisions and history` to `S001-01`–`S001-06`.
- 2026-12-21 — Two targeted refinements applied to Spec, Feature, and backlog item `001` (kept `Status: proposed`):
  1. Changed the living-file criterion inside `.specs/` from name-based (`project-context.md`, `implementation.md`) to position-based: any tracked UTF-8 file directly at `.specs/` root (depth 1, e.g., `project-context.md`, `implementation.md`, `backlog.md`) is treated as living and updated on `--apply`; files inside subdirectories (`features/`, `bugs/`) remain historical and are moved untouched. Added `.specs/backlog.md` as a third living root file in `S001-05`'s V1 test project.
  2. Added rule 5 for living files at `.specs/` root to rewrite relative `features/<folder>` (and `./features/<folder>`) links pointing to migrated feature folders to `specs/<folder>` (preserving `./`), without altering unrelated `features/` mentions such as `src/features/auth.py` or prose; aligned `S001-05` test assertions and item `001` of `sdlc-lite-backlog-de-melhorias.md`.
