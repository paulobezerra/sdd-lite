# PLAN — Telegram host control daemon

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** proposed

## Delivery strategy

Four tasks. T024-01 delivers the working daemon (lifecycle, onboarding, OTP, notifications, button callbacks). T024-02 (Telegram commands) and T024-03 (`host-deliver.sh` hooks) are independent and run in parallel after it. T024-04 documents the command. Every increment leaves existing behavior unchanged: the daemon is opt-in and the shell hooks do nothing without `telegram.active`.

## Tasks

- **T024-01 — Owner can start, pair and be notified by the daemon.**
  - **Requirements:** S024-01, S024-02, S024-03, S024-04, S024-05 (daemon side: buttons write `decision`).
  - **Precondition:** none.
  - **Scope:** `telegram_daemon.py` with `on|off|status`, flock/pid/state files, onboarding, OTP, chat filter, long polling, logbook tailing, notifications, BLOCKED inline buttons and callbacks writing `$HOST_RUN/decision`, lazy dispatch of `/status`, `/backlog`, `/sdd` to `telegram_commands.handle` (reply "unavailable" if the module is absent), and `/start`.
  - **Write paths:** `skills/sdd-lite/scripts/telegram_daemon.py`, `.autopilot/test_telegram.py`.
  - **Acceptance:** given a fake Telegram API, when `on` runs and the owner sends the correct code, then the daemon verifies, saves the chat ID and notifies; wrong/expired codes, foreign chats and a loose-permission env file are rejected silently or with an error and no secret is printed.
  - **TDD/characterization:** tests for OTP, filter, mode 600, redaction, five events and callbacks fail before implementation.
  - **Gate:** `python3 .autopilot/test_telegram.py`.
  - **Dependencies:** none.
  - **Complexity:** 3

- **T024-02 — Owner can query status, queue ideas and run safe commands from Telegram.**
  - **Requirements:** S024-06, S024-07, S024-08.
  - **Precondition:** T024-01 merged (dispatch contract `handle(ctx, text) -> reply`).
  - **Scope:** `telegram_commands.py`: `/status` (logbooks, `git log`, quota lines), `/backlog` queue-and-flush, `/sdd` allowlist, lock check, push prohibition, commit-confirmation buttons.
  - **Write paths:** `skills/sdd-lite/scripts/telegram_commands.py`, `.autopilot/test_telegram_commands.py`.
  - **Acceptance:** given fixtures and a temp git repo, when each command runs, then results match Spec S024-06..08 including refusals for `code`, locked writes and `push`/`origin` arguments.
  - **TDD/characterization:** tests fail before the module exists.
  - **Gate:** `python3 .autopilot/test_telegram_commands.py`.
  - **Dependencies:** T024-01.
  - **Complexity:** 3

- **T024-03 — `host-deliver.sh` obeys Telegram decisions and pause/stop control.**
  - **Requirements:** S024-05.
  - **Precondition:** T024-01 (protocol files).
  - **Scope:** BLOCKED decision wait (`resume` retries once, `skip`, `stop`), a successful retry clears the item from `BLOCKED`, per-feature loop only, per-item `control` gate, no-op without a live `telegram.active`.
  - **Write paths:** `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_telegram_hostdeliver.py`.
  - **Acceptance:** given a fake deliver command that blocks an item, when `decision` is `resume`/`skip`/`stop`, then the run retries/continues/stops; with no active daemon the run is identical to today.
  - **TDD/characterization:** new tests fail first; `python3 .autopilot/test_delivery.py` must keep passing unchanged.
  - **Gate:** `python3 .autopilot/test_telegram_hostdeliver.py` and `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T024-01.

- **T024-04 — The `telegram-bot` command is documented and discoverable.**
  - **Requirements:** S024-01 (docs), S024-02, S024-03.
  - **Precondition:** T024-02 and T024-03 done so the docs describe real behavior.
  - **Scope:** `commands/telegram-bot.md` (instructions: `on` must be run by the owner in a host terminal and why; `off`/`status`; onboarding steps; security limits), rows in `SKILL.md`, `README.md`, `docs/index.html`.
  - **Write paths:** `skills/sdd-lite/commands/telegram-bot.md`, `skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** `python3 .autopilot/check.py` passes with `telegram-bot` documented in all three files and no broken links.
  - **TDD/characterization:** `check.py` fails for the undocumented command before this task.
  - **Gate:** `python3 .autopilot/check.py` and manual documentation/diff review.
  - **Dependencies:** T024-02, T024-03.
  - **Complexity:** 2

## Execution waves

- **Wave 1:** T024-01.
- **Wave 2:** T024-02, T024-03.
- **Wave 3:** T024-04.

## Risks and final verification

Run `python3 .autopilot/test_telegram.py`, `test_telegram_commands.py`, `test_telegram_hostdeliver.py`, `test_delivery.py`, `test_routing.py`, `test_waves.py` and `check.py` on spec completion. Real Telegram is never contacted by tests.
