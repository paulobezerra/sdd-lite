# Bundled CLI contract

## Purpose

The rules common to every subcommand of `scripts/sdd.py`, the standard-library Python tool the skill's procedures call for mechanical steps (`new`, `backlog`, `list`, `check`, `state`, `evidence`, `round`).

## Requirements

### Requirement: Read-only by default

Mutating subcommands (`new`, `list`, `state`, `evidence`, `round`) SHALL only preview unless `--apply` is passed; `check` and `backlog` never write.

#### Scenario: Dry run

- WHEN `sdd new spec export` runs without `--apply`
- THEN the ID, branch, and folder are reported and no file, branch, or commit is created

### Requirement: Output and exit codes

Each subcommand SHALL print text, or with `--json` an object with `schema_version: 1`, `ok`, and `command`; it exits 0 on success and 1 on a refusal, with the errors on standard error in text mode.

#### Scenario: Refusal in JSON

- WHEN a subcommand is refused with `--json`
- THEN the output carries `ok: false` and an `errors` list, and the exit code is 1

### Requirement: Usage errors

An unknown subcommand, a missing argument, or an invalid choice SHALL be refused with a usage message and exit code 2.

#### Scenario: Invalid stage

- WHEN `sdd check x --stage deploy` runs
- THEN the usage and the invalid choice are printed and nothing is read or written

### Requirement: Project root containment

The tool SHALL work inside `--root` (default: the current directory) and MUST refuse a root that is not a directory and any path or symlink that resolves outside it.

#### Scenario: Escaping symlink

- WHEN a target resolves outside the root through a symlink
- THEN the command is refused as escaping the project root

### Requirement: Git execution

Git SHALL be run only with a fixed argument list and no shell; branch and ref names are checked against an allowlist first, and a command that needs a repository refuses a directory that is not one.

#### Scenario: Unsafe branch name

- WHEN `--branch-name "a..b"` is passed
- THEN the command is refused as an unsafe branch or ref name
