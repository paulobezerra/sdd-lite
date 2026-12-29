# SDLC Lite · Init

Create or refresh the project artifacts: `.sdlc/project-context.md` (what the project is: purpose, stack, structure, commands, limits; [template](../templates/project-context.md)) and `.sdlc/implementation.md` (how code is written here: boundaries, contracts, security, data, testing conventions; [template](../templates/implementation.md)). Read [workflow](../guidelines/workflow.md) and existing `.sdlc/project-context.md` and `.sdlc/implementation.md` (if present) first. These two artifacts are the single source of project-specific knowledge: every other command reads `project-context.md` before acting, and `spec`, `plan`, `bug`, `code`, and `review` also read `implementation.md`, so they replace the repository-rules file (`AGENTS.md`-style) that other workflows keep per project. Init also resolves the preference for feature PR drafts. This step documents the project; it does not change source code, start a feature, or invent facts. By default, end after Init; continue into other explicitly requested commands only.


## 1. Detect the mode

1. Inspect the project root: manifests, source directories, tests, CI/deploy files, README and docs, git history, and any existing agent-rules file (`AGENTS.md`, `CLAUDE.md`, etc.). Check whether `.sdlc/project-context.md` and `.sdlc/implementation.md` already exist. Read both existing documents before replacing or refreshing any content; retain their preference values and references as detection evidence.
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
8. Language for SDLC artifact prose (all section headings, header keys, `Status` values, and structural markers stay fixed in English).

Do not ask what can be inferred, and do not turn the interview into a Spec. Anything unanswered goes to **Open questions**; do not fill it with invented defaults. Commands that do not exist yet are recorded as "to be defined" rather than guessed.

## 2b. Analysis mode (existing project)

Be economical: use search tools and manifests rather than reading the repository. Gather, with file evidence:

1. **Purpose and stack:** README/docs; manifests for language, framework and versions (read lockfile headers only, never in full); runtime and infrastructure from Docker, CI, and deploy configuration.
2. **Structure and boundaries:** top-level layout, layering and dependency direction **as actually observed** (check imports across layers), where each kind of code lives, and any rule the code already enforces (architecture tests, lint rules).
3. **Commands:** install, run, test (and focused test), lint/format/static analysis, migrate, and full quality gate, taken from manifest scripts, Makefile, CI and README. Verify them with safe read-only invocations (`--version`, `--help`, listing tests) when possible. Do not start services, install dependencies, or run anything destructive or slow; mark unverified commands as such and say how they must be run (host or container, services required).
4. **Implementation conventions** (go to `implementation.md`): naming, error handling, validation, test layout and style, API and contract practices, migration policy, security mechanisms (authentication, authorization, CSRF, sessions, rate limiting) as implemented, dependency policy. Derive each rule from repeated evidence (a pattern across several files, an architecture test, a lint rule, a review comment in history) and cite it; a single occurrence is not a convention. Mark it `observed`.
5. **Authorization limits:** destructive operations specific to this project (database reset, volume cleanup, deploys, production access).

If the project already has an agent-rules file, reference it instead of copying its content and flag contradictions with what the code does. Never record secrets, `.env` values, tokens, or personal data. Separate **observed** facts from **assumptions**; a rule you inferred but the user has not confirmed is marked `assumption` or goes to open questions, and Review must not enforce it. Where the code contradicts the docs or itself, record the conflict in Open questions instead of choosing a side.

## 3. Resolve the feature PR draft preference (all modes)

Init owns one preference in `.sdlc/project-context.md`: **feature PR drafts**. Resolve it across interview, analysis, and refresh modes. Other commands read the saved value and never conduct this interview. Use this precedence:

1. A saved `enabled` or `disabled` preference in project context wins, including a saved decline alongside a valid artifact reference. Preference keys and values (`enabled`, `disabled`, `unresolved`) stay fixed in English. A missing value or `unresolved` is unknown, not disabled.
2. Only when unknown, inspect the pre-refresh project context and implementation conventions. A reference in **either** document that identifies an existing, in-project feature PR draft as actively used enables the preference. Resolve relative Markdown links from the containing document and project-root paths from the project root. Verify the target is a file in the project. A missing target, an illustrative example/template, or an unreferenced file alone is insufficient.
3. Ask a yes/no question only when still unknown: “Generate a feature PR draft during Review?” Ask in the conversation language and do not ask again for a resolved value.

Persist the resolved value immediately in `.sdlc/project-context.md`, before doing further work, preserving existing content. When the file does not exist yet, create it with `python3 <skill-dir>/scripts/sdlc.py new project-context --apply`, fill the known project name, language and preference, and finish it during delivery. Leave an unanswered preference explicitly `unresolved`; do not save it as a decline. This checkpoint lets an interrupted Init resume with only the outstanding question. If the artifact language is unknown, resolve it before writing this checkpoint. Keep all section headings, header keys, and preference values (`enabled`, `disabled`, `unresolved`) fixed in English; write prose in the project's configured artifact language. Disabling a preference grants no deletion or cleanup permission.

PR drafts are created by feature Review; Init creates no `pr.md`, feature folder or PR draft.

## 4. Write, confirm, deliver

1. Create each missing file with `python3 <skill-dir>/scripts/sdlc.py new project-context --apply` and `python3 <skill-dir>/scripts/sdlc.py new implementation --apply` (the tool makes `.sdlc/` and the skeleton with its date, and never overwrites an existing file), then fill them, without duplicating content between them (stack, commands and structure in the former; conventions in the latter). Keep all section headings, header keys, and structural markers fixed in English; write prose in the project's configured artifact language. In a refresh, set `Updated` to today's date. Keep it concise and factual, drop sections that do not apply (in `project-context.md`, only `Optional SDLC artifacts` and `Open questions` may go) and preserve the preference checkpoint. Then run `sdlc.py check` on each of the two files and correct what they report. Do not create `specs/`, `bugs/`, or PR drafts.
2. Show the user a short summary of what was recorded, the assumptions, and the open questions, and ask them to correct anything wrong; apply corrections in this same execution. Unconfirmed items stay marked as assumptions.
3. Suggest, without doing it unless the user agrees, adding one line to the project's agent-rules file pointing to `.sdlc/project-context.md`, `.sdlc/implementation.md` and `$sdlc-lite`. Deliver the links, mode used, the saved preference, assumptions, and open questions. Do not commit. Stop.
