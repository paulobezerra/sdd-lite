# Changelog

All notable changes to SDD Lite are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

> **Breaking / Incompatible Change:** SDD Lite now stores all project artifacts under `.sdd/` and `.sdd/specs/` and no longer carries legacy compatibility rules or automatic fallbacks for V1 `.specs/` repositories. Existing V1 projects **must migrate** before using this version rather than running mixed `.specs/` and `.sdd/` directories.

### Changed

- **Stateless project context:** `project-context.md` and `implementation.md` hold only stable facts; the "Current state and known risks" section is gone from the template and from `init`, and `init` is no longer suggested after each feature. `sdd new` and `sdd check` now refuse (non-zero, no writes) when either file is missing, so `init` is the mandatory first command and the only one that runs without them. Updated `README.md` and `docs/index.html`.
- **Artifact directory layout (breaking):**
  - `.specs/` → `.sdd/`
  - `.specs/features/` → `.sdd/specs/`
  - `.specs/bugs/` → `.sdd/bugs/`
- Updated all skill instructions, templates, `README.md`, and `docs/index.html` to use `.sdd/`, `.sdd/specs/`, and `.sdd/bugs/`.

### Removed

- **All legacy compatibility rules (breaking):** Removed every legacy-format compatibility rule and fallback branch from `skills/sdd-lite/`, `README.md`, and `docs/index.html` (missing `init` preferences preserving legacy behavior, old validation/approval field normalization, older specs/bugs missing readiness or credentials sections, older plans without `Execution waves` or using task checkboxes, older features/bugs without a recorded branch, legacy `code` tasks without declared `Write paths`, and legacy `execution.md` entries without decision fields).

### Added

- Standalone one-time V1 migration utility outside the skill: [`tools/migrate-v1.py`](tools/migrate-v1.py) (Python standard library only, verified on Python 3.13) and its usage guide [`tools/README.md`](tools/README.md).

### Migrating from V1

Existing V1 repositories using `.specs/` must migrate once using [`tools/migrate-v1.py`](tools/migrate-v1.py) (see [`tools/README.md`](tools/README.md) for full details) instead of running mixed `.specs/` and `.sdd/` directories. Finish any in-progress features before migrating and start from a clean Git working tree:

```bash
# 1. Preview all planned moves, living root-file updates, and external .specs references (read-only)
python3 tools/migrate-v1.py

# 2. Apply folder moves (git mv) and update living files directly at .specs/ root
python3 tools/migrate-v1.py --apply

# Optional: also update and stage tracked files outside .specs/ (e.g., AGENTS.md, CLAUDE.md, .gitignore)
python3 tools/migrate-v1.py --apply --update-external

# 3. Inspect all staged changes before committing
git diff --staged
```

Historical artifacts under `.specs/features/` and `.specs/bugs/` are moved via `git mv` with their contents untouched. The script never deletes files and never commits or pushes automatically.
