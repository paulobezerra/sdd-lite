# Changelog

All notable changes to SDLC Lite (formerly SDD Lite) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

> **Breaking / Incompatible Change:** the project is now **SDLC Lite** (formerly SDD Lite), and every `sdd` name is now `sdlc`: the skill and repository are `sdlc-lite` (`npx skills add paulobezerra/sdlc-lite -g`, `$sdlc-lite` or `/sdlc-lite`), the artifact folder is `.sdlc/`, and the CLI is `scripts/sdlc.py`. The old folder is not read: in an existing project run `git mv .sdd .sdlc`. The approval check of an item approved before the rename cannot find the file at its `Approved commit`. Steps in [Upgrading from SDD Lite](README.md#upgrading-from-sdd-lite).

> **Positioning:** SDLC Lite is presented as a lightweight SDLC for governing AI use, not as an alternative to spec tools; its goal, values, and decision rule were rewritten.

> **Breaking / Incompatible Change:** the single `.sdlc/backlog.md` and the backlog preference that `init` saved are no longer used, and there is no migration. Existing content stays in your file; write it again as fronts with `$sdlc-lite backlog` if you want it.

> **Breaking / Incompatible Change:** SDLC Lite now stores all project artifacts under `.sdlc/` and `.sdlc/specs/` and no longer carries legacy compatibility rules or automatic fallbacks for V1 `.specs/` repositories. Existing V1 projects **must migrate** before using this version rather than running mixed `.specs/` and `.sdlc/` directories.

### Added

- **Living documentation (item 011):** the optional `doc` command (`doc`, `doc <id>`, `doc <area>`) writes the behavior of the system as it is today, read from the code, to `docs/specs/<capability>.md` (OpenSpec format), and hard-to-reverse decisions to `docs/decisions/NNNN-<title>.md` (MADR). `sdlc check <file>` validates both formats; `.sdlc/keywords.properties` holds the requirement words for documentation not in English. It commits nothing. A project that already keeps other files in `docs/specs/` or `docs/decisions/` sees them checked only when named.
- **Backlog by front (item 010):** the optional `backlog` command writes `.sdlc/backlog/<front>.md` (objective plus ordered items, no execution state); `sdlc new spec|bug --from-backlog <Key>` turns an item into a spec or bug, so `spec SDLC-011` works directly (`<front>/<item>` also works; an item without a `Key` gets the next free `NNN`; a `Key` used in more than one front is refused) and links both ways; the approval commit carries the item's `ID` line; `sdlc backlog` shows each item's state and whether a front is finished. `bug.md` gained the `Origin:` header. A front can be written from any source the agent can read (request, file, link, or connected tool); a task identifier from the source becomes the item's `Key`, and without one `backlog` offers once to number the items (`CHECKOUT-01`, `CHECKOUT-02`).
- **Front validation (item 010):** `sdlc check .sdlc/backlog/<front>.md` validates a front's structure, not its prose, naming line and reason; `sdlc backlog` and `sdlc new --from-backlog` refuse an invalid front with the same messages, and `backlog` checks every write before offering a commit. Editing a front by hand is strongly discouraged.
- **Change mode (instruction as the contract, item 009):** `code "<instruction>"` records the instruction as `I-NN` items in `.sdlc/changes/<ID>[-slug]/execution.md` and implements it directly, with no spec, plan, or approval; `review` audits the delivery against the instruction and the recorded `Risk triggers`. Only the 5 risk triggers stop the agent, with one warning (follow without a spec, open the spec now, or skip that part) before any change. `code <ID> "<instruction>"` on a delivered item is a round: a dated entry in its `execution.md` and `review.md`, on a branch the user chooses, with `Pending round: N` on top of `review.md` until `review` writes the round. Rules live in the new conditional `guidelines/change.md`.
- **External IDs and links:** `sdlc new --id` accepts 1 to 16 characters of letters, digits, `_`, `-`, and `.` (never reformatted); task IDs are `T<ID>-XX` and `B<ID>-XX`; the optional `Relates to:` header is read, validated, and exposed in `--json`; `sdlc new change` and `--relates-to` were added.
- **`sdlc round`:** reports the branch situation of a delivered item (fetching `origin` references only) and executes the user's `continue`/`new` choice without rebasing or force-pushing; on any Git failure it shows Git's error and stops. `sdlc check --round` and change records report approval problems as `warnings`; `sdlc evidence` works without an upstream contract; `sdlc state` can return an approved spec or bug to its pre-approval status and refuses a change record.

### Changed

- **`sdlc.py` quality (round 2 of item 007):** `new` and `round` take `--base <branch>` and `--branch-name <name>` (an item's own branch is read from its `Branch` header, so a round finds a branch off the usual pattern); `new` and `round --branch new` no longer require a clean tree (the user's changes stay untouched and out of the tool's commits, and Git's own error is shown when it refuses the switch; `round --branch continue` still needs a clean tree because it merges); the regenerated `.sdlc/index.md` goes into the `C2` approval commit; one table of item kinds and statuses, shared helpers for sections, `state`, and `check`; most tests run in the same process.
- **Stateless project context:** `project-context.md` and `implementation.md` hold only stable facts; the "Current state and known risks" section is gone from the template and from `init`, and `init` is no longer suggested after each feature. `sdlc new` and `sdlc check` now refuse (non-zero, no writes) when either file is missing, so `init` is the mandatory first command and the only one that runs without them. Updated `README.md` and `docs/index.html`.
- **Artifact directory layout (breaking):**
  - `.specs/` → `.sdlc/`
  - `.specs/features/` → `.sdlc/specs/`
  - `.specs/bugs/` → `.sdlc/bugs/`
- Updated all skill instructions, templates, `README.md`, and `docs/index.html` to use `.sdlc/`, `.sdlc/specs/`, and `.sdlc/bugs/`.

### Removed

- **Old backlog (breaking):** `init` no longer asks the backlog preference or creates `.sdlc/backlog.md`; `sdlc.py` no longer reads it to reserve IDs; `spec` drops the backlog-ID lookup and collision rules; the item statuses are gone.
- **All legacy compatibility rules (breaking):** Removed every legacy-format compatibility rule and fallback branch from `skills/sdlc-lite/`, `README.md`, and `docs/index.html` (missing `init` preferences preserving legacy behavior, old validation/approval field normalization, older specs/bugs missing readiness or credentials sections, older plans without `Execution waves` or using task checkboxes, older features/bugs without a recorded branch, legacy `code` tasks without declared `Write paths`, and legacy `execution.md` entries without decision fields).

### Added

- Standalone one-time V1 migration utility outside the skill: [`tools/migrate-v1.py`](tools/migrate-v1.py) (Python standard library only, verified on Python 3.13) and its usage guide [`tools/README.md`](tools/README.md).

### Migrating from V1

Existing V1 repositories using `.specs/` must migrate once using [`tools/migrate-v1.py`](tools/migrate-v1.py) (see [`tools/README.md`](tools/README.md) for full details) instead of running mixed `.specs/` and `.sdlc/` directories. Finish any in-progress features before migrating and start from a clean Git working tree:

```bash
# 1. Preview all planned moves, living root-file updates, and external .specs references (read-only)
python3 tools/migrate-v1.py

# 2. Apply folder moves (git mv) and update living files directly at .specs/ root
python3 tools/migrate-v1.py --apply

# Optional: also update and stage tracked files outside .specs/ (e.g., AGENTS.md, CLAUDE.md, .gitignore)
python3 tools/migrate-v1.py --apply --update-external

# 3. Inspect all staged changes before committing
git diff --staged
```

Historical artifacts under `.specs/features/` and `.specs/bugs/` are moved via `git mv` with their contents untouched. The script never deletes files and never commits or pushes automatically.
