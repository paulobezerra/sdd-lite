# feat: deliver refined backlog items with autopilot (009)

## Delivered changes

Adds the `autopilot` command and `skills/sdd-lite/scripts/deliver.py` runner that reads configurable model, quota, and quality rules from `.autopilot/autopilot.json`, processes ready backlog items in order with three author sessions and independent approval, tracks agent TCP activity via Linux `AF_NETLINK` socket diagnostics, updates private bare integration directly without touching local `main`, and documents private integration and host handoff. Updates `spec.md`, `plan.md`, `code.md`, `autopilot.md`, and `workflow.md` to make the unattended joint-draft and single-batch correction rules explicit while preserving manual gates.

## Open issues and decisions before merge

None within the audit's verified scope; all review findings (`R-01`–`R-05`) and blocking decision-audit points (`P-01`–`P-02`) are resolved at `43b1c5f`. See the [review](review.md) for evidence and current status. Deferred limits under the approved Plan: Docker, live subscription login, and the link-shortener trial remain deferred until items 006–009 are delivered; publication to the user's host remote was not verified. This draft conveys neither approval nor publication.

## Verification

Current checks on `43b1c5f` (2026-12-12):
- `python3 .autopilot/check.py` passed (17 files, 10 commands).
- `python3 -m py_compile skills/sdd-lite/scripts/deliver.py` passed.
- `git diff --check origin/main...HEAD` passed.
- Combined disposable verification suite passed (local simulation): `AF_NETLINK` 1-byte TCP detection and PID isolation, quiet child-command detection, API-key stripping for agent and quota subprocesses, disallowed Antigravity Claude rejection, reserve fallback, zero secret sentinels in `logbook.md`, separate push URL isolation, sensitive/out-of-scope checkpoint refusal, merge-conflict abort preservation, approver-error restoration, counterfeit evidence rejection, and a four-item fake-Codex end-to-end delivery and resume trace.

Earlier evidence inherited: initial audit at `7f5b672`. Unverified / deferred: live Docker, subscription login, link-shortener trial, and host remote publication.

## After merge

Run the deferred live Docker, subscription login, and link-shortener validation once items 006–009 are delivered.
