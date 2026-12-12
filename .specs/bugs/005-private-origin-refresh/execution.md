# Code execution record — 005-private-origin-refresh

## B005-01 — Preflight follows `main` after it advances on the remote (attempt 1)

- **Kind:** bug task
- **Requirements / task / finding:** [B005-01](bug.md#tasks)
- **Status:** SUCCESS
- **Agent:** general-purpose (model haiku)
- **Commit:** `85ac359b41a2d1a4386adf23ac9aeeb9009fc872` (`fix(B005-01): read the private origin without moving the remote ref`)
- **Changed paths:**
  - `skills/sdd-lite/scripts/deliver.py` (`prepare()`, private-base branch: the fetch now has no destination ref and the tip is read with `git --git-dir <private> rev-parse refs/heads/main`; no `+` added)
  - `.autopilot/test_delivery.py` (imports `shlex`; two regression tests in `DeliverySimulationTests`: `test_check_follows_main_pushed_after_first_check`, `test_check_diverged_private_delivery_keeps_private_main`; module helpers `git()` and `run_check()`)
- **Checks and results:**
  - Before the fix: `python3 .autopilot/test_delivery.py` on the unchanged `deliver.py`: `Ran 8 tests`, `FAILED (failures=2)`. Both new tests failed with `git fetch failed`:
    - `test_check_follows_main_pushed_after_first_check`: `1 != 0`, output `FINISHED with an error: git fetch failed`.
    - `test_check_diverged_private_delivery_keeps_private_main`: `'diverged' not found in '- 16:54:08 FINISHED with an error: git fetch failed'`.
    - The other 6 tests passed.
  - After the fix: `python3 .autopilot/test_delivery.py`: `Ran 8 tests in 54.322s`, `OK`, exit 0.
  - `python3 .autopilot/check.py`: `OK: 17 files, 10 commands`, exit 0.
  - `git diff` before commit: `deliver.py` 2 lines replaced (1 removed fetch/rev-parse pair, no other lines); `test_delivery.py` +59 lines. `git status` afterwards showed only `.specs/bugs/005-private-origin-refresh/` untracked.
- **Decisions:** None
- **Task review:** orchestrator, passed with 0 correction rounds. Commit paths match the slot and the declared write paths. Re-run at `85ac359`: `python3 .autopilot/test_delivery.py` → 8 tests OK; `python3 .autopilot/check.py` → OK. The new tests against the `origin/main` version of `deliver.py`, in a temporary copy: both fail with `git fetch failed`, the other 6 pass
- **Upstream deficiency:** None
- **Limits:** Not verified against the real Docker container, which runs the installed copy of the skill (`SDD_SKILL`); the installed copy is not updated by this commit. The commit trailer uses `Claude Opus 5.5` as the brief requires, while the session attribution reminder names Haiku 5.5. No push was made.
- **Remaining work / next step:** None for B005-01. Review (`review 005`) is a separate stage.
