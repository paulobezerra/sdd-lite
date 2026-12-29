# Backlog fronts

## Purpose

`sdlc-lite backlog` shapes optional fronts of work, one file per front in `.sdlc/backlog/<front>.md` (objective plus ordered items), and shows where each item stands.

## Requirements

### Requirement: Front shaping

The backlog command SHALL create or extend only the front asked for, from the request or any readable source, changing only what was asked; it MUST NOT record status, write `ID` lines, or remove items, and it says what it could not read instead of inventing it.

#### Scenario: New front

- WHEN the user describes work for a front that does not exist
- THEN the file is created from the template with the objective and the items in the order to be done

### Requirement: Item keys

A task identifier from the source SHALL be kept as the item's `Key`; when there is none the command asks once whether to number the items with the front's prefix.

#### Scenario: Source without identifiers

- WHEN items come from plain notes
- THEN the user is asked whether to write `<PREFIX>-01`, `<PREFIX>-02`, with yes recommended

### Requirement: Structure validation

`sdlc check <front file>` SHALL report each structural problem with line and reason: missing or empty title, Objective, or Items; another `##` or `###` line, also inside a block or comment; an item name that is not kebab-case or is repeated; a misplaced, empty, invalid, or repeated `Key` or `ID`; an unclosed code block or comment; a file that is not UTF-8. The prose is not judged.

#### Scenario: Duplicate key

- WHEN two items have the same `Key`
- THEN check fails naming the line and the item that already uses it

#### Scenario: Stage flag

- WHEN `--stage` or `--round` is passed with a front file
- THEN the command is refused

### Requirement: Publishing a front

After a change that passes the check, the command SHALL offer to commit and push only that file, and MUST NOT do either without the user's explicit OK.

#### Scenario: No OK

- WHEN the user does not accept
- THEN nothing is committed or pushed

### Requirement: Front view

`sdlc backlog [<front>]` SHALL list fronts as `active` or `finished`, or one front's items as `no spec or bug`, `in progress`, `delivered` (a `review.md` with `Result: pass` on `origin/<base>`), or `missing` with a warning, from local and known `origin` references without fetching.

#### Scenario: Delivered front

- WHEN every item of a front is delivered
- THEN the front is `finished`

#### Scenario: Unknown front

- WHEN `sdlc backlog nothing` runs and there is no such file
- THEN it is refused as an unknown front

#### Scenario: Invalid front

- WHEN a front in the working tree fails validation
- THEN the view is refused with the same errors as check
