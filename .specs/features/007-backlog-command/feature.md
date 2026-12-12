# FEATURE — Turn an intention into a feature backlog

**ID:** 007-backlog-command · **Status:** approved · **Date:** 2026-12-12

**Branch:** `feature/007-backlog-command`

## Business need

SDD Lite users must break a business intention into feature entries by hand before they can start planning the work.

## Desired outcome

The `backlog` command turns a prompt, a Markdown file, or a short statement of intent into feature entries ordered by delivery. It adds them to the project backlog and preserves what is already there.

## Boundaries and context

- Each new item records its need, intended outcome, user decisions, agent proposals, and open points. Technical decisions belong to `refine`.
- Running `backlog` enables an unresolved project backlog preference. The existing Feature intake and approval rules still apply.
- The command works manually without Docker. The user scheduled the end-to-end run with Docker, logins, and a sample project after delivery of items 006–009.
- [Backlog item 007-backlog-command](../../backlog.md#007-backlog-command--ready)

## Success signals

- A user can start with any of the three input forms and find the resulting entries in the project backlog in delivery order.
- Existing entries and statuses are preserved. A reader can tell what the user decided, what the agent proposed, and what remains open.
- A project with an unresolved backlog preference has an enabled backlog after the command succeeds.
