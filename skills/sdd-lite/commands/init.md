# SDD Lite · Init

Create or refresh the project artifacts: `.sdd/project-context.md` (what the project is: purpose, stack, structure, commands, limits; [template](../templates/project-context.md)) and `.sdd/implementation.md` (how code is written here: boundaries, contracts, security, data, testing conventions; [template](../templates/implementation.md)). Read [workflow](../guidelines/workflow.md) and existing `.sdd/project-context.md` and `.sdd/implementation.md` (if present) first. These two artifacts are the single source of project-specific knowledge: every other command reads `project-context.md` before acting, and `spec`, `plan`, `bug`, `code`, and `review` also read `implementation.md`, so they replace the repository-rules file (`AGENTS.md`-style) that other workflows keep per project. Init also resolves independent preferences for an optional project backlog and feature PR drafts, and initializes an enabled backlog when needed. This step documents the project; it does not change source code, start a feature, or invent facts. By default, end after Init; continue into other explicitly requested commands only.


## 1. Detect the mode

1. Inspect the project root: manifests, source directories, tests, CI/deploy files, README and docs, git history, and any existing agent-rules file (`AGENTS.md`, `CLAUDE.md`, etc.). Check whether `.sdd/project-context.md` and `.sdd/implementation.md` already exist. Read both existing documents before replacing or refreshing any content; retain their preference values and references as detection evidence.
2. Choose the mode:
   - **New/empty project** (no meaningful source or manifests): **interview mode**.
   - **Existing project**: **analysis mode**.
   - **Artifacts already exist**: **refresh mode**. Read them and verify each statement against the repository; update only what changed or is wrong, keep decisions the user wrote, and list what you changed.
3. If the mode is ambiguous (for example a bare scaffold with a few files), ask the user which applies. A project may combine both: analyze what exists and interview for what is still to be decided.

## 2a. Interview mode (new project)

Ask **one question at a time**, with options when possible, and only what is needed to write a useful context. Cover, in this order and skipping what the user already said:

1. Purpose: what the project is, for whom, and the problem it solves.
2. Stack and versions, or help choosing. If the user says "decide for me", propose a stack with a one-line reason per piece and record it as decided only after they confirm.
3. Deployment and hosting model, external services, and hard constraints (no build step, compliance, budget, compatibility).
4. Intended structure: layering, where each kind of code lives, dependency direction.
5. Quality expectations: test levels and style, lint/format/static analysis, definition of a passing gate.
6. Security and data rules, and operations agents must not run without authorization.
7. Implementation conventions: layering and dependency rules, error and validation handling, authentication and data rules, migration policy, testing expectations, and patterns to avoid. Offer defaults suited to the chosen stack and record each as `decided` only after the user confirms it.
8. Language for SDD artifact prose (all section headings, header keys, `Status` values, and structural markers stay fixed in English).

Do not ask what can be inferred, and do not turn the interview into a Spec. Anything unanswered goes to **Open questions**; do not fill it with invented defaults. Commands that do not exist yet are recorded as "to be defined" rather than guessed.

## 2b. Analysis mode (existing project)

Be economical: use search tools and manifests rather than reading the repository. Gather, with file evidence:

1. **Purpose and stack:** README/docs; manifests for language, framework and versions (read lockfile headers only, never in full); runtime and infrastructure from Docker, CI, and deploy configuration.
2. **Structure and boundaries:** top-level layout, layering and dependency direction **as actually observed** (check imports across layers), where each kind of code lives, and any rule the code already enforces (architecture tests, lint rules).
3. **Commands:** install, run, test (and focused test), lint/format/static analysis, migrate, and full quality gate, taken from manifest scripts, Makefile, CI and README. Verify them with safe read-only invocations (`--version`, `--help`, listing tests) when possible. Do not start services, install dependencies, or run anything destructive or slow; mark unverified commands as such and say how they must be run (host or container, services required).
4. **Implementation conventions** (go to `implementation.md`): naming, error handling, validation, test layout and style, API and contract practices, migration policy, security mechanisms (authentication, authorization, CSRF, sessions, rate limiting) as implemented, dependency policy. Derive each rule from repeated evidence (a pattern across several files, an architecture test, a lint rule, a review comment in history) and cite it; a single occurrence is not a convention. Mark it `observed`.
5. **Current state and risks:** the main existing features/areas in one line each, tech debt, fragile or untested areas, and gaps between docs and code.
6. **Authorization limits:** destructive operations specific to this project (database reset, volume cleanup, deploys, production access).

If the project already has an agent-rules file, reference it instead of copying its content and flag contradictions with what the code does. Never record secrets, `.env` values, tokens, or personal data. Separate **observed** facts from **assumptions**; a rule you inferred but the user has not confirmed is marked `assumption` or goes to open questions, and Review must not enforce it. Where the code contradicts the docs or itself, record the conflict in Open questions instead of choosing a side.

## 3. Resolve optional artifact preferences (all modes)

Init owns two independent preferences in `.sdd/project-context.md`: **project backlog** and **feature PR drafts**. Resolve them independently across interview, analysis, and refresh modes. Do not infer one choice from the other. Other commands read the saved values and never conduct this interview. Use this precedence for each:

1. A saved `enabled` or `disabled` preference in project context wins, including a saved decline alongside a valid artifact reference. Preference keys and values (`enabled`, `disabled`, `unresolved`) stay fixed in English. A missing value or `unresolved` is unknown, not disabled.
2. Only when unknown, inspect the pre-refresh project context and implementation conventions. A reference in **either** document that identifies an existing, in-project artifact as actively used for that purpose enables the preference. Resolve relative Markdown links from the containing document and project-root paths such as `.sdd/backlog.md` from the project root. Verify the target is a file in the project. For PR drafts, a documented active feature PR draft is sufficient; it need not depend on a backlog. A missing target, an illustrative example/template, or an unreferenced file alone is insufficient. Retain a documented active backlog's path; do not relocate it. If evidence identifies competing active backlog paths, ask which one to retain before initializing anything.
3. Ask a separate yes/no question for each still-unknown preference, one at a time: “Use a project backlog for feature intake?” and “Generate a feature PR draft during Review?” Ask in the conversation language. Do not combine the choices or ask again for a resolved value.

Persist **each** resolved value immediately in `.sdd/project-context.md`, before asking the next question or doing further work, preserving existing content. For a new project, create a minimal context with the known project name, language and preference section, then finish it during delivery. Preserve any already-resolved value for the other preference. Leave an unknown other preference explicitly `unresolved` until resolved; do not save an unanswered question as a decline. This checkpoint lets an interrupted Init resume with only outstanding questions. If the artifact language is unknown, resolve it before writing these checkpoints. Keep all section headings, header keys, and preference values (`enabled`, `disabled`, `unresolved`) fixed in English; write prose in the project's configured artifact language.

Save the backlog's effective project-relative path when enabled. Before creation or refresh, resolve the target (including symlinks) and verify it remains inside the project; an external target is not an active in-project backlog and must not be written. Resolve an invalid saved path with the user while preserving the saved preference and existing files. For a valid path: reuse a documented active path, otherwise use `.sdd/backlog.md`. Preserve a previously recorded path on refresh; if its file is missing, recreate it at that path. For a new affirmative choice with no documented active path, preserve and reuse an existing `.sdd/backlog.md` rather than replacing its entries. Preserve recorded paths and every existing artifact when a preference is disabled; disabling grants no deletion or cleanup permission.

When the backlog is enabled and its effective file is absent, create it from the [backlog template](../templates/backlog.md), keeping all section headings, header keys, column headers, and status labels fixed in English while writing prose guidance in the project's artifact language. Use project-relative links appropriate to its actual location. Keep the distributed template in English. Never overwrite an existing backlog, remove manual entries, renumber IDs, or normalize its statuses during Init. PR drafts are created by feature Review; Init creates no `pr.md`, feature folder or PR draft.

## 4. Write, confirm, deliver

1. Create `.sdd/` if needed and write `.sdd/project-context.md` and `.sdd/implementation.md` from their templates, without duplicating content between them (stack, commands and structure in the former; conventions in the latter). Keep all section headings, header keys, and structural markers fixed in English; write prose in the project's configured artifact language. Fill the dates with `date +%Y-%m-%d`. Keep it concise and factual, drop sections that do not apply, and preserve the preference checkpoints and effective backlog path. The only additional artifact permitted is the enabled backlog at its effective path; do not create `specs/`, `bugs/`, or PR drafts.
2. Show the user a short summary of what was recorded, the assumptions, and the open questions, and ask them to correct anything wrong; apply corrections in this same execution. Unconfirmed items stay marked as assumptions.
3. Suggest, without doing it unless the user agrees, adding one line to the project's agent-rules file pointing to `.sdd/project-context.md`, `.sdd/implementation.md` and `$sdd-lite`. Deliver the links, mode used, both saved preferences, effective backlog path when applicable, assumptions, and open questions. Do not commit. Stop.
