# PLAN — Telegram host control daemon

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** approved

## Delivery strategy

Three independent behaviors are built in wave 1 against the contracts below; wave 2 builds delegated execution on top of the shared handoff lock from T024-02; wave 3 connects the daemon to the runner and completes idea capture and controls. Each wave test uses the actual module under test with deterministic boundary fakes, not an unfinished handler or a temporary `unavailable` command. Activation includes registration and onboarding documentation, so documentation does not wait for unrelated feature work. All paths in a wave are disjoint. The final integrated gate exercises both actual producers and consumers. Independent joint approval of this proposed Spec and Plan remains required before Code.

**Settled integration contract:** `telegram_runtime.py` owns private `$HOST_RUN` records: versioned JSON events and decisions with run ID, request ID where relevant, daemon generation, nonce and atomic writes, plus the shared per-checkout handoff lock (`/tmp/sdd-lite-checkout-<hash>/handoff.lock`) and Autopilot lock check (`lock.d`). `host-deliver.sh` drives both `per-feature` and `end-of-run` item loops on the host (invoking `deliver.py --host-batch <item>` per item in `end-of-run` so `.autopilot/compose.yml` and `refine` remain unchanged), calling `telegram_runtime.py` on the host for event publication, block decisions, gates, and between-item safe points; no Telegram credentials or host protocol dirs are passed to the container. `deliver.py` atomically writes `/workspace/run/status-snapshot.json` using the exact S024-03 schema (`version`, `run_id`, `state`, `updated_at` ISO-8601 UTC `Z`, `active_item`, `stage`, `wave`, `tasks`, `cli`, `model`, `quotas.{status,remaining_pct,reserve_pct,resets_at,sampled_at}`) and staleness rule (`>180s` active snapshot, `>3600s` or past `resets_at` quota sample). `telegram_status.py` consumes `/workspace/run/status-snapshot.json` and returns structured status plus availability/timestamps. `telegram_delegate.py` reuses `telegram_runtime.py`'s handoff lock and Autopilot lock check during `Apply` and `Commit`, and exposes request, apply and commit operations returning text, candidate ID and callback choices; it owns candidate persistence and security checks. Queue storage and poll-triggered flushing are owned by T024-05. Module APIs accept explicit project/runtime paths and injectable clocks/process boundaries for deterministic tests. Authentication and callback dispatch remain in the daemon.

## Tasks

- **T024-01 — Activate and verify one private Telegram connection.**
  - **Requirements:** S024-01, S024-02.
  - **Precondition:** none.
  - **Scope:** Implement `telegram_daemon.py` lifecycle, singleton poller, private-chat onboarding, fresh OTP, paired prompt, foreground terminal confirmation, locked-state transitions and sanitized state; register the command, standalone skill-location and migration guard, and document onboarding plus README/site security statements and exact limitations. Provide authenticated callback routing interface for later integration without exposing unavailable commands.
  - **Write paths:** `skills/sdd-lite/scripts/telegram_daemon.py`, `skills/sdd-lite/commands/telegram-bot.md`, `skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`, `.autopilot/test_telegram_activation.py`.
  - **Acceptance:** Fresh host invocation locates the installed script without `$SDD_SKILL`, respects migration guard, prompts for a private first pairing and confirms in both channels. A paired reactivation prompts and produces a fresh code with one poller. Group/foreign chats, wrong/expired codes and bad permissions cannot unlock; off and project switch cleanly invalidate state.
  - **TDD/characterization:** Fake Telegram and subprocess tests initially fail on missing activation, pairing, reactivation, terminal wait and guard; characterize that `check.py` discovers only existing command files, then check registration after creating the command.
  - **Gate:** `python3 .autopilot/test_telegram_activation.py` and `python3 .autopilot/check.py`; manual README/site and command consistency review.
  - **Dependencies:** none.
  - **Complexity:** 3

- **T024-02 — Both delivery paces publish real status and honor scoped controls.**
  - **Requirements:** S024-03, S024-04, S024-05 (runner safe points and handoff).
  - **Precondition:** none; implement the settled integration contract above.
  - **Scope:** Add `telegram_runtime.py` protocol, event IDs, run/request/daemon-generation validation, single-use decisions, cleanup, cooperative pause/stop, shared per-checkout handoff lock (`handoff.lock`), and Autopilot `lock.d` check helpers. Convert `host-deliver.sh` `end-of-run` pace to a host-driven item loop (`deliver.py --host-batch <item>` per item, plus `--is-privately-ready <item>`) so all protocol, decision, and safe-point handling stays on the host without Compose mount changes. After each between-item flush in `host-deliver.sh`, detect uncommitted backlog edits via `git status --porcelain`, pause safely with `Retomar`/`Parar execução` without overwriting or staging them, and add a defense-in-depth `Stop` guard in `deliver.py` (replacing `checkpoint()`/`StopIteration` on dirty backlog). Atomically export `/workspace/run/status-snapshot.json` per the frozen S024-03 schema from `deliver.py`. Ensure hooks are no-ops when no verified daemon exists.
  - **Write paths:** `skills/sdd-lite/scripts/telegram_runtime.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `skills/sdd-lite/scripts/deliver.py`, `.autopilot/test_telegram_runner.py`.
  - **Acceptance:** Real runner paths in both paces emit each event only at its actual transition, request a decision for each blocked item, handle retry/skip/stop and dependencies, and gate pause/stop correctly during active, blocked and idle states; replay and daemon loss are safe. Snapshots accurately mark active and ended work and quota observations. Existing behavior persists when off.
  - **TDD/characterization:** Shell/Python integration tests with fake deliver and controlled protocol peer fail against the existing missing batch events, snapshot and hooks; test stale and duplicate request IDs and the safe-point lock against next-run startup.
  - **Gate:** `python3 .autopilot/test_telegram_runner.py` and `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** none.
  - **Complexity:** 3

- **T024-03 — Live status reads the real runner volume without AI.**
  - **Requirements:** S024-03.
  - **Precondition:** none; use the snapshot contract in S024-03 and the actual runner Compose volume configuration.
  - **Scope:** Implement `telegram_status.py` to read the host logbook and Docker named volume through a read-only, networkless bounded helper, parse structured state and quota freshness, and gather recent host commits; return explicit unavailable/unknown/stale data.
  - **Write paths:** `skills/sdd-lite/scripts/telegram_status.py`, `.autopilot/test_telegram_status.py`.
  - **Acceptance:** Current wave/task/CLI and all known 5-hour quota observations are reported with timestamps, and unavailable Docker/volume/log and stale/unknown values are explicit; no model call or credential mount occurs.
  - **TDD/characterization:** Tests with the configured volume lookup and a fake Docker boundary initially fail; cover helper timeout, missing volume, partial/old snapshot and quota readings beyond recent log lines.
  - **Gate:** `python3 .autopilot/test_telegram_status.py`.
  - **Dependencies:** none.
  - **Complexity:** 3

- **T024-04 — Delegated commands run within an enforceable boundary and commit reviewed changes only.**
  - **Requirements:** S024-06.
  - **Precondition:** T024-02 `telegram_runtime.py` handoff lock and Autopilot lock check helpers are available; implement candidate and callback API above.
  - **Scope:** Implement `telegram_delegate.py`, `~/.config/sdd-lite/telegram_cli.json` config loader/validator (`command`, `auth_paths`, `allowed_endpoints`, `sandbox_backend`), disposable `.git`-free workspace exporter, HTTP `CONNECT`/forward proxy broker (`telegram_sandbox/broker.py`), OS-enforced `linux-bwrap` (`--unshare-all`, masked shells/`git`/tools, `seccomp-bpf` denying `fork`/`vfork`/`execveat`/non-thread `clone`, Unix socket bridge) and `macos-sandbox-exec` (Seatbelt `(deny default)` + binary-only `process-exec` + broker-only `network-outbound`), fail-closed startup probe, allowlisted procedure execution, origin-dependent follow-up, output/choice return, exact candidate diff, safe apply and local confirmation using `telegram_runtime.py`'s handoff/Autopilot lock helpers, with no unrestricted fallback. Support both Linux and macOS where the stated security guarantees can be established; otherwise refuse.
  - **Write paths:** `skills/sdd-lite/scripts/telegram_delegate.py`, `skills/sdd-lite/scripts/telegram_sandbox/`, `.autopilot/test_telegram_delegate.py`.
  - **Acceptance:** Each allowed procedure runs or returns the specified honest follow-up, adversarial execution/network/remote/commit/push attempts cannot reach host resources, and unsupported setups fail closed. Confirmations bind the reviewed diff and refuse changed files, HEAD, index, lock, or replay; no unrelated edits are staged.
  - **TDD/characterization:** Adversarial fake CLI integration tests first demonstrate that prompts and Git config do not enforce the boundary; test every allowlisted procedure, alternative executables and destination, exact output, late edits, concurrent Autopilot start, temporary index and stale confirmation.
  - **Gate:** `python3 .autopilot/test_telegram_delegate.py` with real platform sandbox tests where supported and explicit unsupported-platform assertions otherwise.
  - **Dependencies:** T024-02.
  - **Complexity:** 4

- **T024-05 — Owner can monitor, control and queue ideas end to end.**
  - **Requirements:** S024-03, S024-04, S024-05, S024-06.
  - **Precondition:** T024-01–04 integrated and their gates pass; settled protocol and APIs above.
  - **Scope:** Connect daemon polling, authenticated command and callback routing to runtime, status and delegate modules; implement durable UUID idea queue and crash-safe backlog flush, poll-triggered retries and runner handoffs. Add integrated producer-to-Telegram and shutdown tests, including actual batch execution.
  - **Write paths:** `skills/sdd-lite/scripts/telegram_daemon.py`, `skills/sdd-lite/scripts/telegram_queue.py`, `.autopilot/test_telegram_integration.py`.
  - **Acceptance:** Real producer events reach the verified chat once; all decisions and controls are run/request scoped, lock/reactivation/shutdown releases waits safely, and `Retomar` continues only existing authorization. Ideas survive dirty worktrees, crash points and races and flush exactly once at a clean safe point or after lock release, without another message. Delegated output, follow-up choices and candidate confirmation are usable from Telegram.
  - **TDD/characterization:** End-to-end fake Telegram tests first fail on unconnected commands and missing automatic flush; exercise real host and batch producer paths, daemon restart, stale callbacks, handoff race and every flush crash boundary.
  - **Gate:** `python3 .autopilot/test_telegram_integration.py`, `python3 .autopilot/test_telegram_runner.py`, `python3 .autopilot/test_telegram_delegate.py` and `python3 .autopilot/test_delivery.py`.
  - **Dependencies:** T024-01, T024-02, T024-03, T024-04.
  - **Complexity:** 3

## Execution waves

- **Wave 1:** T024-01, T024-02, T024-03.
- **Wave 2:** T024-04.
- **Wave 3:** T024-05.

## Risks and final verification

Sandbox guarantees and host CLI compatibility are security-critical; test the actual backend on supported OS hosts and refuse where unavailable. Verify batch producer and consumer together, including crash recovery and lock ordering, rather than just synthetic log lines. At completion run all five Telegram suites, `.autopilot/test_delivery.py`, applicable routing and wave suites, `python3 .autopilot/check.py`, and review README/site security text and the complete diff. No implementation or approval is implied by this plan.
