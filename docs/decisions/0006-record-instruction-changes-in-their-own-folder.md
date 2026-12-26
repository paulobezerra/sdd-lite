# Record instruction changes in their own folder

## Context and Problem Statement

Small fixes and post-delivery adjustments needed a path without a spec, with a changed public layout (item 009).

## Considered Options

- A new `.sdd/changes/<ID>[-slug]/` folder with an extended `execution.md`
- Reuse `.sdd/specs/<ID>-slug/` with only `execution.md`

## Decision Outcome

The new folder: the flow is identified by its path, and the spec and bug flows and the index stay untouched. Accepted tradeoff: one more folder kind and a slug that may be absent in folder and branch names.
