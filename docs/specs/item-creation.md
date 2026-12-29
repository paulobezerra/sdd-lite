# Item creation

## Purpose

`sdlc new <spec|bug|change>` allocates an ID, creates the branch, and scaffolds the first file of an item, from free text or from a backlog item.

## Requirements

### Requirement: ID allocation

The tool SHALL use the next free three-digit number across specs, bugs, and changes in the working tree and in local and `origin` branches, or a given `--id` of 1 to 16 letters, digits, `_`, `-`, `.`, never reformatted.

#### Scenario: Invalid ID

- WHEN `--id a..b` is passed
- THEN it is refused with the accepted format

#### Scenario: ID taken

- WHEN the given ID already has a folder here or on a branch
- THEN it is refused, naming the branch when the folder is only there

### Requirement: Branch and scaffold

With `--apply` the tool SHALL fetch `origin`, create `feature/`, `fix/`, or `change/<ID>[-slug]` (or `--branch-name`) from `origin/<base>`, and write `spec.md`, `bug.md`, or the change record's `execution.md`; a spec also refreshes `.sdlc/index.md`. A clean working tree is not required.

#### Scenario: Spec

- WHEN `sdlc new spec export --apply` runs
- THEN the branch, `.sdlc/specs/NNN-export/spec.md` with status `proposed`, and the index row exist

#### Scenario: Git refuses

- WHEN Git cannot switch branches because of local changes
- THEN Git's own error is shown and nothing is created

### Requirement: Creation refusals

The tool SHALL refuse, before creating anything, a spec or bug with no slug, a slug that is not lowercase kebab-case, an existing folder or branch, an unreachable `origin`, or a base branch that does not exist after the fetch.

#### Scenario: Branch exists

- WHEN the branch to create already exists
- THEN the command is refused with `Branch already exists`

### Requirement: Base branch

The base SHALL be `--base` or else the `origin/<branch>` declared in the project context; with neither, the command is refused so the agent asks the user.

#### Scenario: Undeclared base

- WHEN the context declares no integration branch and no `--base` is given
- THEN the command is refused asking for `--base`

### Requirement: Related items

`--relates-to` SHALL write a `Relates to:` header with the listed IDs and refuse an ID that matches no item folder.

#### Scenario: Unknown relation

- WHEN `--relates-to 999` is passed and there is no item 999
- THEN nothing is created

### Requirement: Creation from a backlog item

`sdlc new spec|bug --from-backlog <Key or front/item>` SHALL take slug and ID from the item (its `Key`, else the next free number), link the artifact to it, and write the item's `ID` line.

#### Scenario: By key

- WHEN `--from-backlog CHECKOUT-01` names one item
- THEN the spec or bug is created with that ID and the item gains `- **ID:** CHECKOUT-01`

### Requirement: Backlog refusals

Creation from the backlog SHALL be refused, before any change, for a slug or `--id` given with it, a change record, an unknown `Key`, front, or item, a `Key` in several items (all named), an item that already has an ID here or on a known branch, an item missing from the front on `origin/<base>`, or an invalid front.

#### Scenario: Front not on base

- WHEN the item exists only in the local front file
- THEN it is refused asking to put the front on the base branch first
