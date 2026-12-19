# feat: unify feature and spec workflow and migrate to .sdd-lite (021)

## Delivered changes

- Unified the `feature` and `spec` stages into a single `spec` command, template (`skills/sdd-lite/templates/spec.md`), and `spec → plan → code → review` flow; retired `skills/sdd-lite/commands/feature.md` and `skills/sdd-lite/templates/feature.md`.
- Updated default artifact paths to `.sdd-lite/` (`.sdd-lite/specs/NNN-name/` on `spec/NNN-name`, `.sdd-lite/bugs/NNN-name/` on `fix/NNN-name`), updated `SKILL.md`, `agents/openai.yaml`, commands, guidelines, templates, `README.md`, and `docs/index.html`, and kept this repository's own `.specs/` layout untouched on the `021` branch for v1 compatibility.
- Added recoverable `.specs/` → `.sdd-lite/` migration in `skills/sdd-lite/commands/init.md` (`.sdd-lite-migration.json` journal, symlink retargeting, byte-preserving historical artifacts and backlog items, live legend update to `spec`/`spec created`) and early migration/dual-root guards across all non-Init commands, `skills/sdd-lite/scripts/deliver.py`, and `skills/sdd-lite/scripts/host-deliver.sh`.
- Updated unattended delivery (`deliver.py`, `host-deliver.sh`, `.autopilot/test_delivery.py`) for unified `spec`+`plan` drafting and joint approval, mapped legacy replacement discovery/adoption, `INTEGRATION_BRANCH` agreement, `SDD_LITE_DELIVERY_SUMMARY` export, locked legacy `.specs/` projections for installed hooks, worktree-scoped consolidated release draft ownership (`pr.md`), verified per-item/end-of-run host proofs, and v1 `021` bootstrap checkpoint import/pause handling.

## Open issues and decisions before merge

None open in [review.md](review.md) (`Status: complete`, audited HEAD `ad0b86c`). Limits: `origin/feature/021-unify-feature-and-spec` is not pushed, and live Docker container execution and real host-side `release/v2.0` v1 logbook/push steps were not exercised in this local review. This draft conveys neither approval nor publication.

## Verification

- `python3 .autopilot/check.py` — passed (`OK: 16 files, 9 commands`, current run on `ad0b86c`).
- `python3 .autopilot/test_delivery.py` — passed (`Ran 37 tests in 241.304s`, `OK`, current run on `ad0b86c`; uses local fixture remotes and fake agent/hook runners).
- `git diff --check $(git merge-base release/v2.0 HEAD)..HEAD` — passed (exit 0, current run on `ad0b86c`).
- `sh -n skills/sdd-lite/scripts/host-deliver.sh` — passed (`syntax ok`, current run on `ad0b86c`).

## After merge

- After merging `021` to `release/v2.0`, switch to the v2 skill, run `$sdd-lite init` on `release/v2.0` to migrate `.specs/` to `.sdd-lite/`, and commit and push the migration before resuming unattended delivery with `022`.
