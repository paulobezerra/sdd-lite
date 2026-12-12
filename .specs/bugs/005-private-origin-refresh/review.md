# REVIEW — Autopilot preflight fails after `main` advances on the remote

**Source:** bug: [bug.md](bug.md) · [execution.md](execution.md) · **Date:** 2026-12-12 · **Status:** complete

## Baseline and limits

- **Audited:** `fix/005-private-origin-refresh` at `6fcd41a`, against `origin/main` at `f27154f`. Four files changed: `deliver.py` (2 lines replaced), `.autopilot/test_delivery.py` (+59 lines), `bug.md` and `execution.md`.
- **Independence:** limited. The session that wrote the diagnosis and did the task review also ran this audit, at the owner's request. The code was written by another model (Haiku).
- **Publication:** none. `origin` has no `fix/005-private-origin-refresh` branch.
- **Not proven in the real container:** the failure with the old script. The installed skill could not be read there (see Conclusion), and the private origin has since moved forward, so that state is gone. The failure is proven in temporary projects.

## Verified requirements

**B005-01, `main` advanced and was pushed.** `prepare()` now fetches the private branch with no destination ref and reads its tip in the private repository, as `bug.md` defines. No `+` was added, and no other fetch, message or option changed.

- `python3 .autopilot/test_delivery.py` at `6fcd41a`: 8 tests OK.
- `python3 .autopilot/check.py`: OK.
- Real container, running the branch's script with `--check`: `CHECK OK`, exit 0. The private `main` moved from `3e4e8f4` to `f27154f`, equal to `main`. This repository was in the state that `bug.md` describes.

**B005-01, real divergence.** The check exits 1 with the "diverged" message and the private `main` is unchanged. Covered by a regression test and by a separate reproduction script.

**Regression tests.** Both new tests protect behavior and should stay. Earlier evidence from the task review, with the same code: against the old `deliver.py`, both fail with `git fetch failed` and the other 6 pass.

**Preserved behavior,** run in temporary projects:

- A commit on `main` that was not pushed: `CHECK OK`.
- A private origin ahead of `main`, as when a run is resumed: `CHECK OK`, and the private tip is kept.
- Updates of the private origin still go through `private_update()`, with its ancestry and compare-and-swap checks.

**Execution record.** Commit, paths and results match the repository.

## Findings

None.

## Decision audit

None. The execution entry has no `D-NN`, no upstream deficiency, and a completed task review.

## Conclusion

The bug is fixed and its acceptance is met, with no open finding.

Outside this bug, the audit found that `/skill` is empty in the running container. The installed skill folder was replaced on the host at 16:50 (UTC-3), after the container was created, so the mount points to a deleted folder. The autopilot cannot start until the container is recreated. The installed copy also still has the old `deliver.py`; update it after the merge, then recreate the container, keeping its volumes.
