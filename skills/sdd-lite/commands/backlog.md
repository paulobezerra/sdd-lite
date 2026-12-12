# SDD Lite · Backlog

Turn a product intention into ordered feature entries. Read `.specs/project-context.md` when available. This command adds backlog items; it does not approve them or start Feature.

## 1. Read and validate the source

Accept `$sdd-lite backlog <prompt or intention>` or `$sdd-lite backlog <path.md>`. A single argument ending in `.md` is a source file; read it without changing it. Report an empty or unreadable file, an unreadable input, or an intention with no identifiable product need before writing anything.

From the input, draft one or more small feature items in delivery order. Each must state a user need and an observable outcome. Do not invent project needs. Separate choices the user made (`Decisions`) from suggestions (`Proposals`); keep unconfirmed choices in proposals, never decisions. Put unresolved product questions in `Open`; leave unresolved technical points for `$sdd-lite refine`. If the input does not identify a need, report what is missing and stop.

## 2. Resolve backlog preference and path

Read the saved backlog preference and path from `.specs/project-context.md`, including equivalent labels in the project's artifact language.

- A saved `disabled` preference stops this command before any write. Tell the user to enable the backlog through Init.
- A saved `enabled` preference uses its saved project-relative path. If enabled but no path is recorded, use `.specs/backlog.md`.
- An unresolved or missing preference uses `.specs/backlog.md`, unless the context documents an active in-project backlog path. Enable the preference after the backlog write succeeds.
- If project context is missing, use `.specs/backlog.md`; create a minimal context only after the backlog write, using English unless existing project documents establish another artifact language. Set backlog enabled and save its path. Preserve any existing PR draft preference.

Before writing, resolve the backlog, project context, and any Markdown source through symlinks. Report an invalid or unreadable write target, or one outside the project, and stop. Also stop if the backlog identifies project context or the source identifies a planned write target, including names for the same existing file.

For a missing backlog, start from the distributed backlog template in the project's artifact language. Remove its example item before adding the real entries. Preserve every existing file and manual entry.

## 3. Assign IDs and add items

Collect IDs from existing backlog item headings and `.specs/features/NNN-name` folders. Assign each new item the lowest unused three-digit number from `001` to `999`, then add a short unique slug. Do not renumber existing items. If there are not enough IDs, report this before writing.

Use these fields, one section per item:

```markdown
### NNN-slug · `pending`

- **Need:** …
- **Intended outcome:** …
- **Decisions:** …
- **Proposals:** …
- **Open:** …
```

On an existing backlog, keep all existing text, IDs, statuses, and order. Insert new entries after the current item sections and before the next non-item section; add an `## Items` section if none exists. Put entries in delivery order. Check that the resulting IDs are unique and that `$sdd-lite feature <ID>` can read each item's need and outcome.

## 4. Save preference and report

Write the backlog first. Only after that succeeds, save `enabled` and the effective project-relative path in project context, preserving the PR draft preference and all other content. If this context write fails, report that the backlog items were saved and give their IDs so Init can recover the preference. Report any failed backlog write without claiming success. Summarize the new IDs, their order, and any proposals or open points.
