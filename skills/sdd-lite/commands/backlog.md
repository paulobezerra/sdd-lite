# SDD Lite · Backlog

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

Turn a product intention into ordered backlog entries. Read `.sdd-lite/project-context.md` when available. This command only adds items; it does not approve them or start Spec.

## 1. Read and validate source

Accept `$sdd-lite backlog <prompt or intention>` or `$sdd-lite backlog <path.md>` (single `.md` argument: read without modifying). Stop before writing if the file/input is empty or unreadable, or lacks an identifiable product need. Draft small spec items in delivery order, each with a user need and observable outcome (no invented needs). Put user-made choices in `Decisions`, unconfirmed suggestions in `Proposals`, and unresolved product/technical questions in `Open` (technical questions stay for `$sdd-lite refine`).

## 2. Resolve preference and paths

Read the backlog preference and path from `.sdd-lite/project-context.md` (including localized labels; stop if context exists but is unreadable):
- `disabled` stops before any write (direct user to Init).
- Use the saved project-relative path even if absent (default `.sdd-lite/backlog.md` only if unrecorded).
- Plan a context write only if the preference is missing/`unresolved` or the path is missing (if context is missing, create a minimal one in the project's document language, or English).
- Resolve backlog, context, and any `.md` source through symlinks before writing: reject any target that is invalid, unreadable, outside the project, an existing non-file, or collides (backlog = context, or source = planned write target).
- If the backlog file is absent, initialize from [the backlog template](../templates/backlog.md) in the artifact language, removing its example item; otherwise preserve all existing content, IDs, statuses, and order. Spec intake, unattended authoring and retries never write backlog status; migration changes only the live introductory instructions and status legend, preserving every historical item entry including 020 byte for byte.

## 3. Assign IDs and append items

Collect existing IDs from backlog item headings and `.sdd-lite/specs/NNN-name` folders. Assign each new item the lowest unused `001`–`999` ID + unique slug without renumbering existing items (stop before writing if IDs are exhausted). Format each item:

```markdown
### NNN-slug · `pending`

- **Need:** …
- **Intended outcome:** …
- **Decisions:** …
- **Proposals:** …
- **Open:** …
```

Append new entries in delivery order after existing item sections and before the next non-item section (add `## Items` if missing). Verify unique IDs and that `$sdd-lite spec <ID>` can read each need and outcome.

## 4. Save and report

Write the backlog first (stop on failure). Then, if a context write is needed, save `enabled` and the project-relative path while preserving the PR draft preference and all other content (if context write fails, report the saved backlog path and IDs for Init). Summarize new IDs, order, proposals, and open points.
