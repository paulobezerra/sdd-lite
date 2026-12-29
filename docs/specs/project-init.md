# Project initialization

## Purpose

`sdlc-lite init` creates and refreshes the two files that hold everything project-specific: `.sdlc/project-context.md` and `.sdlc/implementation.md`.

## Requirements

### Requirement: Three modes

Init SHALL interview one question at a time on an empty project, analyze the repository with file evidence on an existing one, and verify and update existing artifacts otherwise; when the mode is ambiguous it asks.

#### Scenario: Existing project

- WHEN init runs on a repository with source code and no `.sdlc/` files
- THEN both files are written from the evidence, with unconfirmed inferences marked `assumption` or listed as open questions

### Requirement: Draft preference

Init SHALL resolve whether Review writes feature PR drafts from the saved value, then from an actively referenced existing draft, then by a yes/no question, and save it immediately; an unanswered question stays `unresolved`.

#### Scenario: Saved value

- WHEN the context already says `disabled`
- THEN init keeps it and asks nothing

### Requirement: No side effects

Init MUST NOT change source code, create specs, bugs, or PR drafts, or commit; it shows a summary, applies the user's corrections, and stops.

#### Scenario: Delivery

- WHEN init finishes
- THEN the user gets the mode used, the preference, assumptions, and open questions

### Requirement: Mandatory first

`sdlc new`, `sdlc check`, `sdlc backlog`, and `sdlc round` SHALL refuse to run when the project files they need are missing, telling the user to run init.

#### Scenario: Missing file

- WHEN `sdlc check` runs in a project without `.sdlc/implementation.md`
- THEN it is refused with `Missing .sdlc/implementation.md. Run sdlc-lite init first.`
