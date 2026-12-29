# Command dispatch

## Purpose

The entry point of the `sdlc-lite` agent skill: it turns `sdlc-lite <command> [ID or free text]` into one command procedure, so a user of any agent drives the same workflow.

## Requirements

### Requirement: Command routing

The skill SHALL take the first word after `sdlc-lite` as the command (`init`, `backlog`, `spec`, `plan`, `bug`, `code`, `review`, `doc`), read only that command file, and pass the rest as the user's ID or context.

#### Scenario: Known command

- WHEN the user runs `$sdlc-lite bug login fails` in Codex or `/sdlc-lite bug login fails` in Claude Code
- THEN the agent follows the bug procedure with `login fails` as its context

### Requirement: Missing or unknown command

The skill SHALL list the commands and ask which one to run when the command is absent, unknown, or `help`, and MUST NOT guess.

#### Scenario: No command

- WHEN the user runs `sdlc-lite` alone
- THEN the command table is shown and nothing runs

### Requirement: Requested scope only

The agent SHALL execute only the requested command; several commands or tasks run only when explicitly requested, in dependency order and keeping every stage gate.

#### Scenario: Single command

- WHEN a Spec is finished and the user asked only for `spec`
- THEN the agent stops without planning or coding

### Requirement: Explicit exceptions

When the user insists on a request that breaks the workflow, the agent SHALL explain the rule and the risk, proceed within the authorized scope, and state that the workflow was broken. It MUST NOT invent validation, and the `init` gate is not waivable.

#### Scenario: User insists

- WHEN the user explicitly insists on an exception after the explanation
- THEN the work is done and the delivery says the workflow was broken with their authorization
