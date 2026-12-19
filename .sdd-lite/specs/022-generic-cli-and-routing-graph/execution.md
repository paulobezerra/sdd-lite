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

## T022-03 — Generic configuration and workflow guidance (attempt 1)

- **Kind:** spec task
- **Requirements / task:** S022-01, S022-02, S022-03, S022-05, S022-06 · T022-03
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** d4f5e30 (`feat(T022-03): add generic routing configuration and guidance`)
- **Changed paths:** `.autopilot/autopilot.v2.json`, `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/templates/plan.md`, `README.md`, `docs/index.html`
- **Checks and results:**
  - `python3 .autopilot/check.py` → `OK: 16 files, 9 commands`, exit 0 (gate).
  - Configuration validation: `routing.load_config_file('.autopilot/autopilot.v2.json')` loads (4 CLIs, 10 nodes); `build_invocation` expands the codex fresh call with `--output-schema` to a run-dir file, and the claude resume call with `--resume <session>` and `--effort low` spliced from node `args`.
  - Quota probes against samples: claude `Current session 20% used` and `week (all models) 60% used` → 40 (minimum remaining); agy `Gemini Models … 55%` and `… 30%` → 30; codex probe run with a fake `HOME` holding a `rate_limits` JSONL record → two windows, parsed to 60 with the tightest reset; no data → unreadable (`None`).
  - `python3 .autopilot/test_routing.py` → 53 tests OK; `python3 .autopilot/test_waves.py` → 27 tests OK (regression; neither file changed).
  - Test-first: not applicable as code tests. For this docs/config task the error-detecting check is the strict loader plus the quota probes above; the loader is the same one the runner uses.
  - Manual review: the diff was read for JSON escaping (`\\d` in the claude/agy/codex regexes), stale `model table` and tier wording (only legacy migration notes remain), and that `.autopilot/autopilot.json` is byte-identical to the pre-022 file.
  - Test deletions: none.
- **Decisions:**
  - D-01 — The strong Claude node (`sonnet` with `args` `["--effort", "low"]`) and the approver Claude node (`sonnet`) share the model string `sonnet`. Basis: S022-02 independence, which compares the model string, and the fact that `{model}` is passed to the CLI as-is, so a distinct string would change the CLI argument. Reason: the effort difference is carried by `args`; when an author used `sonnet`, the approver excludes that node and picks another compatible node. Alternatives: a distinct model string (it would be sent to the CLI and break it).
  - D-02 — Stage defaults `spec`/`plan`/`review` 3, `approver` 4, `code` 2, `retry` 3; weights `quota 1.0`, `cost 1.0`, `overprovision 0.5`. Basis: S022-02 and the Plan layers (cheap/medium Code, strong authors, top approver). Reason: an eligible offline `cost 0` node (unlimited quota, score 1.0) outscores any paid node, since paid scores are at most 0 at the same capability.
  - D-03 — Node mapping from the old rows: `medium`/`cheap` → capability-2 nodes; `strong` → capability-3 nodes; `top` → capability-4 nodes; models unchanged. Basis: S022-06 (existing intended model set). Alternatives: one node per row entry with a row label (rejected; the contract has no row concept).
  - D-04 — Reserves: claude 35, agy 15, codex 15 (old `reserves`); opencode is `"unlimited"`, so its old reserve 0 is not needed. Basis: S022-03.
  - D-05 — Quota probes: claude `claude -p /usage` (regex on `used`) and agy `agy usage` (regex on `remaining`) as before. Codex has no known usage command, so its existing rate-limit JSONL read is carried by an inline `python3 -I -c` probe that prints `remaining`/`resets_at` lines; without data it prints nothing, which fails closed. Basis: S022-01 (argv probe, no provider branches; fail closed). Alternatives: a repository script (outside this task's write paths) or `unlimited` (no pacing).
  - D-06 — Output parsers: claude reply `result`, session `session_id`; agy reply `result`, session `conversation_id`; codex NDJSON reply `item.text`, session `thread_id`, event `type`/`item.type`; opencode NDJSON reply `part.text`, event `type`. The old agy `structured_output` fallback is not expressible with one reply path and is dropped. Basis: S022-01 (`json_path`). The exact opencode, agy and codex field names are not verified here (see Limits).
  - D-07 — Session handling: fresh claude calls pass no session id (the runner passes `None`), and the session id comes from output `session_id`; the old generated uuid is not reproducible in the generic contract. Basis: S022-01 (missing session means fresh retry, not guessed state).
  - D-08 — opencode declares no `resume_command`, so a resume request is refused and the runner retries in a fresh session. Basis: S022-01/02. Reason: the POC did not test resume, so no resume path is guessed.
  - D-09 — Codex `-o answer.txt` is replaced by the NDJSON `item.text` reply; `model_reasoning_effort="medium"` stays a literal argv element. Basis: S022-01 (the runner owns output files; no run-dir placeholder exists).
  - D-10 — `strip_env` lists the five API-key variables for every CLI, as the old `clean_env` did. Basis: S022-01 (redaction of stripped values) and the existing credential boundary.
  - D-11 — opencode `env` carries `OPENCODE_CONFIG_CONTENT` with `limit.context 65536`, `limit.output 8192` and `compaction.auto false`, as in POC-01 attempt 2. `host_bridge` is `.autopilot/.ollama/host.sock` → `127.0.0.1:11434` with health `/api/tags`, the socket and endpoint `delivery.sh` already uses. Basis: S022-06.
  - D-12 — Operational values are written explicitly, equal to the current `autopilot.json` where it has one (`item_minutes`/`call_minutes` 0, attempts 3/3/2, `cooldown_minutes` 15, `window_hours` 5) and to the schema defaults otherwise. Basis: S022-03 (explicit intervals; disabled limits by default).
  - D-13 — Escalation edges go from the offline node to the cheap paid nodes in order, then up one capability tier within the same CLI family, ending at the top nodes. Basis: S022-02 (ordered escalation; no cycles).
  - D-14 — `refine`, `autopilot`, `code`, `plan` and the template describe the contract that T022-04's runner implements (validation before dispatch, legacy-key rejection, layered waves, optional `Complexity`, logbook progress). Basis: S022-05. Reason: the instructions must agree with the interface, which this task fixes; runtime behavior follows in T022-04.
  - D-15 — Post-022 cutover is documented in `autopilot.md` (step 5) and `README.md` (upgrade step 4): at `BOOTSTRAP_PAUSE after 022`, replace `.autopilot/autopilot.json` with `.autopilot/autopilot.v2.json`. The cutover itself is not performed here. Basis: S022-06.
- **Upstream deficiency:** None
- **Limits:**
  - No live CLI, quota, Ollama or paid calls were made; the configuration is validated by the loader and the probes run on samples, so provider field names are unverified. The refine per-CLI probe must confirm: the opencode `part.text` reply path and the absence of resume; the agy `result` and `conversation_id` fields; the codex `item.text`/`thread_id` fields and that `codex exec resume` accepts `--output-schema` (schema args are appended to resume calls too); the claude `result`/`session_id` fields; and the codex inline quota probe against the real session format.
  - `.autopilot/autopilot.json` is kept for pre-022 delivery, so the v2 file is not used by any runner yet; the loader and the guidance describe the T022-04 interface.
  - The `opencode` node is documented for the offline case but has not been run through the bridge in this task.
- **Remaining work / next step:** None for T022-03. T022-04 consumes `routing.load_config_file` and must make the runner read `autopilot.json`/`autopilot.v2.json` through it; the refine probes above remain before any unattended run.

**Task review:** orchestrator self-review (`agent=none`). Changed paths match the commit and stay within the declared write paths. The task gate was re-run in this session: `check.py` OK, exit 0. Decisions are implementation-level and match the acceptance criteria. Reviewer: orchestrator; outcome: pass; correction rounds: 0.

## T022-04 — Integrate runner, bridge and delivery regression coverage (attempt 1)

- **Kind:** spec task
- **Requirements / task:** S022-01, S022-02, S022-03, S022-04, S022-05, S022-06 · T022-04
- **Status:** SUCCESS
- **Agent:** none (orchestrator, user-authorized)
- **Commit:** fbdac3b (`feat(T022-04): integrate runner, bridge and delivery regression coverage`)
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`
- **Checks and results:**
  - `python3 .autopilot/test_routing.py` → Ran 53 tests, OK (unchanged).
  - `python3 .autopilot/test_waves.py` → Ran 27 tests, OK (unchanged).
  - `python3 .autopilot/test_delivery.py` → Ran 43 tests, OK: the 37 existing tests on generic fixtures plus 6 new tests in `GenericRunnerTests` (legacy rejection, bridge declarations, secret redaction, approver instructions, bridge start and cleanup around a check run with a fake `socat`, and a two-task parallel wave integrated through worktrees).
  - `python3 .autopilot/check.py` → `OK: 16 files, 9 commands`, exit 0.
  - `sh -n skills/sdd-lite/scripts/host-deliver.sh` → OK. `python3 -m py_compile` of `deliver.py` and `test_delivery.py` → OK. pyflakes is not installed; an AST check found and removed two unused imports.
  - Smoke: `deliver.py --bridge-config` on the shipped `autopilot.v2.json` prints `.autopilot/.ollama/host.sock`, `127.0.0.1:11434`, `/api/tags`; on the legacy `autopilot.json` it exits 1 with the migration message.
  - Test-first: not followed. The fixtures and new tests were written in the same pass as the runner change, so the new tests were not seen failing first. The first full run failed 11 tests (fixtures and a worker path filter, both fixed) and the second failed 4 (bridge ordering, fixed); the final run passed.
  - Test deletions: none. Test changes: the fixtures moved to the generic configuration and a fake Claude that replies through `result` and runs one worker session per task; `FAKE_TWO_TASKS` selects a two-task wave.
- **Decisions:**
  - D-01 — The runner loads `.autopilot/autopilot.json` through `routing.load_config_file` at import, so configuration is validated before any dispatch; legacy keys fail with the migration message. Basis: S022-06. Reason: no silent defaults. Alternatives: a compatibility reader (rejected by the Spec).
  - D-02 — The Code stage dispatches Plan waves with `waves.run_plan`. Each worker attempt runs `{skill} code <TASK> agent=none` in its own `git worktree` on a temporary branch from the spec head; verified commits are merged serially in plan order with `--no-ff`. A failed merge is aborted and the attempt's workspace is kept. Basis: S022-04. Alternatives: one orchestrator session (rejected: the runner must dispatch).
  - D-03 — `.git/info/attributes` gets `merge=union` for `.sdd-lite/specs/*/execution.md`, so parallel workers' appended entries are both kept. Basis: S022-04 (no worker overwrites another's evidence). Alternatives: resolve conflicts by hand (not deterministic). Other conflicting files fail the attempt.
  - D-04 — A worker's own `execution.md` is excluded from the declared write-path check, because the Code command requires each worker to record its entry there. Every other changed path must lie under the task's write paths. Basis: S022-04 and Code section 3.
  - D-05 — Stall detection (`stall_seconds`) applies only to CLIs whose parser declares `event_type`, because their progress is observable; other CLIs are bounded only by `call_minutes`. Basis: S022-03 and S022-05. Reason: a CLI that prints its reply at the end would otherwise be killed. Alternatives: stall detection for all CLIs (rejected for this reason).
  - D-06 — A quota or limit message (the existing pattern list) puts that CLI in cooldown for `cooldown_minutes` and moves to another eligible node without counting a failure; more than 10 such switches in one call stop the call. Basis: S022-02 and S022-03 (fail closed, expose the reason). Alternatives: unlimited switches.
  - D-07 — Other failures traverse the first eligible configured edge, else retry in a fresh session, up to the stage's attempts (`plan_attempts`, `review_attempts`, `code_attempts` through the waves). Resume is used only for an author session on the same node whose CLI declares `resume_command`. Basis: S022-02.
  - D-08 — `item_minutes` and `call_minutes` default to 0 (disabled). The item limit excludes quota waits, which are tracked separately. Basis: S022-03.
  - D-09 — Stages: the author uses `plan` on its first attempt and `retry` after; review uses `review` then `retry`; the approver uses `approver` and excludes every author model; each code worker uses its task's complexity. Basis: S022-02.
  - D-10 — Live logbook lines cover wave and task start and result, CLI and model, complexity, quota before and after each call, parsed events (`detail unavailable` when the detail is absent), a heartbeat every `heartbeat_seconds`, pacing waits, and the commit of each integrated task. Basis: S022-05.
  - D-11 — `host-deliver.sh` asks `deliver.py --bridge-config` for the declared bridges. It starts `socat` only for a socket that does not already answer its health path, checks the host service health first, and starts the bridge inside the projection-suspended window around each container run. Cleanup on EXIT, INT and TERM stops only bridges this script started. Basis: S022-06.
  - D-12 — The approver instructions reject over-engineered plans and artificial waves (waves must hold genuinely parallel tasks with disjoint write paths). Basis: S022-05.
  - D-13 — The `{worker}` and `{medium}` placeholders are gone. Review corrections run with `agent=none` in the same session, because subagent choice now belongs to the graph. Basis: S022-01 (no provider branches).
  - D-14 — Redaction replaces every API-key variable and every stripped or configured CLI value with `[hidden]`, longest first. Log lines are serialized with a lock. Basis: S022-05.
- **Upstream deficiency:** None
- **Limits:**
  - No live CLI, quota, Ollama, `socat` or paid call was made. The bridge test uses a fake `socat` and a local HTTP health server; CLI field names remain for the refine probes recorded in T022-03.
  - Runner-level quota waiting and resumption are covered by the routing fake-clock tests and by the selection loop, not by an end-to-end test. The end-to-end run used one CLI with ample quota.
  - Stall detection for streaming CLIs and a failed integration in a live wave are not exercised end to end; `test_waves.py` covers failed integration and preserved evidence.
  - A worker that leaves untracked files (for example, test caches not ignored by Git) fails its attempt. Real projects must ignore such files.
  - `.autopilot/autopilot.json` is still the legacy file, so the new runner refuses it on this branch. This is intended by S022-06: the installed pre-022 runner completes 022's delivery, and `autopilot.v2.json` takes over at the post-022 `BOOTSTRAP_PAUSE`.
- **Remaining work / next step:** None for T022-04. The next steps are the independent Review of 022, the refine probes for each configured CLI before any unattended run, and the post-022 cutover described in T022-03.

**Task review:** orchestrator self-review (`agent=none`). Changed paths match the commit and stay within the declared write paths (`execution.md` aside). The task gate was re-run in this session: routing 53 OK, waves 27 OK, delivery 43 OK, `check.py` OK, exit 0. Decisions are implementation-level and match the acceptance criteria. Reviewer: orchestrator; outcome: pass; correction rounds: 0.

## R-01, R-02, R-03, R-04, P-01, P-02 — Review correction batch (attempt 1)

- **Kind:** Review correction
- **Requirements / task:** R-01, R-02, R-03, R-04, P-01, P-02 · T022-01, T022-02, T022-04
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** a753522 (`fix(R-01): correct review findings R-01..R-04, P-01, P-02`)
- **Changed paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/waves.py`, `.autopilot/test_delivery.py`
- **Checks and results:**
  - `python3 .autopilot/check.py` → OK: 16 files, 9 commands, exit 0.
  - `python3 .autopilot/test_routing.py` → Ran 53 tests, OK.
  - `python3 .autopilot/test_waves.py` → Ran 27 tests, OK.
  - `python3 .autopilot/test_delivery.py` → Ran 50 tests, OK (`GenericRunnerTests`: 13 tests, OK).
  - `python3 -m py_compile` of `deliver.py`, `waves.py` and `test_delivery.py` → OK. `git diff --check` → OK.
- **Decisions:**
  - D-01 — Quota is re-read during an active call every `quota_poll_seconds`. Each sample goes through `update_quota`, which charges only a drop against the newest sample and ignores older samples. A reserve, allowance or unreadable reading terminates the call as a quota failure, so the graph cools the CLI down and reroutes or waits. Basis: S022-03, R-01. Alternatives: check only after exit (rejected by R-01).
  - D-02 — Quota failures have no switch cap. They end in cooldown, escalation, or a wait for reset, and the call stops only on the item limit or on the configured attempts for non-quota failures. Basis: S022-02, S022-03, P-01, R-03.
  - D-03 — Each worker is based on the HEAD at dispatch, which is the integrated HEAD of the previous wave. Integration runs after the wave's workers finish, so siblings share one base. A worker is verified only if its commit descends from that base, its committed execution entry for its own task is SUCCESS with a commit inside the worker history, and its checks record the task gate commands and a pass result. Basis: S022-04, R-02, P-02.
  - D-04 — The item deadline is enforced during active calls. Disabled limits (0) never trigger, and quota waits are excluded through `totals["waited"]`. Basis: S022-03, R-04.
  - D-05 — A failed session is cleared before any retry. A failure with no usable edge retries in a fresh session. Non-quota failures count toward the configured `tries` and raise a stop at exhaustion. Basis: S022-02, R-03.
  - D-06 — Test-first was not followed for this batch. The interrupted worker's partial fixes were already in the tree when this pass began, so the new tests were added against working code and were not seen failing first. The timing tests use real time with wide margins (a deadline 61 seconds in the past, a 5-second sleep), and the quota is deterministic.
- **Upstream deficiency:** None
- **Limits:** None
- **Remaining work / next step:** None for this correction batch. The Review re-audit is recorded separately.
- **Task review:** worker self-check; all six findings addressed in one batch, four suites pass, changed paths within the stated set. Reviewer: worker; outcome: pass; correction rounds: 0.
