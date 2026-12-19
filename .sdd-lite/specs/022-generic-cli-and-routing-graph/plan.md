# PLAN — Generic CLI and routing graph

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-19 · **Status:** approved

## Delivery strategy

Build the provider-neutral routing and wave primitives alongside the independently authored workflow/configuration changes, then integrate them into the existing runner and exercise the whole delivery path. To keep 022's own delivery working under the active pre-022 runner, `.autopilot/autopilot.json` stays compatible on the `022` branch and the migrated config is shipped as `.autopilot/autopilot.v2.json` for the post-022 `BOOTSTRAP_PAUSE` cutover when `/skill` is promoted to `release/v2.0`. The release-branch baseline exception is recorded in Spec; both artifacts require independent joint approval before Code.

## Tasks

- **T022-01 — Generic CLI routing, quota and pacing primitives.**
  - **Requirements:** S022-01, S022-02, S022-03, S022-06.
  - **Precondition:** Approved Spec and Plan; current runner and its tests available for characterization.
  - **Scope:** Implement provider-neutral config validation, argv expansion, parser/session handling, environment sanitization, quota readings, graph selection/escalation and fake-clock pacing in a standalone runner module. Defaults and errors follow the Spec; expose a small interface for runner integration.
  - **Write paths:** `skills/sdd-lite/scripts/routing.py`, `.autopilot/test_routing.py`.
  - **Acceptance:** Given arbitrary fake CLIs and nodes, selection, resume and quota behavior follow the declared contract; malformed inputs and unavailable readings fail safely, without provider name checks or leaked secrets.
  - **TDD/characterization:** Add failing fake-CLI and clock tests covering templates, parsing, environment, independent model exclusion, scoring, edges, reserve, reset and pacing before implementation.
  - **Gate:** `python3 .autopilot/test_routing.py`; inspect error and redaction behavior.
  - **Dependencies:** None.

- **T022-02 — Validated wave execution primitives.**
  - **Requirements:** S022-02, S022-04, S022-06.
  - **Precondition:** Approved Spec and Plan; task and execution evidence formats are available.
  - **Scope:** Implement Plan task/complexity and wave parsing, dependency and path-overlap validation, and isolated concurrent task execution with serialized integration and evidence coordination in a standalone module. Provide interfaces for the runner to invoke selected workers and verify task results.
  - **Write paths:** `skills/sdd-lite/scripts/waves.py`, `.autopilot/test_waves.py`.
  - **Acceptance:** Disjoint tasks run in a real wave, integrate safely, and preserve successful work on failure; invalid overlap, duplicate tasks and unsatisfied dependencies block dispatch.
  - **TDD/characterization:** First add fake-worker tests for multiple tasks, isolation, failed integration, retries, ordering and preserved evidence.
  - **Gate:** `python3 .autopilot/test_waves.py`.
  - **Dependencies:** None.

- **T022-03 — Generic configuration and workflow guidance.**
  - **Requirements:** S022-01, S022-02, S022-03, S022-05, S022-06.
  - **Precondition:** Approved Spec and Plan and its specified configuration contract.
  - **Scope:** Ship the migrated generic configuration at `.autopilot/autopilot.v2.json` matching the Spec's exact schema with the existing intended models, per-node `args` (`--effort low`), `schema_args`, `quota` regexes, `host_bridge`, explicit operational intervals, and POC local settings (leaving `.autopilot/autopilot.json` compatible on the `022` branch for pre-022 delivery until the post-022 `BOOTSTRAP_PAUSE` cutover); update refine, autopilot, code, plan and template instructions and any directly affected user documentation to describe setup, validation, post-022 cutover, operation and approval of proportional waves. Do not add secrets.
  - **Write paths:** `.autopilot/autopilot.v2.json`, `skills/sdd-lite/commands/refine.md`, `skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/commands/code.md`, `skills/sdd-lite/commands/plan.md`, `skills/sdd-lite/templates/plan.md`, `README.md`, `docs/index.html`.
  - **Acceptance:** Configuration expresses the Spec's chosen routing and operational defaults; instructions agree on generic CLI setup, offline requirements, migration, task complexity and layered waves.
  - **TDD/characterization:** Check JSON validity and manually compare documented examples and old settings against the Spec and config; run the repository link/command gate.
  - **Gate:** `python3 .autopilot/check.py`; manual config and documentation consistency review.
  - **Dependencies:** None.

- **T022-04 — Integrate runner, bridge and delivery regression coverage.**
  - **Requirements:** S022-01, S022-02, S022-03, S022-04, S022-05, S022-06.
  - **Precondition:** Routing and wave modules and configuration/guidance are complete and verified.
  - **Scope:** Replace provider-specific runner invocation and fixed tiers with the new modules; dispatch approved waves and retries, monitor quota, sanitize live logs and preserve all approval, task and delivery gates. Expose `--bridge-config` on `deliver.py` and update `host-deliver.sh` to manage host socket bridge lifecycle and cleanup declaratively from configured `host_bridge` entries; update deterministic integration tests and approver prompt to enforce proportional multi-task plans.
  - **Write paths:** `skills/sdd-lite/scripts/deliver.py`, `skills/sdd-lite/scripts/host-deliver.sh`, `.autopilot/test_delivery.py`.
  - **Acceptance:** A fake end-to-end run exercises arbitrary CLIs, quota wait and retry, multiple worker tasks, independent approval, safe serialized evidence and live sanitized logging; failures preserve work, stop dependents and clean up the bridge. Existing delivery and snapshot gates remain effective.
  - **TDD/characterization:** Add failing integration fixtures before wiring for fake CLI sessions, timeout defaults, pacing interruption, task conflicts, log redaction and bridge cleanup; preserve existing delivery regression tests.
  - **Gate:** `python3 .autopilot/test_routing.py`, `python3 .autopilot/test_waves.py`, `python3 .autopilot/test_delivery.py`, `python3 .autopilot/check.py`; review complete diff and config/docs consistency.
  - **Dependencies:** T022-01, T022-02, T022-03.

## Execution waves

- **Wave 1:** T022-01, T022-02, T022-03.
- **Wave 2:** T022-04.

## Risks and final verification

The three first-wave tasks have disjoint write paths and use the agreed Spec as their interface; integration resolves any interface mismatch without changing the approved contract. Verify all task requirements, migrated configuration, existing approval and delivery checks, preserved state under partial failure, and actual log redaction together. CLI-specific behavior and the host Ollama bridge still need the configured refine probes before real unattended use; deterministic tests cannot prove live provider access. Code is blocked until independent approval of both proposed artifacts.
