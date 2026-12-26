# Validate documentation format with sdd check

## Context and Problem Statement

The `doc` command added public artifact paths and formats under `docs/` whose correctness should not depend on the agent (item 011).

## Considered Options

- Instructions and templates only
- Instructions and templates plus static validation in `sdd check`
- The same plus an `sdd doc` subcommand

## Decision Outcome

Static validation in `sdd check`, chosen by the user: the tool guarantees the format with the pattern used for backlog fronts. Accepted tradeoff: one more validator to maintain, and source discovery stays with the agent.
