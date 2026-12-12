# feat: deliver refined backlog items with autopilot (009)

## Delivered changes

Adds the `autopilot` command and `skills/sdd-lite/scripts/deliver.py` runner that reads configurable model, quota (`reserves` plus optional `session_quota` per tier), and quality gate rules from `.autopilot/autopilot.json`, processes ready backlog items in order with three author sessions and independent approval, updates private bare integration directly without touching local `main`, and documents private integration and host handoff.

Refines unattended execution and diagnostics across the skill and runner:
- Restricts idle-connection reopening (`AF_NETLINK` TCP payload and child-command checks) to Codex so thinking Antigravity and Claude Code sessions run until exit or the call limit (`T009-02`).
- Requires remaining quota above `reserve + session_quota` before starting a session (`T009-03`).
- Enables Antigravity in every role via `agent=none` for CLIs without worker delegation, and logs redacted approver, blocked-item, fatal-run, `git`, and agent failure reasons (`T009-04`).
- Requires small, fully decided tasks in `plan.md` and the approver prompt, while forbidding revision solely because the Spec is detailed (`T009-05`).
- Includes the redacted single-line last 400 characters of failed quality-gate output in the logbook and next correction prompt (`T009-06`).
- Keeps `spec.md`, `plan.md`, `code.md`, `autopilot.md`, and `workflow.md` aligned on unattended joint-draft and single-batch correction exceptions while preserving manual gates.

## Open issues and decisions before merge

- **Open finding `R-06` (`corrections pending` at `4816fd3`):** In `skills/sdd-lite/scripts/deliver.py`, approver reasons in `plan()`, `BLOCKED: {error}` in `main()`, and `FINISHED with an error: {error}` in `__main__` are not capped to 400 characters with `excerpt()` as required by `T009-04`.
- Earlier findings (`R-01`–`R-05`) and blocking decision-audit points (`P-01`–`P-02`) remain resolved. See the [review](review.md) for evidence, correction criteria, and current status.
- Deferred limits under the approved Plan: Docker, live subscription login, and the link-shortener trial remain deferred until items 006–009 are delivered; publication to the user's host remote was not verified. This draft conveys neither approval nor publication.

## Verification

Current checks on `4816fd3` (2026-12-12):
- `python3 .autopilot/check.py` passed (`OK: 17 files, 10 commands`).
- `python3 -m py_compile skills/sdd-lite/scripts/deliver.py` passed.
- `git diff --check 43b1c5f..HEAD` and `git diff --check origin/main...HEAD` passed.
- Independent disposable verification script (local simulation) on `4816fd3`: passed for `T009-02` (silent fake `agy`/`claude` finish in 1 start; silent fake `codex` reopens with same `thread_id`), `T009-03` (`reserve + session_quota` threshold at 31%/30%/17%), `T009-05` (rule stated once in `plan.md` and `deliver.py`), and `T009-06` (passing empty string, failing `boom`, and redacted 400-character single-line tail); partially passed for `T009-04` (`agy` fallback and API-key redaction passed, while a 600-character approver reason reproduced unbounded logging under `R-06`).

Earlier evidence inherited: initial audit at `7f5b672` and completed `T009-01` re-audit at `43b1c5f` (combined disposable verification suite covering `AF_NETLINK` 1-byte TCP detection, PID isolation, API-key stripping, disallowed Antigravity Claude rejection, separate push URL isolation, scoped checkpoints, merge-conflict abort preservation, approver-error restoration, counterfeit-evidence rejection, and four-item fake-Codex delivery/resume). Unverified / deferred: live Docker, subscription login, link-shortener trial, and host remote publication.

## After merge

Run the deferred live Docker, subscription login, and link-shortener validation once items 006–009 are delivered.
