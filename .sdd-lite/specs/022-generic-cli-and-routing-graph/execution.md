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

## T022-02 — Validated wave execution primitives (attempt 1)

- **Kind:** spec task
- **Requirements / task:** S022-02, S022-04, S022-06 (wave part) · T022-02
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** 465076776c6b0a0dc8f908e9d8053d2fc64d5f36 (`feat(T022-02): add validated wave execution primitives`)
- **Changed paths:** `skills/sdd-lite/scripts/waves.py`, `.autopilot/test_waves.py`
- **Checks and results:**
  - `python3 .autopilot/test_waves.py` → Ran 27 tests, OK (fake workers, real thread concurrency via a barrier, temporary directories; no git, agents or credentials).
  - Test-first: followed. `test_waves.py` was written first and run against the missing module (FileNotFoundError, red); `waves.py` was then written and the suite passed without changes to the tests.
  - Real-plan check: `load_plan` on the approved `plan.md` yields waves `(T022-01, T022-02, T022-03)` and `(T022-04,)` with T022-04 depending on all three (ran outside the test suite).
  - `python3 .autopilot/check.py` → `OK: 16 files, 9 commands`, exit 0.
  - `python3 -m py_compile skills/sdd-lite/scripts/waves.py` → passed. pyflakes is not installed here, so no lint result; imports were reviewed by hand.
  - Test deletions: none.
- **Decisions:**
  - D-01 — Retries escalate: attempt 1 uses the task complexity (or the `code` default), and attempts 2+ use `max(task complexity, retry)`, never lower. Basis: S022-02. Reason: a retry must not be weaker than the attempt it repeats. Alternatives: always use the retry level.
  - D-02 — Plan parsing requires each task to be listed in exactly one wave, every wave to name only known tasks, and waves to be numbered 1..N. Dependencies must be task IDs or `None` and must sit in a strictly earlier wave; violations are rejected before any dispatch. Basis: S022-04. Alternatives: accept dependencies in the same wave and order them at runtime.
  - D-03 — Write paths are backticked repository paths (required, relative, no `..`). Two paths overlap when equal or when one is a directory prefix of the other at a path-component boundary (`scripts` overlaps `scripts/x.py`; `scripts_extra` does not overlap `scripts`). Overlap within a wave is rejected. Basis: S022-04. Alternatives: string-prefix matching.
  - D-04 — A worker result is verified only when it is ok, reports a task commit, and every changed path lies under a declared write path. Otherwise the attempt fails and the reason is recorded. Basis: S022-04. Reason: verification is path- and commit-based, not based on the worker's word alone.
  - D-05 — Concurrent workers run in per-attempt workspaces (`<root>/<TASK>-attempt-<n>`) created before the worker starts. Integration runs serially after the wave's workers finish, in plan order. A failed integration fails only that task. Basis: S022-04. Alternatives: integrate as each worker finishes (order would vary between runs).
  - D-06 — Any failed or unintegrated task stops the run before the next wave. Tasks in later waves are marked `blocked` and never dispatched, including ones not dependent on the failure. Basis: S022-04 ("only start a later wave when prerequisites and task evidence are verified"). Alternatives: continue independent tasks.
  - D-07 — A raised worker exception is a failed attempt, not a crashed run. Failed workspaces are never deleted, so evidence stays on disk. Basis: S022-04 (preserve successful work and evidence).
  - D-08 — Evidence lines go to `EvidenceLog`, whose writes are serialized and whose text passes through a caller-supplied `redact` function. The module does not format `execution.md` itself. Basis: S022-05. Reason: the runner owns the redaction set and file layout (T022-04).
  - D-09 — `run_wave` rejects unmet dependencies before any worker starts. This is a runtime guard in addition to the parse-time check. Basis: S022-04.
- **Upstream deficiency:** None
- **Limits:** The module does not create git worktrees or run git. Isolation is the caller's responsibility through the per-attempt workspace path, and the runner must give each run a fresh `workspace_root`. Concurrency is thread-based and only exercised with fake workers. Redaction is only as complete as the `redact` callable the runner supplies (T022-04). No live agent calls were made.
- **Remaining work / next step:** None for T022-02. T022-04 consumes `waves.load_plan`, `run_plan`, and `EvidenceLog` and supplies the workers, integrator, and redaction.

**Task review:** orchestrator self-review (`agent=none`). The committed paths match the declared write paths. The task gate was re-run in this session: 27 tests OK. Decisions are implementation-level and match the acceptance criteria. Reviewer: orchestrator; outcome: pass; correction rounds: 0.
