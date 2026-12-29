# REVIEW — Archive command

**Source:** [spec.md](spec.md) · **Date:** 2026-12-28 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** 0 critical, 0 major, 2 minor open (`R-02`, `R-03`), `R-01` resolved, no `P-NN`; awaiting user acceptance

## Baseline and limits

- Contract: `spec.md` at `Approved commit: 2342b1b`, no `plan.md`. `sdlc check 015 --stage review` passed.
- Branch `feature/015-archive-command`, `HEAD` b055b07, in the worktree `../sdlc-lite-015`. Audited diff `c01180d..HEAD`: 6e3f115 (T015-01), 7ff461f (T015-02), b055b07 (execution record). `execution.md`: `Mode: direct`, `Status: SUCCESS`, no pending items.
- Working tree: only the untracked `.idea/`, which is not part of the delivery.
- Publication not proven: the branch tracks `origin/main` and is 5 commits ahead of the local reference; `git ls-remote` listed no `feature/015` branch. Nothing was fetched.
- Scope: every changed file is in a declared write path, besides `execution.md`. No restore command, item-level archive inside a front, bulk archive, or tag push was added.
- Run now (2026-12-28, Linux): `python3 -m unittest tests/test_sdlc.py` (111 tests, pass); `python3 tools/skill-security-gate.py` (pass, one approved `AST4`); `git diff --check` (clean); `sdlc check docs/specs/cli-contract.md` (pass); archive preview, apply, and recovery of a bug through the command line in a temporary repository (files identical after recovery, no tag on the remote); probes for a locked index, a partial external ID, an archived Key in `new --from-backlog`, and a project root below the Git root.
- Not run: merge with the parallel items 014, 016, and 017.

### Re-audit of the `R-01` correction (2026-12-28)

- `HEAD` ff1e010, audited diff `b055b07..HEAD`: d8b968f (fix) and ff1e010 (execution record). It changes only `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py` (both declared write paths), and `execution.md` (`Status: SUCCESS`, no pending items). `sdlc check 015 --stage review` passed again.
- Run now (2026-12-28, Linux): `python3 -m unittest tests/test_sdlc.py` (112 tests, pass); `python3 tools/skill-security-gate.py` (pass, one approved `AST4`); `git diff --check c01180d..HEAD` (clean).
- Publication still not proven: `git ls-remote` lists no `feature/015` branch; the branch is 7 commits ahead of the local `origin/main` reference. Nothing was fetched.
- The other checks under "Baseline and limits", the command-line run and probes included, are from the first audit and were not repeated. The merge with 014, 016, and 017 is still not run.

## Verified requirements

- **AC-01** (T015-01): tag on the previous `HEAD`, one removal commit, spec index row removed, nothing pushed, push and recovery commands printed. Tests, plus the command-line run now. Met.
- **AC-02** (T015-01): a delivered front is removed in one commit and item folders stay. Test. Met.
- **AC-03** (T015-01): refusals for uncommitted or untracked files, unknown type or front, ambiguous ID, and existing tag (with rename commands) leave tags, files, and index unchanged; other changes stay out of the commit. Tests. Met, with the partial-ID exception in `R-02`.
- **AC-04** (T015-01, T015-02): undelivered items and fronts, and empty fronts, need `--undelivered`; `commands/archive.md` passes it only after the user's yes. Test and reading. Met.
- **AC-05** (T015-01): a commit refused by a hook leaves tag, files, index, and staging area as before. Test. Met, including the locked-index refusal of `R-01` (test run at re-audit).
- **AC-06** (T015-01): archived IDs are not reused, `Relates to` passes, and `check`, `state`, and `round` name the tag only when nothing on disk matches. Test and probe. Met.
- **AC-07** (T015-01): front item state comes from the tag, with no `missing` warning. Test. Met.
- **AC-08** (T015-01): deletion by hand warns (`DELETED_RELATED_ID`); an ID that never existed is an error. Test. Met.
- **AC-09** (T015-01): the recovery command restores identical files. Test and command-line run. Met.
- **AC-10** (T015-02): `SKILL.md`, `README.md`, `docs/index.html`, and the CLI contract name `archive` as the only command that deletes; no other command gained a deletion in the diff. Met.
- **Risk triggers:** `public contract change, irreversible operation` matches the diff. There is no `Alternatives` section; "Technical decision" records why no other option is viable. No finding. The `--json` changes are additions, so `schema_version` stays 1.

## Findings

- **R-01 — A locked index leaves the archive tag behind.** **Severity:** minor. **Status:** resolved (re-audit 2026-12-28): d8b968f deletes the tag even when the index restore fails and reports both errors, the original first; `test_locked_index_leaves_no_tag_and_shows_git_error` passes and checks that the repository state is unchanged. **Evidence:** with `.git/index.lock` present, `archive spec 001 --undelivered --apply` is refused with "Failed to restore the staged .sdlc/index.md", the files are intact, and `git tag` still lists `archive/spec/001`. In `cmd_archive`, `restore_index()` raises before `tag -d` runs. Bugs, changes, and fronts restore no index path, so this was reproduced for specs only. **Impact:** the next try says the ID was archived before, although it was not, and the user must remove the tag by hand. `README.md` and `SKILL.md` say a Git refusal changes nothing. **Correction:** delete the tag even when the restore fails (for example, delete it first or use `try`/`finally`) and keep Git's original error. **Acceptance and test:** a test with `.git/index.lock` leaves no tag.
- **R-02 — A partial external ID archives another item.** **Severity:** minor. **Status:** open. **Evidence:** with only `.sdlc/changes/PROJ-7`, `archive change PROJ --undelivered` previews `tag archive/change/PROJ` over `.sdlc/changes/PROJ-7`. `archive_source` uses `folder_matches_id`, the prefix match that `check` and `state` already use. **Impact:** a mistyped ID selects an item and names its tag wrongly. The preview shows the folder, several matches are refused, and the item stays recoverable. **Correction:** for external IDs, accept the full folder name or an ID the artifact itself declares, or have the procedure confirm the folder when it differs from what was typed. **Acceptance and test:** `archive change PROJ` is refused or asks, and `archive change PROJ-7` works.
- **R-03 — Two texts still describe the old `Relates to` rule.** **Severity:** minor. **Status:** open. **Evidence:** `skills/sdlc-lite/guidelines/workflow.md:46` says `sdlc check` errors on an ID matching no item folder; `docs/specs/item-creation.md:57` says `--relates-to` refuses such an ID. Archived IDs now pass both, and a deleted one only warns. **Impact:** the frozen contract contradicts AC-06 and AC-08; the tool's behavior is correct. Rated minor because the alignment convention covers command names, flows, and paths, which are all correct. **Correction:** one sentence in each file. **Acceptance and test:** both texts mention archived and deleted IDs, and `sdlc check docs/specs/item-creation.md` passes.

## Decision audit

None. `D-01` to `D-07` are consistent with the acceptance criteria and the project conventions.

## Conclusion

`Result: pass`. Both mandatory gates passed again at the re-audit, `R-01` is resolved, and no critical or major finding is open. The two open minor findings (`R-02`, `R-03`) are advisory and do not require another round. `CHANGELOG.md` has no entry for the new command; it was not in the approved write paths, so this is only a note. `pass` completes the review audit only; it does not close, merge, or accept the delivery. Final acceptance belongs to the user. No feature PR draft was written: the project context saves no enabled preference.
