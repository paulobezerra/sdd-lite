# Keep artifact structural markers in English

## Context and Problem Statement

Artifacts are read by tools in projects that write in any language, and item 003 had rendered headings and criterion IDs in the project's language (item 004).

## Considered Options

- Fixed English headings, header keys, status values, and markers, with prose in the project's language

## Decision Outcome

Fixed English markers, superseding item 003: parsing is deterministic across multilingual projects. Accepted tradeoff: English headings inside non-English artifacts.
