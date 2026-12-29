# Code execution record — 015-archive-command

**ID:** 015-archive-command · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## References

- **Approved commit:** 2342b1b
- **Base commit:** c01180d
- **Delivery commits:**
  - 6e3f115: feat(T015-01): archive items and fronts under a tag and read the tags
  - 7ff461f: feat(T015-02): add the archive command and document it as the only deletion
  - b055b07: docs(T015-01, T015-02): record execution
  - d8b968f: fix(R-01): delete the archive tag when the index cannot be restored
- **Changed files:**
  - `.sdlc/specs/015-archive-command/execution.md`
  - `README.md`
  - `docs/index.html`
  - `docs/specs/cli-contract.md`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/agents/openai.yaml`
  - `skills/sdlc-lite/commands/archive.md`
  - `skills/sdlc-lite/guidelines/workflow.md`
  - `skills/sdlc-lite/scripts/sdlc.py`
  - `tests/test_sdlc.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T015-01 | `python3 -m unittest tests/test_sdlc.py` (new archive tests, before the change) | fail | 1 | Expected red: 9 failures and 3 errors, no `archive` subcommand |
| T015-01 | `python3 -m unittest tests/test_sdlc.py` (111 tests) | pass | 0 | |
| T015-01 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T015-01 | End-to-end archive and recovery through the command line in a temporary repository | pass | 0 | |
| T015-02 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| T015-02 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 | |
| T015-02 | `sdlc check docs/specs/cli-contract.md`; manual consistency, link, and diff review against the tool's behavior and `archive --help` | pass | 0 | |
| R-01 | `python3 -m unittest tests.test_sdlc.TestSdlcArchive.test_locked_index_leaves_no_tag_and_shows_git_error` (before the fix) | fail | 1 | Expected red: only the restore error was reported |
| R-01 | `python3 -m unittest tests/test_sdlc.py` (112 tests) | pass | 0 | |
| R-01 | `python3 tools/skill-security-gate.py` | pass | 0 | |

## Acceptance criteria

- **Covered:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10
- **Pending:** None

## Spec deviations

- D-01 — `sdlc archive` also takes `--base`. Basis: AC-04, T015-01. Reason: the delivered rule needs `origin/<base>`, as in `backlog`, when the project context declares none. Alternatives: refuse without a declared base.
- D-02 — The tag of a numbered item uses its `NNN` even when the full folder name is given; other IDs are used as typed. References are matched against the folder found at the tagged commit, so both forms stay reserved. Basis: AC-01, AC-06. Reason: one tag name per numbered item. Alternatives: the folder name as tag name.
- D-03 — "Deleted without archiving" is read from the history of the current branch only (`git log --full-history HEAD`). Basis: AC-08. Reason: a folder that only exists on an unmerged branch was not deleted and stays an error, as before. Alternatives: `--all`.
- D-04 — Git-ignored files in the item also refuse the archive. Basis: AC-03. Reason: they would stay on disk, outside the tag, and keep the folder alive. Alternatives: none.
- D-05 — The index row is removed from the committed `index.md` and from the working copy instead of regenerating the file. Basis: AC-01, AC-03. Reason: rows of uncommitted specs must not enter the removal commit. Alternatives: `sync_index`.
- D-06 — The merge-conflict refusal shared with approval now reads `<file> has a merge conflict`, without "Cannot approve". Basis: AC-05. Reason: `archive` reuses that snapshot. Alternatives: a second snapshot function.
- D-07 — R-01's write paths are `skills/sdlc-lite/scripts/sdlc.py` and `tests/test_sdlc.py`; the tag is deleted even when restoring the index fails, and both Git errors are reported, the original first. Basis: R-01. Reason: the finding names no paths, and a restore failure must not be hidden. Alternatives: delete the tag before restoring; drop the restore error.

## Pending items

- None
