# Write the item ID back to the backlog front

## Context and Problem Statement

With one backlog file per front, an item had to be linked to the spec or bug it becomes (item 010).

## Considered Options

- Each item carries its own ID from intake
- Identify the item by name and let `sdlc new` write the ID back

## Decision Outcome

The write-back: no ID is consumed or chosen at intake and an external key becomes the ID directly. Accepted tradeoff: the tool edits one line of a user-authored file, only in the matched item, committed with the approval.
