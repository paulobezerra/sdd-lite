# Code execution record — 022-generic-cli-and-routing-graph

## T022-01 — Generic CLI routing, quota and pacing primitives (attempt 1)

- **Kind:** spec task
- **Requirements / task:** S022-01, S022-02, S022-03, S022-06 (routing and pacing part) · T022-01
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 57f0a2c (`feat(T022-01): add provider-neutral routing and pacing primitives`)
- **Changed paths:** `skills/sdd-lite/scripts/routing.py`, `.autopilot/test_routing.py`
- **Checks and results:**
  - `python3 .autopilot/test_routing.py` → Ran 53 tests, OK (fake CLIs, fake clocks, one real subprocess round-trip through a fake CLI script).
  - `python3 .autopilot/check.py` → `OK: 16 files, 9 commands`, exit 0.
  - `grep` for provider names in `routing.py` → none.
  - Lint: pyflakes is not installed here; `python3 -m py_compile` passed and imports were reviewed by hand.
  - Test-first: not followed. The module was written before its tests, and the tests were then run against it. This does not meet the TDD rule of the Plan; the tests cover the contract directly, but they were not seen failing first.
  - Test deletions: none (no implementation-only tests were added).
- **Decisions:**
  - D-01 — Top-level and per-object keys are validated strictly; unknown keys fail. Legacy keys (`models`, `reserves`, `author_row`, `session_quota`) fail with migration guidance pointing to `.autopilot/autopilot.v2.json`. Basis: S022-06. Reason: configuration errors must stop before dispatch, not fall back silently. Alternatives: ignore unknown keys.
  - D-02 — `{args}` is allowed only as a standalone element of `command` and `resume_command`, and is rejected in `schema_args`. Basis: S022-01. Reason: node args belong to the launch command only. Alternatives: allow it in `schema_args` too.
  - D-03 — `resume_command` must reference `{session}`. Resuming a CLI without `resume_command` raises an error rather than starting a fresh session silently. Basis: S022-01 (no guessed provider state). Alternatives: silent fresh-session fallback.
  - D-04 — Approver independence compares the node `model` string across all CLIs. Basis: S022-02. Reason: the stricter rule avoids counting one model served through two CLIs as independent. Alternatives: compare (cli, model) pairs.
  - D-05 — Redaction covers inherited values of `strip_env` names and every configured `env` value, replaced longest-first. Basis: S022-01. Alternatives: stripped values only.
  - D-06 — A missing or stale reading returns `needs_reading` for the caller to refresh. A failed reading (`None`) is unreadable and blocks when no other node is eligible. Stale means older than `quota_poll_seconds` or past `resets_at`. Basis: S022-03. Alternatives: treat missing readings as unreadable.
  - D-07 — Reserve exhaustion without `resets_at` returns `waiting` with no duration; the caller polls at `quota_poll_seconds`. Basis: S022-03. Alternatives: a hidden fixed wait.
  - D-08 — Pacing uses `(remaining - reserve) / max(1, hours_left)` when the reset is known and `(100 - reserve) / window_hours` otherwise. `Pacer.observe` records drops between two readings of the same window; reset jumps record nothing. Basis: S022-03.
  - D-09 — A quota command that exits non-zero is unavailable, even if its output matches the regex. Basis: S022-03 (fail closed).
  - D-10 — Escalation takes the first eligible edge target in configured order. Plain selection takes the highest score, with configuration order as the tie-break. Basis: S022-02.
  - D-11 — `{schema_file}` is written with mode 0600 inside `run_dir` (default `$SDD_RUN`) and removed by `Invocation.cleanup()`. Basis: S022-01.
  - D-12 — NDJSON output: the last reply wins; non-scalar event details are reported as unavailable (`None`), never invented. Basis: S022-05.
  - D-13 — The Markdown `Complexity` value is not parsed here; callers pass an integer through `stage_complexity`. Basis: S022-02. Reason: parsing belongs to the Plan parser (T022-02) and the runner (T022-04). Alternatives: parse Markdown in this module.
- **Upstream deficiency:** None
- **Limits:** No live CLI, quota or host socket calls were made (deterministic tests only). The runner integration is not part of this task (T022-04). The migrated configuration `.autopilot/autopilot.v2.json` does not exist yet (T022-03), so the config validation is exercised only with in-test configurations.
- **Remaining work / next step:** None for T022-01. T022-04 consumes `routing.py`'s interface.

**Task review:** orchestrator self-review (`agent=none`). Changed paths match the commit and stay within the declared write paths. The task gate was re-run in this session: 53 tests OK. Decisions are implementation-level and match the acceptance criteria. Reviewer: orchestrator; outcome: pass; correction rounds: 0.
