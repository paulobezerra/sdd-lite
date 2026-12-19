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

- The audit is complete with no open findings. See the [review](review.md).
- Not proven yet: a full run with live agents through a container created by `refine`. It is the link shortener run, after 006–009. Only the Review of this item ran through an earlier version of the script with live agents.

## Verification

Current checks on `4816fd3` (2026-12-12):
- `python3 .autopilot/check.py` passed (`OK: 17 files, 10 commands`).
- `python3 -m py_compile skills/sdd-lite/scripts/deliver.py` passed.
- `git diff --check 43b1c5f..HEAD` and `git diff --check origin/main...HEAD` passed.
- Independent disposable verification script (local simulation) on `4816fd3`: passed for `T009-02` (silent fake `agy`/`claude` finish in 1 start; silent fake `codex` reopens with same `thread_id`), `T009-03` (`reserve + session_quota` threshold at 31%/30%/17%), `T009-05` (rule stated once in `plan.md` and `deliver.py`), and `T009-06` (passing empty string, failing `boom`, and redacted 400-character single-line tail); and `T009-04` (`agy` fallback, key redaction, and the 400-character limit after `R-06` in `d7794bf`).

On `d7794bf`, a four-item run with a fake CLI passed: reopened session, revised draft, escalated Code, failing gate that blocks one item and skips only its dependent, independent delivery, resume over advanced integration, and an unmoved local `main`.

## After merge

Run the deferred live Docker, subscription login, and link-shortener validation once items 006–009 are delivered.
