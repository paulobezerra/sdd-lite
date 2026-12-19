# SDD Lite · Telegram Bot

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

`telegram-bot status=on|off|status` manages the optional, host-only Telegram control daemon for the current project checkout.

## Locating the script

Resolve the installed skill directory from the location of this loaded command file (or `SKILL.md`), then invoke its `scripts/telegram_daemon.py` by absolute path without depending on `$SDD_SKILL` or on the target project containing the skill:

```sh
python3 "<skill-dir>/scripts/telegram_daemon.py" --project "<project-root>" status=<on|off|status>
```

## Modes

- **`status=on`** (interactive host terminal only — never run inside an agent transcript):
  - On first setup, guides the owner through `@BotFather` (`/newbot` and `/setjoingroups` Disable), reads the bot token without echo, validates `getMe`, and stores `telegram.env` with mode `0600` under `~/.config/sdd-lite` (outside the project checkout and container).
  - Generates a single-use 6-digit `secrets` OTP (5-minute TTL, 3 attempts, memory-only), locks commands/callbacks until verified, and waits for private-chat confirmation (`/start <code>` on first pairing; code reply on reactivation) before printing terminal confirmation.
  - Enforces one global host poller (`daemon.lock`): switching projects cleanly stops the previous daemon; reactivating the same project reuses the existing poller and issues a fresh OTP.
- **`status=off`** (noninteractive, idempotent):
  - Stops any running daemon, invalidates active state and pending OTPs, and clears `$HOST_RUN` daemon state.
- **`status=status`** (noninteractive):
  - Reports verified PID, bound canonical project, `locked`/`verified`/`stopped` state, pairing status, and sanitized recent daemon log lines.

## Fresh-checkout example

```sh
cd /path/to/your/project
python3 ~/.agents/skills/sdd-lite/scripts/telegram_daemon.py --project "$(pwd)" status=on
```

## Prerequisites and limitations

- **Prerequisites:** Python 3 standard library on Linux or macOS, outbound HTTPS to `api.telegram.org`, and a private Telegram chat with your BotFather bot.
- **Security & isolation:** Bot tokens and chat IDs live only in `~/.config/sdd-lite/telegram.env` (mode `0600`), never inside the repository or container. Group/channel messages and foreign private chats are ignored.
- **Limitations:** `status=on` requires an interactive TTY. Only one project checkout is active per host daemon at a time. Monitoring/control commands (`/status`, `/sdd`, `/backlog`) require their corresponding host integration modules.
