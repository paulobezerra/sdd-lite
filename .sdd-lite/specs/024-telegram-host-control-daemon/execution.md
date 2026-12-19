# Code execution record — 024-telegram-host-control-daemon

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
- **Remaining work / next step:** None
