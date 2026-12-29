# V1 layout migration

## Purpose

`tools/migrate-v1.py`, a one-time tool kept outside the installed skill, moves a repository from the `.specs/` layout to `.sdlc/`.

## Requirements

### Requirement: Preview by default

The script SHALL report planned moves and line rewrites without changing anything unless `--apply` is passed.

#### Scenario: Preview

- WHEN `python3 tools/migrate-v1.py <repo>` runs
- THEN the plan and next commands are printed

### Requirement: Preconditions

It SHALL exit 1 unless the path is in a Git repository with a clean tree, a `.specs/` directory with tracked files, and no `.sdlc/`.

#### Scenario: Dirty tree

- WHEN there are uncommitted or untracked files
- THEN it stops with an error

### Requirement: Migration

With `--apply` it SHALL `git mv` tracked files (`features/` to `specs/`), rewrite paths only in files directly under `.specs/`, leave historical contents and ignored files untouched, stage the result, and MUST NOT commit, push, or delete.

#### Scenario: Historical files

- WHEN a file under `features/` mentions `.specs`
- THEN it is moved with its content unchanged

### Requirement: External references

Tracked UTF-8 files outside `.specs/` that reference it SHALL only be reported unless `--update-external` is passed together with `--apply`.

#### Scenario: Flag without apply

- WHEN `--update-external` is passed alone
- THEN it exits 2 with a usage error
