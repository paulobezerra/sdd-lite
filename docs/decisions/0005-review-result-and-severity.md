# Give review a header result and three severities

## Context and Problem Statement

`review.md` needed an objective verdict consumed by users, `code corrections`, the PR draft, and the CLI (item 006).

## Considered Options

- A compact header verdict with `critical`, `major`, and non-blocking `minor`
- A strict pass with no open finding of any severity and a separate verdict section

## Decision Outcome

The header verdict, with `Self-review: yes | no | unknown` never inferred: no duplicated sections, no extra correction round for trivial notes, and real defects and out-of-scope changes stay blocking.
