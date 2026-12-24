# SDD Lite · Backlog

Optional. Shape one front of work before it becomes specs or bugs: a front is one file, `.sdd/backlog/<front>.md`, with its objective and its items in the order they should be done. Several fronts may be active at once. Read `.sdd/project-context.md` (if it is missing, stop and run `$sdd-lite init`) and [workflow](../guidelines/workflow.md); the [template](../templates/backlog.md) gives the file's shape. `spec` and `bug` never require a backlog: free-text demands work as before.

## 1. Resolve the front

The request names the front (lowercase letters, digits, `-`, `_`) or describes the work. Ask only when the front or what to add cannot be told from the request. A request to see where things stand is a view (section 3) and writes nothing.

## 2. Create or extend the front

1. New front: create `.sdd/backlog/<front>.md` from the template, with the objective as the user gave it and the items in the order they should be done. Existing front: add, reorder, or reword only what the user asked; every other line stays as it is. Touch only that front's file.
2. An item has only three fixed parts: a `### <item-title>` heading (lowercase kebab-case, unique in the front, also the slug of its spec or bug), an optional `- **Key:** <external ID>` line when the user gives one (Jira, Businessmap; 1 to 16 characters of letters, digits, `_`, `-`, `.`), and free text. The `Key` line goes directly under the heading; a `Key` or `ID` line anywhere else is an error. The running text is the user's: no required field, no judgement of the prose, no type or classification of front or item. No line of it may start with `##` or `###`, even inside a code block or HTML comment.
   **In a team,** advise that every item have a `Key` before it becomes a spec or bug, taken from the task manager or agreed by the team, and unique. Without it, two developers working in parallel can get the same `NNN` for different items, and a front with a repeated `ID` is refused after the merge. This is advice: never invent a `Key` or block an item without one.
3. Record no status, progress, or approval. Never write or edit an `- **ID:**` line: `sdd.py` writes it when the item becomes a spec or bug. Do not remove items.
4. **Check (after every write):** run `python3 <skill-dir>/scripts/sdd.py check .sdd/backlog/<front>.md` (read-only). It validates the file's structure, not the prose: a `# ` title; a non-empty `## Objective`; `## Items`; no other `##`/`###` line than these and the item titles; kebab-case, unique item names; `Key`/`ID` lines only directly under the item title, filled, valid, and not repeated in an item or across items; every code block and HTML comment closed. While it fails, offer no commit. Fix what this run wrote and check again; for a line the user wrote, or an `ID` line, show the line and reason and ask before changing it. Editing a front by hand is strongly discouraged; say so when the errors come from a hand edit.
5. **Base branch (after every create or change, once the check passes):** tell the user that the front must be on the base branch (`origin/<base>` of `project-context.md`) before an item can become a spec or bug, and offer to commit and push it. Without the user's explicit OK in this session, commit and push nothing. With it, commit **only** that front file (`docs(backlog): <front>`) and push it; never include other changes, never force-push, and show Git's own error if it refuses. When the current branch is not the base branch, say so and ask how the file should get there.

## 3. View and hand-off

- `python3 <skill-dir>/scripts/sdd.py backlog [<front>] [--json]` (read-only, no fetch; it refuses an invalid front in the working tree, with the same messages as `check`) lists the fronts as `active` or `finished`, or a front's items with their ID and state: `no spec or bug`, `in progress`, `delivered`, or `missing` (an ID with no spec or bug folder). Report its warnings; never write a state into the file.
- An item becomes work with `$sdd-lite spec <front>/<item>` or `$sdd-lite bug <front>/<item>`. Do not start them unless the user asked. End by giving the file's path and the next item with no spec or bug.
