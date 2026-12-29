# Bundled CLI contract

## Purpose

The rules common to every subcommand of `scripts/sdlc.py`, the standard-library Python tool the skill's procedures call for mechanical steps (`new`, `backlog`, `list`, `check`, `state`, `evidence`, `round`, `archive`), and the `--json` contract an extension (a runner, a dashboard, an editor plugin) may rely on to read SDLC Lite state without parsing Markdown. The frozen statuses, headers, and paths are defined in [workflow.md](../../skills/sdlc-lite/guidelines/workflow.md), which stays their source of truth.

## Requirements

### Requirement: Read-only by default

Mutating subcommands (`new`, `list`, `state`, `evidence`, `round`, `archive`) SHALL only preview unless `--apply` is passed; `check` and `backlog` never write.

#### Scenario: Dry run

- WHEN `sdlc new spec export` runs without `--apply`
- THEN the ID, branch, and folder are reported and no file, branch, or commit is created

### Requirement: Output and exit codes

Each subcommand SHALL print text, or with `--json` an object with the envelope below; it exits 0 on success and 1 on a refusal or failed check, with the errors on standard error in text mode. In JSON mode the object goes to standard output.

- `schema_version`: `1`
- Envelope: `schema_version` (integer), `ok` (boolean), `command` (string)

#### Scenario: Success in JSON

- WHEN a subcommand succeeds with `--json`
- THEN the output carries the envelope with `ok: true`, and the exit code is 0

### Requirement: Refusals

A refused command SHALL carry `ok: false` and an `errors` list whose entries are all objects with `code` and `message`, exit with code 1, and change no file. A refusal that has only a message uses the code `REFUSED`; findings of `check` and of an invalid backlog front keep their own codes and add `artifact` and, for file structure findings, `line`. Codes other than `REFUSED` are not listed here, and messages are prose that MUST NOT be matched by a consumer.

- Refusal: `schema_version` (integer), `ok` (boolean), `command` (string), `errors` (list)
- Refusal entry: `code` (string), `message` (string)
- Check finding: `code` (string), `artifact` (string), `message` (string)
- Structure finding: `code` (string), `artifact` (string), `line` (integer), `message` (string)

#### Scenario: Refusal in JSON

- WHEN `sdlc check 999 --json` names no item
- THEN the output carries `ok: false` and one error with `code: REFUSED` and a `message`, and the exit code is 1

### Requirement: Compatibility

Within one `schema_version` a contracted field MUST NOT be removed, renamed, or retyped; doing any of these raises the version. Adding a field keeps it, so a consumer SHALL ignore fields it does not know. Guaranteed fields cover `check`, `backlog`, and `list` without `--apply`; the fields of `new`, `state`, `evidence`, `round`, `archive`, and `list --apply` beyond the envelope and refusals are not guaranteed.

#### Scenario: New field

- WHEN a later release adds a field to a `list` item
- THEN `schema_version` stays the same and a consumer that ignores the field keeps working

### Requirement: List fields

`list --json` without `--apply` SHALL report every spec, and every bug with `--include-bugs`; `--status` filters them. Change records are not listed. `link` is the artifact path relative to `.sdlc/`, `front` is `-` when the item has none, and `status` is `unknown` when the artifact has none.

- `list` payload: `schema_version` (integer), `ok` (boolean), `command` (string), `applied` (boolean), `changed` (boolean), `index_path` (string), `items` (list)
- `list` item: `kind` (string), `id` (string), `title` (string), `status` (string), `front` (string), `link` (string), `relates_to` (list)

#### Scenario: Reading state without Markdown

- WHEN a consumer runs `list --json` and then `check <id> --json` for an item
- THEN it has the item's status and whether it is valid without opening a Markdown file

### Requirement: Check fields

`check <target> --json` SHALL report the artifacts it validated and its findings, on success and on failure; `ok` is false when `errors` is not empty. `errors` and `warnings` hold check findings, or structure findings for a backlog front or documentation file, which reports no artifacts. Findings about the format of a `.sdlc/` artifact (structure, leftover template markers, items) are structure findings; on approved items and in rounds they are reported in `warnings`, which therefore may be filled outside round mode. An artifact's `kind` is one of the artifact kinds below, and its `path` is relative to the project root.

- Artifact kinds: `spec`, `plan`, `bug`, `review`, `execution`, `pr`, `poc`, `project-context`, `implementation`

- `check` payload: `schema_version` (integer), `ok` (boolean), `command` (string), `target` (string), `stage` (string or null), `round` (boolean), `artifacts` (list), `errors` (list), `warnings` (list)
- `check` artifact: `kind` (string), `path` (string), `status` (string or null), `approved_commit` (string or null), `blocked` (string or null), `return_to` (string or null), `ready_for_approval` (boolean), `readiness_blockers` (list), `relates_to` (list)

#### Scenario: Finding in an artifact

- WHEN an approved spec has no `Approved commit`
- THEN `check --json` reports `ok: false`, the spec's `status`, and a finding with its `code`, `artifact`, and `message`

### Requirement: Backlog fields

`backlog --json` SHALL report the fronts, and `backlog <front> --json` one front's items. The `state` of a front and of an item is one of the values below. `warnings` is a list of strings.

- Front states: `active`, `finished`
- Backlog item states: `no spec or bug`, `in progress`, `delivered`, `missing`

- `backlog` payload: `schema_version` (integer), `ok` (boolean), `command` (string), `fronts` (list), `warnings` (list)
- `backlog` front: `front` (string), `state` (string), `items` (integer)
- `backlog <front>` payload: `schema_version` (integer), `ok` (boolean), `command` (string), `front` (string), `state` (string), `items` (list), `warnings` (list)
- `backlog <front>` item: `name` (string), `key` (string or null), `id` (string or null), `state` (string)

#### Scenario: Item without work

- WHEN a front item has no spec or bug
- THEN its `id` is null and its `state` is `no spec or bug`

### Requirement: Frozen statuses, headers, and paths

The values a consumer reads SHALL be the frozen ones below; changing or removing one raises `schema_version`.

- `spec.md` status: `proposed`, `decision pending`, `approved`, `blocked`, `cancelled`
- `plan.md` status: `open`, `approved`, `blocked`, `cancelled`
- `bug.md` status: `open`, `approved`, `blocked`, `cancelled`
- `review.md` status: `open`, `corrections pending`, `complete`
- `review.md` result: `pass`, `changes_requested`, `blocked`
- `review.md` self-review: `yes`, `no`, `unknown`
- `execution.md` status: `PENDING`, `SUCCESS`
- POC status: `proposed`, `authorized`, `declined`, `concluded`
- Return stages: `spec`, `plan`, `bug`, `code`, `review`
- `spec.md` headers: `ID`, `Status`, `Date`, `Branch`
- `plan.md` headers: `Spec`, `Date`, `Status`
- `bug.md` headers: `ID`, `Status`, `Date`, `Branch`
- `review.md` headers: `Source`, `Date`, `Status`, `Result`, `Self-review`, `Verdict`
- `execution.md` headers: `ID`, `Mode`, `Status`
- Optional headers: `Approved commit`, `Blocked`, `Return to`, `Relates to`, `Origin`
- `review.md` marker: `Pending round: N`
- Item folders: `.sdlc/specs/`, `.sdlc/bugs/`, `.sdlc/changes/`
- Artifact files: `spec.md`, `plan.md`, `bug.md`, `review.md`, `execution.md`, `pr.md`
- Tool paths: `.sdlc/backlog/<front>.md`, `.sdlc/index.md`
- Other paths: `.sdlc/specs/<item>/pocs/POC-NN-slug.md`, `.sdlc/specs/<item>/pr.md`

#### Scenario: Status of an approved spec

- WHEN a consumer reads an approved spec through `check --json`
- THEN its `status` is `approved` and `approved_commit` holds the commit

### Requirement: Archive

`archive` SHALL be the only subcommand that removes an item: it tags the commit that holds it as `archive/<type>/<id|slug>` and removes it in one local commit, never pushed. No other subcommand deletes a file, branch, or tag, apart from undoing what its own refused run created. The tag keeps the ID reserved and references to it valid.

#### Scenario: Archiving a delivered spec

- WHEN `sdlc archive spec 003 --apply` runs on a delivered, committed spec
- THEN its tag exists, one commit removes its folder and index row, and `new` does not reuse `003`

### Requirement: Usage errors

An unknown subcommand, a missing argument, or an invalid choice SHALL be refused with a usage message and exit code 2.

#### Scenario: Invalid stage

- WHEN `sdlc check x --stage deploy` runs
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
