# BUG — Autopilot preflight fails after `main` advances on the remote

**ID:** 005-private-origin-refresh · **Status:** approved · **Date:** 2026-12-12

**Branch:** `fix/005-private-origin-refresh` (from `origin/main` at `f27154f`).

## Problem

After a first check or run, if `main` advances on the user's remote and the host fetches it (a merged pull request, or a pushed commit), every later `deliver.py` check or run stops with `FINISHED with an error: git fetch failed`.

Expected: preflight accepts the newer `main` and moves the private origin forward, as the comment in `prepare()` states: the base holds "the local commits (backlog, setup), the user's remote as last fetched, and the items already delivered here".

Anyone who runs the autopilot a second time in the same project is affected. Severity: high for unattended use. The message names neither the cause nor a way out, and the only workaround is deleting `private.git` by hand, which is unsafe while it holds deliveries that are not in `main`.

## Reproduction

Reproduced on 2026-12-12 on the host, in temporary projects built with `setup_project` from `.autopilot/test_delivery.py`:

| State after a first `--check` that passed | Result |
|---|---|
| Commit on `main`, pushed to `origin` | exit 1, `git fetch failed`; the same on every retry |
| Commit on `main`, not pushed | exit 0, `CHECK OK` |
| Commit pushed, and the private origin holds a delivery that is not in `main` | exit 1, `git fetch failed` instead of the existing "diverged" message |

This repository is in the failing state now: private `main` is at `3e4e8f4`, while `main` and `origin/main` are at `f27154f`. The check was not run against the real container.

## Root cause

`skills/sdd-lite/scripts/deliver.py:661`, in `prepare()`. To read the tip of the private origin, it fetches into the remote-tracking ref of the user's remote:

`git fetch -q <private.git> refs/heads/main:refs/remotes/origin/main`

The host and the container share `.git`, so after a host fetch `refs/remotes/origin/main` is ahead of the private `main`. The refspec has no `+`, so Git rejects the update as non-fast-forward and `git()` raises `Stop`. This happens before the code that compares the tips, so neither the fast-forward in `private_update()` nor the "diverged" message is reached. A commit that was not pushed passes because `refs/remotes/origin/main` did not move.

The message has no detail because `fetch -q` also hides the rejection line.

## Fix

In `prepare()` only, read the private tip without writing a remote-tracking ref: fetch `refs/heads/{BASE}` from `PRIVATE` with no destination, so its objects are available, and take the tip with `rev-parse` in the private repository. The existing comparison then picks the newest tip, and the existing `private_update()` moves the private origin forward.

A temporary copy with this change gave: pushed commit, `CHECK OK`, with private `main` equal to `main`; unpushed commit, `CHECK OK`; real divergence, exit 1 with the existing "diverged" message.

Do not add `+` to the refspec: it would replace the user's remote tip with the older private one.

Files: `skills/sdd-lite/scripts/deliver.py` and `.autopilot/test_delivery.py`.

Must not change: the options and messages of `deliver.py`; updates of the private origin stay fast-forward only, with the ancestry and compare-and-swap checks; a real divergence still stops preflight and keeps the private origin as it was; nothing is pushed to the user's remote.

Out of scope: the other fetches into `refs/remotes/origin/{BASE}` (lines 626 and 671). In `prepare()` they run after the private origin holds the newest tip, so they fast-forward.

Credentials, permissions, and access: None.

## Open decisions

None.

## Tasks

- **B005-01 — Preflight follows `main` after it advances on the remote.** **Acceptance:** given a private origin created by an earlier check, when `main` advances and is pushed and fetched, then `--check` exits 0 and private `main` equals `main`; given a private origin with a delivery that is not in a `main` that also advanced and was pushed, when `--check` runs, then it exits 1 with the "diverged" message and private `main` is unchanged. **Test:** two regression tests in `.autopilot/test_delivery.py`, one for each case; both fail before the fix with `git fetch failed`. **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_delivery.py`. **Gate:** `python3 .autopilot/test_delivery.py` and `python3 .autopilot/check.py`.

## Notes

The container runs the installed copy of the skill (`SDD_SKILL`), so the fix takes effect there only after the installed skill is updated.
