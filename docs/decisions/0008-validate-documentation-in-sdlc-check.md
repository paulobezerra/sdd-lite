# Validate documentation format with sdlc check

## Context and Problem Statement

The `doc` command added public artifact paths and formats under `docs/` whose correctness should not depend on the agent (item 011).

## Considered Options

- Instructions and templates only
- Instructions and templates plus static validation in `sdlc check`
- The same plus an `sdlc doc` subcommand

## Decision Outcome

Static validation in `sdlc check`, chosen by the user: the tool guarantees the format with the pattern used for backlog fronts. Accepted tradeoff: one more validator to maintain, and source discovery stays with the agent.
