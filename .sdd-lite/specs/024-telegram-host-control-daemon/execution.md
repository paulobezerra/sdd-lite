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

## T024-05 — Owner can monitor, control and queue ideas end to end (attempt 1)

- **Kind:** spec task
- **Requirements / task / finding:** S024-03, S024-04, S024-05, S024-06, T024-05
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 6a32d24
- **Changed paths:** `skills/sdd-lite/scripts/telegram_daemon.py`, `skills/sdd-lite/scripts/telegram_queue.py`, `.autopilot/test_telegram_integration.py`
- **Checks and results:**
  - `python3 -m py_compile skills/sdd-lite/scripts/telegram_daemon.py skills/sdd-lite/scripts/telegram_queue.py` — exit 0
  - `python3 .autopilot/test_telegram_integration.py -v` — Ran 6 tests in 7.558s, OK (end-to-end batch `host-deliver.sh` events, `Retomar` retry, callback replay rejection, daemon restart cursor dedup, `/status`, `/sdd autopilot status|pause`, `/sdd code` rejection, `/backlog` dirty retry & automatic poll flush, crash-after-backlog-write recovery & concurrent arrival race, runner safe-point dirty backlog pause preserving edits, delegated `/sdd spec` Apply/Commit callback flow)
  - `python3 .autopilot/test_telegram_runner.py` — Ran 7 tests in 8.585s, OK
  - `python3 .autopilot/test_telegram_delegate.py` — Ran 11 tests in 11.407s, OK
  - `python3 .autopilot/test_telegram_activation.py` — Ran 8 tests in 7.231s, OK
  - `python3 .autopilot/test_telegram_status.py` — Ran 6 tests in 0.012s, OK
  - `python3 .autopilot/check.py` — `OK: 17 files, 10 commands`
  - `python3 .autopilot/test_delivery.py` — Ran 51 tests in 172.518s, OK
- **Decisions:**
  - D-01 — Map inline keyboard buttons to short single-use tokens in `DaemonService._callback_tokens` instead of embedding full `request_id`/`candidate_id` + `nonce` + `choice` in `callback_data`. Basis: S024-04, S024-06 (Telegram 64-byte `callback_data` limit and generation-scoped invalidation). Reason: Keeps `callback_data` within Telegram limits and automatically invalidates all prior buttons on daemon lock, reactivation, or shutdown. Alternatives: Truncating IDs in `callback_data` (rejected as brittle and harder to invalidate cleanly).
  - D-02 — Run `_host_tick_loop` on a dedicated daemon thread alongside `_poll_loop`, persisting event cursor + recent `event_id`s in `$HOST_RUN/telegram/daemon_cursor.json` (mode `0600`). Basis: S024-03, S024-05 (timely event delivery, decision surfacing, and poll-triggered backlog flushes without waiting for long-poll `getUpdates` timeout). Reason: Decouples host protocol polling from 15s Telegram HTTP long-polling while preventing duplicate event delivery across restarts. Alternatives: Running host ticks only after `getUpdates` returns (rejected due to up to 15s latency on `BLOCKED` decisions and safe-point flushes).
- **Task review:** skipped (independent Review follows)
- **Upstream deficiency:** None
- **Limits:** Telegram Bot API calls and delegated CLI sandbox execution in `test_telegram_integration.py` used local fake HTTP/sandbox boundaries; live `api.telegram.org` and `bwrap` were not invoked.
- **Remaining work / next step:** None

## T024-04 — Delegated commands run within an enforceable boundary and commit reviewed changes only (attempt 1)

- **Kind:** spec task
- **Requirements / task / finding:** S024-06, T024-04
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** e49176b
- **Changed paths:** `skills/sdd-lite/scripts/telegram_delegate.py`, `skills/sdd-lite/scripts/telegram_sandbox/__init__.py`, `skills/sdd-lite/scripts/telegram_sandbox/broker.py`, `skills/sdd-lite/scripts/telegram_sandbox/sandbox.py`, `skills/sdd-lite/scripts/telegram_sandbox/seccomp.py`, `.autopilot/test_telegram_delegate.py`
- **Checks and results:**
  - `python3 -m py_compile skills/sdd-lite/scripts/telegram_delegate.py skills/sdd-lite/scripts/telegram_sandbox/*.py .autopilot/test_telegram_delegate.py` — exit 0
  - `python3 .autopilot/test_telegram_delegate.py -v` — Ran 11 tests in 11.427s, OK (characterization of unrestricted CLI, allowlist/nested-instruction rejection, `telegram_cli.json` 0600 and forbidden `auth_paths` validation, real TCP & UDS endpoint broker allowlist/403 tests, x86_64/aarch64 seccomp-bpf generation, `bwrap` argv & Seatbelt profile checks, fail-closed `unsupported-backend` preflight when `bwrap` is absent, all 7 delegated procedures, stage-owned path/symlink rejection, migration guard & stage gates, origin-dependent follow-up, Apply/Commit/Keep-uncommitted/Reject, deletion commit, temporary index preserving unrelated edits, hooks disabled, Autopilot lock/HEAD/index/late-edit/replay refusals)
  - `python3 .autopilot/check.py` — passed (`OK: 17 files, 10 commands`)
- **Decisions:**
  - D-01 — Bridge the host Unix domain socket broker into Linux `bwrap` via an outer `--unshare-net` namespace running a minimal stdlib loopback-to-UDS bridge and spawning the inner `bwrap --unshare-all --share-net --die-with-parent --new-session --seccomp <fd>` CLI process. Basis: S024-06. Reason: Keeps the CLI process directly kernel-confined by `bwrap --seccomp <fd>` (unable to fork/spawn) while routing `HTTP_PROXY`/`HTTPS_PROXY` strictly to `/run/sdd-broker/broker.sock`. Alternatives: Running a bridge inside the CLI process (incompatible with seccomp denying non-thread `clone`).
  - D-02 — Create reviewed local commits via temporary `GIT_INDEX_FILE` + `git write-tree` + `git commit-tree` + compare-and-swap `git update-ref HEAD`, then `git reset --mixed HEAD -- <explicit paths>`. Basis: S024-06. Reason: Guarantees hooks never run, stages only verified candidate paths (including deletions) after blob SHA-256 verification, and leaves unrelated unstaged/untracked edits and the real index clean. Alternatives: `git commit --no-verify` directly against a temporary index (rejected because it leaves the real `.git/index` out of sync with HEAD for committed paths).
- **Task review:** skipped (independent Review follows)
- **Upstream deficiency:** None
- **Limits:** `bwrap` is not installed in this Linux container, so `test_real_platform_sandbox_or_fail_closed` and `test_deletion_commit_keep_uncommitted_reject_and_fail_closed_end_to_end` verified the fail-closed `unsupported-backend` path on this host while workflow/commit tests used a deterministic test backend boundary; live `bwrap` and macOS `sandbox-exec` kernel execution was not exercised here.
- **Remaining work / next step:** None

## T024-05 — Owner can monitor, control and queue ideas end to end (attempt 1)

- **Kind:** spec task
- **Requirements / task / finding:** S024-03, S024-04, S024-05, S024-06, T024-05
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 6a32d24
- **Changed paths:** `skills/sdd-lite/scripts/telegram_daemon.py`, `skills/sdd-lite/scripts/telegram_queue.py`, `.autopilot/test_telegram_integration.py`
- **Checks and results:**
  - `python3 -m py_compile skills/sdd-lite/scripts/telegram_daemon.py skills/sdd-lite/scripts/telegram_queue.py` — exit 0
  - `python3 .autopilot/test_telegram_integration.py -v` — Ran 6 tests in 7.558s, OK (end-to-end batch `host-deliver.sh` events, `Retomar` retry, callback replay rejection, daemon restart cursor dedup, `/status`, `/sdd autopilot status|pause`, `/sdd code` rejection, `/backlog` dirty retry & automatic poll flush, crash-after-backlog-write recovery & concurrent arrival race, runner safe-point dirty backlog pause preserving edits, delegated `/sdd spec` Apply/Commit callback flow)
  - `python3 .autopilot/test_telegram_runner.py` — Ran 7 tests in 8.585s, OK
  - `python3 .autopilot/test_telegram_delegate.py` — Ran 11 tests in 11.407s, OK
  - `python3 .autopilot/test_telegram_activation.py` — Ran 8 tests in 7.231s, OK
  - `python3 .autopilot/test_telegram_status.py` — Ran 6 tests in 0.012s, OK
  - `python3 .autopilot/check.py` — `OK: 17 files, 10 commands`
  - `python3 .autopilot/test_delivery.py` — Ran 51 tests in 172.518s, OK
- **Decisions:**
  - D-01 — Map inline keyboard buttons to short single-use tokens in `DaemonService._callback_tokens` instead of embedding full `request_id`/`candidate_id` + `nonce` + `choice` in `callback_data`. Basis: S024-04, S024-06 (Telegram 64-byte `callback_data` limit and generation-scoped invalidation). Reason: Keeps `callback_data` within Telegram limits and automatically invalidates all prior buttons on daemon lock, reactivation, or shutdown. Alternatives: Truncating IDs in `callback_data` (rejected as brittle and harder to invalidate cleanly).
  - D-02 — Run `_host_tick_loop` on a dedicated daemon thread alongside `_poll_loop`, persisting event cursor + recent `event_id`s in `$HOST_RUN/telegram/daemon_cursor.json` (mode `0600`). Basis: S024-03, S024-05 (timely event delivery, decision surfacing, and poll-triggered backlog flushes without waiting for long-poll `getUpdates` timeout). Reason: Decouples host protocol polling from 15s Telegram HTTP long-polling while preventing duplicate event delivery across restarts. Alternatives: Running host ticks only after `getUpdates` returns (rejected due to up to 15s latency on `BLOCKED` decisions and safe-point flushes).
- **Task review:** skipped (independent Review follows)
- **Upstream deficiency:** None
- **Limits:** Telegram Bot API calls and delegated CLI sandbox execution in `test_telegram_integration.py` used local fake HTTP/sandbox boundaries; live `api.telegram.org` and `bwrap` were not invoked.
- **Remaining work / next step:** None
