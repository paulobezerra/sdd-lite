# SDLC Lite Migration Tools

Standalone one-time utilities for migrating existing SDLC Lite V1 repositories. These tools live outside `skills/sdlc-lite/` and are not installed with the skill.

## `migrate-v1.py`

Migrates a repository from the V1 artifact layout (`.specs/` and `.specs/features/`) to the `.sdlc/` layout (`.sdlc/` and `.sdlc/specs/`, keeping bugs under `.sdlc/bugs/`).

- **Runtime:** Python standard library only (verified on Python 3.13; no third-party dependencies).
- **Before you migrate:** Finish any in-progress features before running this script. Historical files under `.specs/features/` and `.specs/bugs/` are moved via `git mv` with their contents left untouched.

### Preconditions

The script enforces all preconditions in both preview and apply modes:

1. Target path is inside a Git repository.
2. `<repo_root>/.specs/` exists as a directory with at least one tracked file.
3. `<repo_root>/.sdlc/` does not already exist.
4. `git status --porcelain` is completely clean (no modified, staged, or untracked non-ignored files).

### Usage

Preview the migration without changing any files (default):

```bash
python3 tools/migrate-v1.py [repo_path]
```

Apply the folder migration and update living files directly at `.specs/` root (`project-context.md`, `implementation.md`, `backlog.md`, etc.) while leaving historical `features/`/`bugs/` contents and files outside `.specs/` untouched:

```bash
python3 tools/migrate-v1.py [repo_path] --apply
```

Apply the migration **and** update tracked UTF-8 files outside `.specs/` (such as `AGENTS.md`, `CLAUDE.md`, or `.gitignore`) that reference `.specs`:

```bash
python3 tools/migrate-v1.py [repo_path] --apply --update-external
```

### What it changes and stages

- **Moves:** Moves every tracked file under `.specs/` via `git mv` (`.specs/features/...` → `.sdlc/specs/...`; all other `.specs/...` → `.sdlc/...`), preserving Git rename history. Gitignored files under `.specs/` are left untouched and reported.
- **Living files at `.specs/` root (depth 1):** Rewrites `.specs/`, `.specs/features/`, and relative `features/<folder>` / `./features/<folder>` links pointing to migrated feature folders, without altering unrelated `features/` mentions (such as `src/features/auth.py`). Non-UTF-8 files are moved untouched.
- **Historical artifacts (`.specs/features/`, `.specs/bugs/`):** Moved via `git mv` only; contents are never modified.
- **External tracked files (outside `.specs/`):** Warned with exact proposed line replacements by default and on `--apply`; modified and staged only when `--update-external` is explicitly passed alongside `--apply`.
- **Safety:** Never deletes files, never creates a commit, and never pushes. All applied changes are staged so you can inspect everything before committing:

```bash
git diff --staged
```

### Exit codes

- `0`: Preview completed, or migration applied and staged.
- `1`: Precondition failed or `git` error.
- `2`: Invalid CLI arguments or `--update-external` used without `--apply`.
