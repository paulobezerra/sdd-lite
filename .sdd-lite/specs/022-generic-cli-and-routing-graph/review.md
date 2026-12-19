# REVIEW — Generic CLI and routing graph

**Source:** [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-19 · **Status:** complete

## Baseline and limits

Audited HEAD `84a3dd3f57d1a551d19585af0fed7c5632b19084` on `spec/022-generic-cli-and-routing-graph`, against base `98558091eceabbd4fcd39eb8aeb871904c58fa16`. Working tree initially clean. `git diff --check` passes; no matching remote branch was advertised by `git ls-remote`. Publication is unverified and not required here. The approved artifacts and four SUCCESS execution entries were compared with the implementation; execution claims are not proof. No `poc/*` branches exist; the recorded POC configuration values are contractually required and no delivery code copy was identified. Live paid CLIs and actual provider formats are unverified, as permitted by the spec.

Current checks on Linux/Python 3: `python3 .autopilot/check.py` passed; `python3 .autopilot/test_routing.py` passed 53 tests; `python3 .autopilot/test_waves.py` passed 27 tests. Delivery suite still running at initial report. Existing behavioral tests are retained; execution reports no test deletions. Test-first was not followed for T022-01 and T022-04; this is a historical process limit.

## Verified requirements

T022-01 implements configuration validation, argument expansion, parsing, scoring and fake-clock pacing primitives (S022-01–03); the runtime integration has the monitoring and retry defects below. T022-02 parses waves and serializes integration, but T022-04 does not enforce prerequisites correctly at the boundary (S022-04). T022-03 supplies configuration and guidance including the authorized deferred cutover (S022-05–06); provider behavior remains subject to refine probes. T022-04 integrates worktrees, bridge and approval; the defects below block acceptance. No live external deployment was requested.

## Findings

- **R-01 — Cloud quota is never monitored during a session.** **Status:** closed. **Evidence:** `skills/sdd-lite/scripts/deliver.py` `run_invocation` only checks timeout, output, and heartbeat; `call` reads quota only after the process exits. **Impact:** a long-running cloud session can exceed reserve or hourly allowance and stale/unreadable quota does not stop it, contrary to S022-03. **Correction:** monitor active cloud calls at the configured polling interval, record incremental consumption safely and terminate/pause on unreadable, exhausted or paced quota; route retry through the graph. **Acceptance and test:** deterministic fake quota/session tests cover periodic monitoring, reserve/allowance and unreadable readings, unlimited sessions, and correct retry without double-counting; run delivery and routing suites.
- **R-02 — Dependent waves use stale code and unverified evidence.** **Status:** closed. **Evidence:** `code_waves` captures `head` once before `run_plan`; every worker worktree uses that same head, even in later waves. `waves.verify_result` checks only a commit and path list; `verify_tasks` runs only after all waves. **Impact:** dependent workers cannot see prerequisites and may start after a worker that committed no valid successful task evidence or passed gate. **Correction:** base each wave on the latest integrated HEAD; verify each task's committed success, commit ancestry and required gate evidence before advancing, while preserving successful work and isolated parallel workspaces. **Acceptance and test:** integration tests with two dependent waves demonstrate prerequisite code visible, invalid/missing task evidence blocks the second wave, and completed work survives failure; run wave and delivery suites.
- **R-03 — Retry behavior adds an unconfigured fatal quota limit and may resume a failed session.** **Status:** closed. **Evidence:** `call` stops after `quota_switches > 10` despite S022-03's explicit configured limits, and retains `session_state` when falling back after failure, allowing the same node to resume. **Impact:** temporary quota waits can fail arbitrarily and failure retry can reuse the failed session contrary to S022-02. **Correction:** remove hidden quota-switch cap, wait according to quota/cooldown and ensure failure retries without a usable edge start fresh. **Acceptance and test:** deterministic tests cover more than ten temporary quota events without an arbitrary stop, configured attempt exhaustion, and fresh-session fallback; run delivery suite.

- **R-04 — Item timeout is not enforced during an active call.** **Status:** closed. **Evidence:** `item_limit_check` is called before selection and after quota waits, while `run_invocation` checks only `call_minutes`; `item_minutes` can elapse during a long call and the result can proceed. **Impact:** an explicitly configured item limit does not bound active work as required by S022-03. **Correction:** enforce the item deadline during active subprocess execution while continuing to exclude quota waiting. **Acceptance and test:** deterministic test shows a long-running call is terminated when the item deadline expires, disabled limits remain disabled, and quota wait is excluded; run delivery suite.

## Decision audit

- **P-01 — Hidden quota switch cap.** **Status:** closed. **Source:** T022-04 D-06. **Criterion:** S022-02 and S022-03 require configured attempt/cooldown limits and temporary quota waits, with no hidden fatal limits. **Impact:** temporary exhaustion can block valid delivery. **Classification:** blocking. **Correction:** code P-01 together with R-03.
- **P-02 — Task verification omits required evidence.** **Status:** closed. **Source:** T022-02 D-04 and T022-04 D-02/D-04. **Criterion:** S022-04 requires verified task evidence and gates before later waves. **Impact:** an unverified result can unlock dependents. **Classification:** blocking. **Correction:** code P-02 together with R-02.

All other recorded D-NN decisions and task reviews were considered against the approved criteria and observed conventions; no additional divergence was identified. All Upstream deficiency fields say None. POC settings are explicitly approved by S022-06; no POC branch or code merge was found.

## Re-audit

Audited HEAD `a60d552` (corrections `a753522`, record `docs(R-01)`), working tree clean apart from this file. Current runs on Linux/Python 3 (2026-12-19): `check.py` OK; `test_routing.py` 53 OK; `test_waves.py` 27 OK; `test_delivery.py` 50 OK; `git diff --check` clean. Code inspection: R-01 quota polled during active calls (unreadable/exhausted kills and routes via graph); R-02 each worker based on current wave HEAD with ancestry, SUCCESS entry and gate evidence verified; R-03 hidden 10-switch cap removed, session state cleared on fallback; R-04 item deadline enforced during calls. P-01 and P-02 closed with R-03 and R-02. Limit: timing tests use the real clock with wide margins; live CLIs remain unverified as permitted.

**Final audit HEAD:** `7b5201a5e0b82ea8a39e21d6733d8c13aac51945` (2026-12-19). Re-ran `check.py` OK, `test_routing.py` 53 OK, `test_waves.py` 27 OK, `test_delivery.py` OK (all exit 0); `git diff --check` clean; working tree clean before this edit. No new findings.

## Delivery summary

Generic CLI routing graph, configuration and guidance, wave parsing/integration and delivery runner integration, with review corrections for quota monitoring, wave base and evidence, retry behavior and item timeout. No open issues.

## Conclusion

No R-NN or blocking P-NN is open. Status: complete.
