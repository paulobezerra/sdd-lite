# FEATURE — Unify feature and spec

**ID:** 021-unify-feature-and-spec · **Status:** proposed · **Date:** 2026-12-18

**Branch:** `feature/021-unify-feature-and-spec`.

## Business need

People using SDD Lite maintain separate feature and spec stages and documents for each change, adding overhead to a workflow intended to be lightweight. The current artifact folder names also reflect that split rather than the tool and its unified spec stage.

## Desired outcome

Users describe the product need and technical contract together in one spec, then plan, implement and review it. Existing projects can recover an interrupted migration, keep their historical records, and continue active backlog work. Autopilot produces one consolidated PR draft after successful delivery, including when it runs locally.

## Boundaries and context

- **Included:** Unify the command, stage and document; rename default artifact locations and spec branches; migrate legacy projects through init; update manual and unattended workflows, supporting materials and runner checks.
- **Out of scope:** Implementing item 020 or the later routing and delivery changes. Do not migrate this repository's own `.specs/` on the 021 branch.
- **Product constraints:** Backlog [021-unify-feature-and-spec](../../backlog.md) supplies the approved decisions. Bugs retain their separate short flow. Manual spec review may produce an optional PR draft; autopilot produces one consolidated release draft. After 021 is merged to `release/v2.0`, select the new skill, run init there and complete the existing migration commit-and-push step before resuming with 022. The pause preserves credit for verified delivery of 021.

## Success signals

- A user can move from one combined spec through plan, code and review without a feature stage.
- Init moves a legacy project to the new locations while preserving completed artifact contents; other commands and direct runner entry points direct legacy-only and partially migrated projects to init.
- Manual review retains its optional draft. Existing delivery hooks can still get their summaries, and subsequent Autopilot runs can reuse the release draft location while preserving user edits.
- The 021 branch remains usable by the current runner until the planned release bootstrap.
