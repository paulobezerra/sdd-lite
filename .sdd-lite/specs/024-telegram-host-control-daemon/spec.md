# SPEC — Telegram host control daemon

**ID:** 024-telegram-host-control-daemon · **Status:** proposed · **Date:** 2026-12-19

**Branch:** `spec/024-telegram-host-control-daemon` (existing local branch, clean at start; integration branch declared in project context: `origin/main`)

**Original backlog ID:** 024-telegram-host-control-daemon (backlog `.sdd-lite/backlog.md`; no legacy work found, so the replacement ID equals the original ID)

## Objective

During unattended Autopilot runs the owner has no remote channel. A standalone, opt-in `telegram-bot` command manages a host-only Python daemon that pushes notifications to the owner's phone, lets the owner resolve stops with buttons, answers live `/status`, queues `/backlog` ideas, and runs a safe allowlist of `/sdd` commands, without touching the repository, the container or `refine`.

## Users and context

The project owner running `host-deliver.sh` (per-feature or end-of-run) overnight. Source: backlog item `024-telegram-host-control-daemon` (decided with the owner 2026-12-19). Verified baseline: `host-deliver.sh` writes sanitized lines to `$HOST_RUN/logbook.md` (`HOST_RUN` = `${TMPDIR:-/tmp}/sdd-lite-host-<sha256(checkout)[:12]>` unless `SDD_HOST_RUN`), emits `DELIVERED_AND_VERIFIED`, `BOOTSTRAP_PAUSE`, `DELIVERY_FAILED` (inside `ERROR:` lines) and `HOST_FINISHED`, logs `<item>: BLOCKED (container exit N)` and then `continue`s; its run lock is the directory `/tmp/sdd-lite-checkout-<hash>/lock.d`. `022` provides quota reads only in memory and in logbook lines (no structured status file exists).

## Scope

- **In:** `telegram-bot` command (`status=on|off|status`); daemon script; onboarding; OTP pairing; notifications; BLOCKED decision buttons and the host-side hook in `host-deliver.sh`; `/status`, `/backlog`, `/sdd`; docs in `SKILL.md`, `README.md`, `docs/index.html`; deterministic tests with a fake Telegram API.
- **Out:** changes to `refine`, `deliver.py`, `.autopilot/` config or the container; webhooks or inbound ports; running `code` from Telegram; any push or `origin` change from Telegram; auto-committing queued ideas; multi-chat or group support; non-Linux/macOS hosts.

## Acceptance criteria

- `status=on` from a host terminal onboards (if needed), prints a 6-digit code only in that terminal, and keeps the daemon `locked` until the owner sends the code in Telegram; then it is `verified` and confirms in terminal and Telegram.
- Other chats are silently ignored at all times.
- The owner receives a message for each of the five events; on `BLOCKED` three buttons resolve the stop and `host-deliver.sh` obeys them.
- `/status`, `/backlog <idea>` and `/sdd <command>` behave as specified below and never start, alter or push Autopilot work.
- With the daemon off, `host-deliver.sh` behaves exactly as before.

## Constraints

Python 3 standard library only (the host already needs `python3`); POSIX `sh` for the `host-deliver.sh` hook; Linux and macOS, no `systemd`. No secret in the repository, the container or any log. No new dependency. `refine` stays unchanged.

## Architecture and approach

Single-file daemon `skills/sdd-lite/scripts/telegram_daemon.py` (core: config, lifecycle, polling, auth, notifications, button callbacks) plus `skills/sdd-lite/scripts/telegram_commands.py` (handlers for `/status`, `/backlog`, `/sdd`), called by the daemon after authentication. The daemon is the only `getUpdates` consumer. It learns events by tailing `$HOST_RUN/logbook.md` (the file `host-deliver.sh` already writes) and answers decisions through small files in the same `$HOST_RUN` directory. `host-deliver.sh` gains two tiny hooks (BLOCKED decision wait, run-control gate) that are no-ops when the daemon is not active.

## Contracts and interfaces

**CLI** (`python3 "$SDD_SKILL/scripts/telegram_daemon.py" on|off|status`; env `SDD_TELEGRAM_API` overrides `https://api.telegram.org` for tests, `SDD_TELEGRAM_HOME` overrides `~/.config/sdd-lite`):

- `on`: runs the guided onboarding in the user's terminal if `telegram.env` lacks `TELEGRAM_BOT_TOKEN` (BotFather `/newbot`, recommended `/setjoingroups` → Disable; token read with hidden input, validated with `getMe`, saved to `~/.config/sdd-lite/telegram.env` mode 600, never echoed or logged). Stops a daemon bound to another project, starts a detached daemon (re-exec with `start_new_session`, OTP passed over stdin pipe) for the current working directory, prints the OTP, and returns.
- `off`: stops the daemon (SIGTERM, then removes pid/state), idempotent.
- `status`: prints running yes/no, PID, monitored project, state (`locked`/`verified`) and the last 10 daemon log lines.

**Files:** `~/.config/sdd-lite/telegram.env` (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, optional `SDD_TELEGRAM_CLI`, default `claude -p`); `~/.config/sdd-lite/telegram-state.json` (pid, project, started, state); `telegram.lock` (flock, one daemon); `telegram.log` (sanitized); `queues/<repo-hash>.json`. Repo hash = same 12-hex sha256 of the checkout path used by `host-deliver.sh`.

**Host protocol in `$HOST_RUN`:** `telegram.active` (daemon pid while it monitors this project); `decision-request` (item ID, written by `host-deliver.sh` on BLOCKED); `decision` (`resume`|`skip`|`stop`, written by the daemon); `control` (`pause`|`stop`, absent = run).

**`host-deliver.sh` behavior when `telegram.active` names a live pid:** after `<item>: BLOCKED`, write `decision-request` and wait (poll 5 s, ends early if the daemon dies → treated as `skip`). `resume` re-runs `--defer-integrate` for that item once more and continues as a normal result; `skip` keeps today's behavior (item blocked, dependents skipped); `stop` ends the loop and logs `HOST_FINISHED` with the item blocked. Before each item a gate waits while `control` is `pause` and ends the loop on `stop`. `resume` never changes the Definition of Done. A successful `resume` retry removes the item from the blocked list so dependents run; a failed retry stays blocked. The decision hook and gate live only in the per-feature loop; in end-of-run (batch) pace only the notification events apply, because that path has no per-item stop.

**Telegram commands** (verified chat only): `/start`, `/status`, `/backlog <idea>`, `/sdd <command> [args]`.

## Data and state

Daemon states: `locked` (OTP outstanding) → `verified`. OTP: `secrets`, 6 digits, 5-minute TTL, 3 attempts, in memory only, invalidated on success. Exhausted or expired OTP: daemon replies once to the paired chat (if known), stays locked and exits; `on` must be run again. A wrong attempt from an unpaired chat only counts. First pairing: while `TELEGRAM_CHAT_ID` is unset the first chat that sends `/start <code>` or `<code>` correctly is saved as `TELEGRAM_CHAT_ID`. Once set, only that chat is ever answered.

Queue file: JSON list of `{text, at}`. Flush appends `### <next-NNN>-<slug> · \`pending\`` with `- **Need:** <idea>` and `- **Open:** Needs refinement.` to `.sdd-lite/backlog.md` (next NNN = highest numeric prefix + 1, three digits; slug from the first words), empties the queue only after a successful write, never commits.

## Credentials, permissions, and access

- **`TELEGRAM_BOT_TOKEN`:** owner-created bot token (`@BotFather`) used for the Bot API; entered once in the host terminal during `on` onboarding; stored in `~/.config/sdd-lite/telegram.env` (mode 600, outside repo and container); verified by `getMe` and by the daemon's first poll. Never logged.
- **`TELEGRAM_CHAT_ID`:** owner's chat, discovered via the OTP handshake and saved to the same file; verified by the unlock.
- **Host network:** outbound HTTPS to the Telegram Bot API only; no inbound port.
- **Host CLI for `/sdd`:** the owner's already-logged-in host CLI (`SDD_TELEGRAM_CLI`, default `claude -p`); no new login.

## Open product questions

None.

## Risks

- A leaked token controls the bot: mitigated by mode 600, redaction, strict chat filter and OTP; the owner can revoke it in BotFather.
- `/sdd` write commands could alter the working tree: blocked while the Autopilot lock exists, run only on allowlist, any commit needs a button. Push is blocked in depth (see Contracts, data, and security).
- Logbook tailing depends on current event wording: covered by tests that fail if `host-deliver.sh` stops emitting the tokens.
- A blocked wait with the owner asleep stalls the run (by design; `Parar execução` or daemon `off` releases it).

## Proofs of concept

None.

## Decision brief — complete before asking the user to choose

**Verified baseline:** see Users and context; `host-deliver.sh` lines for `BLOCKED`, `HOST_FINISHED`, `log()` and the lock directory; `deliver.py` keeps quota in memory only.

**Decision drivers:** backlog decisions (standalone, zero credentials in repo/container, daemon sole poller, no push from Telegram, host-only), simplest solution.

**Recommendation:** only one design fits the owner's decisions: a host-side stdlib daemon with file-based coupling. Alternatives fail: a webhook needs an inbound port (violates no inbound ports); a bot library adds a dependency; running the poller inside `host-deliver.sh` or the container breaks daemon independence, the container credential rule and 409 avoidance; a structured status file would require changing `deliver.py` (out of scope).

**Decision requested:** None — proceed with the only viable solution.

## Technical solution

**Technical decision:** 2026-12-19, single evident solution (decisions already settled with the owner; remaining details chosen as the simplest option).

Details decided here: events come from tailing the existing logbook (no new event writer); `/status` quota summary is the latest quota/pacing lines found in the host and container logbooks (no structured state exists); `on` must run in the owner's terminal (an agent transcript must never show the OTP), while `off` and `status` may run anywhere; queue flush happens when the Autopilot lock is absent and the worktree is clean (checked on each poll tick and at `HOST_FINISHED`), because mid-run the worktree is not clean; write commands from Telegram are `backlog`, `spec`, `plan`, `bug`, `review`, `init`, `refine`; `status` is read-only; Autopilot controls are `/sdd autopilot status|pause|resume|stop`.

**Reason for the decision:** minimal moving parts, no dependency, reuses files the runner already writes, and keeps `refine`, the container and the repository untouched.

## Requirements

- **S024-01** — `telegram-bot` command and daemon lifecycle: `on`/`off`/`status` with PID file, flock, per-project binding, Linux/macOS, no `systemd`; documented in `SKILL.md`, `README.md`, `docs/index.html`.
- **S024-02** — Guided onboarding: BotFather steps, hidden token input, `getMe` validation, `telegram.env` mode 600, no secret in output or logs.
- **S024-03** — OTP and chat filter: terminal-only 6-digit code (5 min, 3 attempts), `locked`→`verified`, automatic `TELEGRAM_CHAT_ID` pairing, all other chats silently ignored, confirmation in terminal and Telegram with the command summary.
- **S024-04** — Notifications for `DELIVERED_AND_VERIFIED`, `BOOTSTRAP_PAUSE`, `BLOCKED`, `DELIVERY_FAILED`, `HOST_FINISHED`; daemon is the sole `getUpdates` consumer.
- **S024-05** — BLOCKED buttons (`Retomar`, `Pular item`, `Parar execução`) and the `host-deliver.sh` decision/control hooks; no behavior change when the daemon is off.
- **S024-06** — `/status` from host and container logbooks, `git log` and quota lines, zero AI calls, no interference with the run.
- **S024-07** — `/backlog <idea>` queue-and-flush as specified; never commits or pushes.
- **S024-08** — `/sdd` allowlist, lock-based write blocking, inline `Commit` confirmation, and hard prohibition of push/remote/`origin` changes.

## Contracts, data, and security

- Allowlist (`backlog`, `status`, `spec`, `plan`, `bug`, `review`, `init`, `refine`, `autopilot status|pause|resume|stop`); anything else, including `code` and a bare `autopilot`, is refused with a message.
- Write commands are refused while `/tmp/sdd-lite-checkout-<hash>/lock.d` exists. The CLI runs with `cwd` = project, a timeout (default 900 s, from `SDD_TELEGRAM_TIMEOUT`), and the prompt `/sdd-lite <command> <args>`, plus a leading instruction never to push or edit remotes.
- Push prohibition, defense in depth: arguments containing the words `push`, `remote` or `origin` (case-insensitive) are refused; the child environment sets `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=remote.origin.pushurl`, `GIT_CONFIG_VALUE_0=disabled://blocked`; the daemon itself never runs `git push` or `git remote`; the commit button runs only `git add -A` and `git commit`.
- After a write command, if the worktree is dirty the daemon shows `git diff --stat` and offers `Commit` / `Manter sem commit`; `Commit` creates one local commit `chore(telegram): <command>` (never pushes).
- Secrets: token redacted from every log line and error; the OTP is never written to disk or logs; `telegram.env` mode 600 verified on read (refuse if group/world readable).
- Callbacks and messages are accepted only from the paired chat and only while `verified`.

## Acceptance and verification criteria

- **Success:** given a fake Telegram API and an empty `telegram.env`, when `on` runs with a token on stdin, then `getMe` is called, the file is mode 600, an OTP is printed, the daemon is `locked`, and sending the code from a chat saves `TELEGRAM_CHAT_ID`, unlocks and sends the confirmation. Test: unit/integration with a local HTTP fake.
- **Success:** given a verified daemon and a logbook, when each of the five event lines is appended, then exactly one message is sent per event; BLOCKED carries three buttons whose callbacks write `decision`. Test: unit.
- **Success:** given `telegram.active` with a live pid, when an item is BLOCKED and `decision` is written `resume`/`skip`/`stop`, then `host-deliver.sh` retries/continues/stops accordingly; with no daemon it is unchanged. Test: shell-driven test with fake `SDD_DELIVER_CMD`.
- **Success:** `/status` returns current stage/task, last commits, active CLI and quota lines from fixtures; `/backlog` queues while the lock exists and flushes `pending` entries once released with a clean worktree; direct append when stopped. Test: unit with temp git repo.
- **Failure/boundary:** wrong code ×3, expired code, other chat id, `/sdd code`, `/sdd spec` during a run, argument containing `push`/`origin`, unreadable-permission `telegram.env`, invalid token. Then: ignored or refused, no state change, no secret in output. Test: unit.
- **Integration/compatibility:** existing `test_delivery.py`, `test_routing.py`, `test_waves.py` pass unchanged; `check.py` passes with `telegram-bot` documented in all three files.

**Applicable gate:** `python3 .autopilot/test_telegram.py`, `python3 .autopilot/test_delivery.py`, `python3 .autopilot/check.py`, plus manual documentation and diff review (`.sdd-lite/implementation.md`).

## Decisions and history

- 2026-12-19 — Backlog decisions approved by the owner; Spec drafted unattended with the remaining technical details recorded above (logbook-tail events, file-based decision protocol, OTP over stdin pipe, `on` run by the owner in a terminal, push blocked via env config, flush only with lock absent and clean worktree).
