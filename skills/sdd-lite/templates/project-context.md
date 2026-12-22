# PROJECT CONTEXT — <project name>

**Updated:** YYYY-MM-DD · **Origin:** <new project (user-provided) | existing project (analyzed) | both> · **Artifact language:** <e.g. pt-BR, en>

<Keep this file short and factual. Mark every unverified statement as "assumption". Never include secrets. Keep all section headings, header keys, and structural labels fixed in English; write prose in the project's configured artifact language.>

## Purpose

<what the project is, for whom, and the problem it solves>

## Stack and constraints

- **Languages/frameworks/runtime:** <versions>
- **Data/infrastructure:** <databases, services, deployment model>
- **Hard constraints:** <e.g. no build step, compatibility, hosting limits, compliance>

## Structure and boundaries

<key directories and what lives where; dependency direction and layering rules; where new code of each kind goes>

## Commands

<verified commands only; say how to run them (host, container, etc.) and what needs to be running>

- Install: `<cmd>`
- Run: `<cmd>`
- Test: `<cmd>` · focused: `<cmd>`
- Lint/format/static analysis: `<cmd>`
- Full quality gate: `<cmd>`

## Optional SDD artifacts

- **Project backlog:** <enabled | disabled | unresolved>
- **Backlog path:** <project-relative path when enabled; preserve a previously recorded path when disabled>
- **Feature PR drafts:** <enabled | disabled | unresolved>

<Init resolves each preference independently and saves each answer immediately. Keep section headings, preference keys, and status values (`enabled | disabled | unresolved`) fixed in English; write any explanatory prose in the project's configured artifact language. Omit an unknown backlog path rather than inventing one. A missing preference or unresolved value is not a decline. Feature Review owns enabled PR drafts; Init never creates one.>

## Conventions

Implementation rules (boundaries, contracts, security, data, testing) live in [implementation.md](implementation.md); do not duplicate them here.

## Authorization limits

<operations agents must not do without authorization: destructive DB commands, deploys, etc.>

## Current state and known risks

<existing features/areas in one line each, tech debt, fragile areas, missing tests; omit for an empty project>

## Open questions

<unknowns to resolve; remove if none>
