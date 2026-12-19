# Code execution record — 024-telegram-host-control-daemon

## T024-01 — Activate and verify one private Telegram connection (attempt 1)

- **Kind:** spec task
- **Requirements / task / finding:** S024-01, S024-02, T024-01
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** bbb0352
- **Changed paths:** `skills/sdd-lite/scripts/telegram_daemon.py`, `skills/sdd-lite/commands/telegram-bot.md`, `skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`, `.autopilot/test_telegram_activation.py`
- **Checks and results:**
  - `python3 .autopilot/test_telegram_activation.py -v`: 8/8 tests passed in 6.631s (migration guard, TTY/0600 permission enforcement, first pairing with fake Telegram HTTP server and PTY, group/foreign chat filtering, same-project single-poller reactivation and locked advertisement, 3-attempt exhaustion and TTL expiry, project switch, idempotent `off`, `status`, untrusted PID rejection, `AuthenticatedRouter`, and `check.py` characterization).
  - `python3 .autopilot/check.py`: passed (`OK: 17 files, 10 commands`).
  - Manual README/site and command consistency review: `telegram-bot` command, security claims, fresh-checkout example, prerequisites, and limitations match across `telegram-bot.md`, `SKILL.md`, `README.md`, and `docs/index.html`.
- **Decisions:**
  - D-01 — Use a private `0700` Unix domain socket (`daemon.sock`) under `~/.config/sdd-lite` (overridable via `SDD_TELEGRAM_CONFIG_DIR`) for foreground `on` IPC (`begin_activation`, `wait_activation`, `cancel_activation`, `ping`, `shutdown`) and advertise lock/availability in `$HOST_RUN/daemon-state.json`. Basis: S024-01, S024-02. Reason: Keeps OTPs in daemon memory without writing them to disk or logs, supports single-poller same-project reactivation, and lets `host-deliver.sh` / `telegram_runtime.py` inspect availability per checkout. Alternatives: signal + file-based IPC (rejected because OTP would touch disk or require extra pipes).
  - D-02 — Validate daemon process identity using `daemon.json` ownership/0600 check, `/proc/<pid>/cmdline` + `/proc/<pid>/stat` start token on Linux (or `ps` `uid,lstart,command` on macOS/fallback), and `daemon.sock` `ping` verification. Basis: S024-01. Reason: Prevents PID-reuse spoofing across Linux and macOS using Python stdlib only. Alternatives: PID file only (rejected by S024-01).
- **Task review:** orchestrator, passed, 0 rounds (gate re-run and diff/write-path check passed)
- **Upstream deficiency:** None
- **Limits:** Telegram API calls tested against a local fake HTTP server (`SDD_TELEGRAM_API_BASE`) rather than live `api.telegram.org`.
## T024-02 — Both delivery paces publish real status and honor scoped controls (attempt 1)

- **Kind:** spec task
- **Requirements / task / finding:** S024-03, S024-04, S024-05 (runner safe points and handoff)
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 5cb7fd6
- **Changed paths:** `skills/sdd-lite/scripts/telegram_runtime.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_telegram_runner.py`
- **Checks and results:**
  - `sh -n skills/sdd-lite/scripts/host-deliver.sh && python3 -m py_compile skills/sdd-lite/scripts/deliver.py skills/sdd-lite/scripts/telegram_runtime.py` — exit 0
  - `python3 .autopilot/test_telegram_runner.py` — Ran 7 tests in 8.471s, OK (fake `deliver.py` and controlled protocol peer)
  - `python3 .autopilot/test_delivery.py` — Ran 51 tests in 172.089s, OK
- **Decisions:**
  - D-01 — Keep `RUN_ID="$$-$(date +%s)"` for `host-deliver.sh` projection recovery and use a separate random `TG_RUN_ID` (UUID4 hex) for `telegram_runtime.py` protocol records. Basis: S024-04 random run ID and existing `projection_action` owner format (`\d+-\d+`). Reason: Avoids breaking legacy projection journal validation. Alternatives: Modifying `projection_action` regex (rejected to preserve existing recovery contract).
  - D-02 — Place Telegram host protocol files under `$HOST_RUN/telegram/` (`daemon.json`, `run.json`, `events.jsonl`, `requests/`, `responses/`, `controls/control.json`, `used_nonces.json`) with owner-only `0700`/`0600` permissions and atomic writes. Basis: S024-03, S024-04, S024-05. Reason: Isolates protocol state from `$HOST_RUN` logbook/temp files and supports generation-scoped validation and rotation-safe event reading. Alternatives: Flat files in `$HOST_RUN` (rejected for clarity and isolation).
- **Task review:** skipped (independent Review follows)
- **Upstream deficiency:** None
- **Limits:** None
## T024-03 — Live status reads the real runner volume without AI (attempt 1)

- **Kind:** spec task
- **Requirements / task / finding:** S024-03, T024-03
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** `a2b79a4`
- **Changed paths:** `skills/sdd-lite/scripts/telegram_status.py`, `.autopilot/test_telegram_status.py`
- **Checks and results:** `python3 .autopilot/test_telegram_status.py -v` (6 tests passed in 0.003s, deterministic fake Docker/git boundaries); `python3 .autopilot/check.py` (passed: OK: 16 files, 9 commands).
- **Decisions:** D-01 — Added a minimal `.autopilot/compose.yml` YAML fallback parser in `resolve_compose_target` when `docker compose config --format json` is unavailable or fails without `.env`. Basis: S024-03 (resolve volume/image from the same Compose configuration as the runner). Reason: keeps volume/image resolution working in environments or tests without `.env` or `docker compose`. Alternatives: requiring `docker compose config` only (rejected: fails when `.env` vars are unset).
- **Task review:** orchestrator, pass, 0 rounds
- **Upstream deficiency:** None
- **Limits:** Docker helper execution was verified against deterministic fake `docker`/`git` boundaries; live host Docker daemon was not invoked in this container.
- **Remaining work / next step:** None
