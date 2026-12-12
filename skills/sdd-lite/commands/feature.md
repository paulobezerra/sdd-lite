# SDD Lite · Feature

Turn a product need into `.specs/features/NNN-name/feature.md`. Read `.specs/project-context.md` (if missing, suggest `$sdd-lite init`), [workflow](../guidelines/workflow.md), and [template](../templates/feature.md). Define **why**, **for whom**, and **what outcome**—never architecture. End after Feature unless later stages were explicitly requested and their gates pass.

## 1. Resolve input before any writes or branch work

Read the backlog preference and effective path from project context (including localized labels). Missing, unresolved, or `disabled` preferences keep ID/free-text intake; never run Init's preference interview or create a backlog, and keep free-text intake available even when enabled.

1. **Distinguish existing feature vs. new backlog item:** With an enabled backlog, check bare numeric IDs (e.g. `012`) against both existing feature folders and backlog item IDs. A full folder name or bare number matching only existing features continues that feature (never replace its approved decisions with backlog text). A backlog entry whose full ID equals an existing feature folder continues that feature. If a bare number matches an existing feature and a backlog entry with a different full ID, stop and ask which to use **before switching branches, fetching, or writing**. If the user requests a new feature from a backlog item whose ID collides with an existing feature, clarify whether to continue it or pick a new ID before writing.
2. **Backlog lookup (enabled backlog):** Read the saved effective path (default `.specs/backlog.md` only if unrecorded), resolving symlinks inside the project, in the project's language without modifying the file. Match full item IDs exactly, or a 3-digit request (`012`) against a unique `NNN-…` entry (never arbitrary prefixes, substrings, or fuzzy titles). Accept existing backlog formatting; `"from backlog item X"` also triggers lookup when `X` is non-standard.
3. **Require a valid unique match:** The entry must have an identifiable need and outcome. If the backlog is missing, outside the project, the ID is missing/duplicated, or context is missing, stop before branch creation, fetch, or writes and ask for a correction or free-text need—never invent an item, pick the first duplicate, or fall back to free text.
4. **Carry context:** Bring the entry's ID, need, outcome, and boundaries into product discussion and cite its relative path and ID under **Boundaries and context** (not approval; keep open choices open; leave the backlog untouched).

## 2. Triage and understand

1. **Pinpoint-defect check:** If existing behavior is wrong, the fix is small/local, and no product decision is needed, recommend `$sdd-lite bug`; continue only for a genuine new capability or if the user insists.
2. **Product scope:** Identify affected users/operators, current problem, consequence, and desired outcome (separating observed facts from assumptions); check existing features/specs before opening a duplicate ID. Define inclusions, exclusions, and product/compatibility constraints without prescribing implementation. Clarify only choices that block defining the outcome.

## 3. Branch, write, and check

1. **ID & branch:** Use the supplied ID/folder or next free `NNN` (a number is free only if unused by existing feature folders and, when enabled, other backlog items). For backlog intake, reuse `NNN-name` if free, keep numeric-only `NNN` with a derived name, or keep the source ID in the artifact and pick the next free `NNN`; resolve any collision with the user first and never rename/overwrite an existing feature. Check workspace state before switching; create `feature/NNN-name` from a freshly fetched `origin/<declared-branch>` (declared in `.specs/project-context.md`; ask if missing, never infer from checkout or use a stale ref if remote is unreachable; reuse if it already exists; backfill on legacy features without changing decisions) and record it in `feature.md`.
2. **Fill & gate:** Fill [the feature template](../templates/feature.md) with observable user/operator success signals (no classes/libraries/technical tests) and open questions. Ensure an outsider can tell who benefits, what is excluded, and what choices remain. Keep `Status: proposed` until explicit user approval (which changes only `Status` to `approved`). Deliver the link, branch, expected outcome, and pending questions.
