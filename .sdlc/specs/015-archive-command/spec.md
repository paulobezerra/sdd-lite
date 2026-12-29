# SPEC — Archive command

**ID:** 015-archive-command · **Status:** approved · **Date:** 2026-12-27
**Branch:** `feature/015-archive-command`
**Approved commit:** 2342b1b

## Origin

[improvements/archive-command](../../backlog/improvements.md#archive-command)

## Need

Anyone using SDLC Lite accumulates finished or abandoned items under `.sdlc/`. Removing one by hand today frees its `NNN` for reuse (`collect_used_ids` in `skills/sdlc-lite/scripts/sdlc.py` reads only folders on disk and on branches), turns every `Relates to` that names it into a `check` error (`UNKNOWN_RELATED_ID`), and leaves no named way back. The user needs to take an item out of the working tree on request without losing its ID, its references, or its content.

## Scope

- **Included:** an `archive <type> <id|slug>` command for `backlog`, `spec`, `bug`, and `change`, backed by an `sdlc archive` subcommand; the tag `archive/<type>/<id|slug>`; the removal commit; ID reservation and reference validation from tags; the warning for a reference to a deleted item; the documentation of all of it. For `backlog`, the slug is the front name and the whole `.sdlc/backlog/<front>.md` is archived.
- **Out of scope:** everything but the `archive` command: no restore command (recovery is plain Git, printed by the command), no archiving of a single item inside a front, no automatic or bulk archiving, no tag push.
- **Constraints and baseline:** base `origin/main` with 013 merged; standard library only; Git only through `run_git`; dry run unless `--apply`; the `--json` contract in [docs/specs/cli-contract.md](../../../docs/specs/cli-contract.md) keeps `schema_version: 1` (additions only). The command is the only exception to the "never deletes" rule of 007.
- **Parallel work (read before running any command on this item):** items 014, 015, 016, and 017 of the `improvements` front are being worked on at the same time, each on its own branch. Item 015 lives on `feature/015-archive-command` in its own Git worktree, the sibling directory `../sdlc-lite-015` of the main checkout. Run `plan`, `code`, and `review` for 015 inside that worktree (or pass it as `--root`), and never switch branches in the main checkout or in another item's worktree. `git worktree list` shows where each branch is checked out. 016 and 017 are likely to change the same files (`SKILL.md`, `sdlc.py`, command files, `README.md`, the backlog front, `.sdlc/index.md`): keep edits local to what this spec needs, resolve conflicts when integrating, and regenerate the index with `sdlc list --apply` instead of merging it by hand.

## Acceptance criteria

- **AC-01:** given a delivered spec, bug, or change record with no uncommitted changes, when the user runs `archive <type> <id>` and it is applied, then the tag `archive/<type>/<id>` points to the commit that still holds the item, one new local commit on the current branch removes its folder (and, for a spec, its `.sdlc/index.md` row), nothing is pushed, and the output says the tag must be pushed and how to recover the item.
- **AC-02:** given a front whose items are all delivered and whose file has no uncommitted changes, when `archive backlog <front>` is applied, then the tag `archive/backlog/<front>` is created and the front file is removed in one commit, with no spec or bug folder touched.
- **AC-03:** given an item or front with uncommitted or untracked changes, an unknown type, ID, or front, an ID matching more than one folder of that type, or an existing tag of the same name, when `archive` runs, then it is refused and no file, tag, commit, or index entry changes; for an existing tag, the message says why and shows the Git commands that rename the old tag to `archive-previous/<type>/<id|slug>` (outside the namespace the tool reads) so the user can archive again, and the tool neither renames nor versions tags; other uncommitted changes in the project neither stop it nor enter its commit.
- **AC-04:** given an item that was not delivered by the rule of the `backlog` command (no `review.md` with `Result: pass` on the integration branch `origin/<base>`, known references only, so a reviewed item not yet integrated is not delivered), or a front with any item not delivered or with no items, when `archive` runs without the user's confirmation, then it is refused saying so; the agent asks the user and only on their yes passes `--undelivered`.
- **AC-05:** given a commit that Git refuses during `archive --apply`, when the command ends, then the tag it created, the removed files, the index, and the staging area are as they were before.
- **AC-06:** given an archived item, when `new` allocates or receives an ID, then that ID is not reused; `Relates to` naming it passes `check` and `new --relates-to` with no error or warning; `check`, `state`, or `round` targeting it is refused naming the tag only when no folder on disk matches the ID; when one does (the item was recovered, or another type uses the same ID), these commands work normally.
- **AC-07:** given a front item whose spec or bug was archived, when `backlog` runs, then its state comes from the tagged content (`delivered` or `in progress`), with no `missing` warning.
- **AC-08:** given an item deleted without archiving (its folder exists in Git history, not on disk, and has no archive tag), when `check` validates a `Relates to` naming it, then it reports a warning and succeeds; an ID that never existed is still an error.
- **AC-09:** given an archived item, when the user runs the printed recovery command, then the files return exactly as they were.
- **AC-10:** given any other command, when this change is applied, then it keeps deleting no file, branch, or tag, and the skill text, `README.md`, `docs/index.html`, and the CLI contract name `archive` as the only exception.

## Impacts and verifications

- **Risk triggers:** public contract change, irreversible operation
- **Affected files, consumers, and contracts:** `skills/sdlc-lite/scripts/sdlc.py` (new subcommand, ID allocation, `check`, `backlog`, `new`, target resolution; new Git subcommands `tag` and `rm` in `run_git`); `tests/test_sdlc.py`; `skills/sdlc-lite/SKILL.md`, a new `commands/archive.md`, `guidelines/workflow.md`, `agents/openai.yaml` if it lists commands; `README.md`, `docs/index.html`, `docs/specs/cli-contract.md`. Public contract: a new skill command and subcommand, and a new `check` warning where there was an error; no contracted `--json` field or value is removed, renamed, or retyped. Irreversible: the files stay reachable only through the tag (and branch history), so deleting an unpushed tag can lose them.
- **Applicable verification gate:** `python3 -m unittest tests/test_sdlc.py`; `python3 tools/skill-security-gate.py`; manual consistency, link, and diff review of the documentation; an end-to-end archive and recovery in a temporary repository.

## Technical decision

- **Decision (2026-12-27):** the tag is the only record of an archive. `sdlc archive <type> <id|slug> [--undelivered]` does the whole operation, and `new`, `check`, `backlog`, `state`, and `round` read `refs/tags/archive/` instead of a registry file.
- **Rationale and accepted tradeoffs:** the backlog item already decides tag plus removal commit, and that the tag reserves the ID, validates references, and allows recovery. A registry file would be a second source of truth, a hand-editable `.sdlc/` file, and a merge-conflict point, so no other option is viable. Accepted cost: a clone without the tags does not see the reservation or the references until the tags are pushed and fetched.

## Tasks

The two tasks share no write path and neither waits for the other: the command signature and behavior are fixed above.

- **T015-01 — `sdlc archive` and tag-aware tool.**
  - **Criteria:** AC-01 to AC-09
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`
  - **Acceptance:** given a temporary repository with items of each type, when `sdlc archive` and the affected subcommands run, then AC-01 to AC-09 hold, including the refusals and the rollback.
  - **Test:** new tests in `tests/test_sdlc.py`, failing before the change.
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`; `python3 tools/skill-security-gate.py`
- **T015-02 — `archive` command and documentation.**
  - **Criteria:** AC-04, AC-10
  - **Write paths:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/commands/archive.md`, `skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/agents/openai.yaml`, `README.md`, `docs/index.html`, `docs/specs/cli-contract.md`
  - **Acceptance:** given the documented command, when an agent follows it, then it runs only on the user's request, previews, asks before archiving an undelivered item, and reports the tag to push; no text still says without exception that nothing is ever deleted.
  - **Test:** consistency, link, and diff review against the tool's behavior.
  - **Gate:** `python3 tools/skill-security-gate.py`
