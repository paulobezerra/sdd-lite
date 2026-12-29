# SPEC — `sdlc` CLI tool and generated index

**ID:** 007-sdlc-tool-and-index · **Status:** approved · **Date:** 2026-12-22
**Branch:** `feature/007-sdlc-tool-and-index`
**Approved commit:** debcda7

## Origin

[Item 007 — Ferramenta `sdlc` e índice gerado](../../../sdlc-lite-backlog-de-melhorias.md) from `sdlc-lite-backlog-de-melhorias.md`.

## Need

Today, every mechanical step of the SDLC Lite workflow is described in prose across `skills/sdlc-lite/commands/` and `skills/sdlc-lite/guidelines/`: picking the next free `NNN` ID across `.sdlc/specs/`, `.sdlc/bugs/`, and any enabled backlog; checking `git status` and the declared integration branch; creating the folder from a template and the `feature/NNN-name` or `fix/NNN-name` branch; validating artifact headers, `Status`, `Open items`/`Open decisions`, `Approved commit`, and post-approval `git diff` invariants; executing `Status` transitions (`C1 → C2` local approval commits, `blocked` with reason/return stage + `## Status history`, resume, `cancelled`); and collecting Git commit references and changed files into `execution.md`.

Because agents execute these deterministic steps by hand from prose:
1. **Variation and rework (hurts Efficient):** agents occasionally pick colliding IDs, forget a precondition check, drift from header/table syntax, or misrecord commit hashes.
2. **Token overhead (hurts Economical):** every stage re-reads prose instructions for mechanical checks and inspects multiple `.sdlc/specs/` folders manually to know what exists and what state each spec is in.

Desired outcome: a standard-library-only Python CLI tool (`skills/sdlc-lite/scripts/sdlc.py`) that deterministically performs all mechanical workflow operations (`new`, `list`, `check`, `state`, `evidence`) with short text output and `--json` support, enforces strict read-only-by-default (`--apply`) and filesystem/Git safety boundaries, maintains a tool-generated `.sdlc/index.md` read only in `backlog`, `spec`, and `bug` triage (never in `code` or `review`), and replaces the corresponding mechanical prose steps across all stage instructions.

## Scope

- **Included (locked decisions):**
  - **Bundled Python standard-library-only CLI (`skills/sdlc-lite/scripts/sdlc.py`):** compatible with Python 3 (validated on Python 3.13.3 in this environment), zero third-party runtime dependencies, invoked by stage instructions via `python3 <skill-dir>/scripts/sdlc.py <subcommand> ...`. Pre-merge security verification relies strictly on the local gate (`python3 tools/skill-security-gate.py`); any remote `skills.sh` audit alert raised after publishing to `main` is tracked and resolved as a follow-up bug (with Option B available as fallback if needed).
  - **Scanner-safe code hygiene by construction (`skills.sh` Gen Agent Trust Hub, Socket, Snyk, and local SkillSpector `2.14.0`):** `sdlc.py` must use only `subprocess.run(["git", ...], shell=False)` with fixed argument lists (never `eval`, `exec`, `os.system`, `os.popen`, or `shell=True`), zero network/HTTP calls in Python (no `urllib`/`http.client`/`socket`), zero reads of credentials, `.env`, `~/.ssh`, `~/.aws`, or `os.environ` dumps, strict project-root path containment, and treat all Git output strictly as untrusted data.
  - **Five subcommands:**
    - `new`: allocates the next free `NNN` (or validates an explicit ID against `.sdlc/specs/`, `.sdlc/bugs/`, and an enabled backlog), scaffolds the artifact folder and file (`spec.md` or `bug.md`) from the skill's template, refreshes the declared integration branch from `origin` (per `.sdlc/project-context.md`), verifies a clean working tree, and creates `feature/NNN-name` or `fix/NNN-name` (refusing if the branch already exists). Updates `.sdlc/index.md` when creating a spec.
    - `list`: lists specs (and optionally bugs) filtered by `Status`, and regenerates `.sdlc/index.md` when `--apply` is passed (read-only preview without `--apply`).
    - `check`: always read-only; validates frozen artifact headers, `Status` values, `Open items` / `Open decisions` readiness gates, `Blocked` + `Return to` / `## Status history` consistency, `Approved commit` + `git diff <C1-short-sha> -- <artifact>` post-approval contract-body integrity, and stage preconditions (`spec`, `plan`, `bug`, `code`, `review`).
    - `state`: validates and applies frozen `Status` transitions (`proposed` ↔ `decision pending` → `approved`; active ↔ `blocked` with `--reason` + `--return-to` + `## Status history`; `resume` preserving or invalidating `Approved commit` based on contract-body diff; any → `cancelled` with `--reason` + `## Status history`) and updates `.sdlc/index.md` for spec changes. On `state <target> approved --apply`, verifies readiness gates (`spec.md` has no `## Open items`; `bug.md` has `Open decisions: None`) and executes the `C1 → C2` local commit protocol automatically (staging and committing **only** the target artifact, reusing `C1` if already cleanly committed, never sweeping unrelated changes, never pushing).
    - `evidence`: collects `Approved commit`, `Base commit`, delivery commits, and changed file paths from Git and updates `## References` in `execution.md` (creating from template if absent, strictly append-preserving existing delivery commits and `## Checks` rows, adding `- **Changed files:**` inside `## References` without copying diffs or full command outputs and preserving the frozen 5-section body).
  - **Output contract:** concise human-readable text output by default and `--json` on all five commands (including a `"schema_version": 1` field to keep item 012's extension contract non-breaking), with deterministic exit codes (`0` success, non-zero on validation/safety/precondition failure).
  - **Safety invariants (universal `--apply`):** read-only dry-run by default across all mutating commands (`new`, `list`, `state`, `evidence`) — no file writes, branch creation, or commits occur unless `--apply` is explicitly passed (`check` is always read-only); never overwrites existing artifacts (`new` refuses existing folders/files; `state` and `evidence` perform bounded structural updates only; `.sdlc/index.md` is tool-owned); never deletes files or branches; strictly contained inside the resolved project root (rejecting symlink/path traversal outside the repository); refuses to create an existing branch or run `new` on a dirty working tree.
  - **Generated index (`.sdlc/index.md`):** one row per spec (`ID`, `Title`, `Status`, `Front`, `Link`), written exclusively by the `sdlc` tool. Read in `backlog` (future item 009), `spec`, and `bug` triage; **never** read in `code` or `review`. Promoted from "Planned non-breaking extensions" into the frozen artifact contract in `skills/sdlc-lite/guidelines/workflow.md`.
  - **Stage instructions and docs alignment:** replace mechanical prose steps in `skills/sdlc-lite/commands/{spec,plan,bug,code,review}.md`, `skills/sdlc-lite/guidelines/{workflow,branching}.md`, `skills/sdlc-lite/templates/execution.md`, `skills/sdlc-lite/SKILL.md`, `README.md`, and `docs/index.html` with `sdlc` invocations.
  - **Automated tests and end-to-end validation:** automated Python `unittest` suite (`tests/test_sdlc.py`, outside `skills/sdlc-lite/`) covering failure cases and idempotency (running twice produces zero changes) for every command; an end-to-end test feature executed from start to finish without the agent choosing ID, branch, or state by hand; and local `python3 tools/skill-security-gate.py` verification as the sole pre-merge security gate.
- **Out of scope:**
  - Removing project state from `.sdlc/project-context.md` and `.sdlc/implementation.md` (item 008).
  - Backlog command and `.sdlc/backlog/<front>.md` per-front backlog format (item 009; `.sdlc/index.md` includes the `Front` column populated as `-` or from `Origin` until item 009 defines fronts).
  - `doc` command (item 010) and leftover-tests rule (item 011).
  - Formal public extension contract documentation for `--json` schemas (item 012).
  - End-to-end token/time benchmarking against other market players (item 013).
  - Pushing branches, creating PRs, or running unsupervised execution loops.
  - Pre-merge remote `skills.sh` audit verification (not possible before merge per bug 002: the installer displays `main`'s audit and the `skills.sh` audit API has no branch parameter, and it would require pushing; any remote alert after publishing to `main` becomes a follow-up bug).
- **Constraints and baseline:**
  - Must preserve the multi-agent premise (`skills/sdlc-lite/guidelines/workflow.md`): no workflow rule may rely on hooks, plugins, or agent-specific session state; any agent with terminal access can invoke `sdlc`.
  - Must preserve all frozen `.sdlc/` paths, header keys, `Status` values, `Result`/`Self-review`/`Severity` values, 5-section `execution.md` structure, and fixed-English structural markers from items 004, 005, and 006.
  - Any file placed inside `skills/sdlc-lite/` is scanned by the mandatory pinned SkillSpector `2.14.0` static security gate (`python3 tools/skill-security-gate.py`) and must produce zero unapproved findings.
  - **Alignment with SDLC Lite's four values:**
    - *Efficient (gain):* eliminates manual ID/branch/status/diff/evidence execution and rework.
    - *Economical (gain):* shrinks prose instructions in `commands/` and lets `spec`/`bug` read a single `.sdlc/index.md` instead of scanning all spec folders, while keeping `code` and `review` free from reading `.sdlc/index.md`.
    - *Agile (gain):* Option A preserves single-command install (`npx skills add paulobezerra/sdlc-lite -g`) with zero extra CLI setup.
    - *Effective (gain):* deterministic validation of `Approved commit`, post-approval diffs, `C1 → C2` commits, state transitions, and safety boundaries prevents silent contract drift.

## Acceptance criteria

- **AC-01 (`new` command — ID, template, branch, safety, and idempotency):** given a Git repository with `.sdlc/project-context.md` declaring the integration branch (or when the agent passes `--base <branch>`), with or without uncommitted changes of the user, when `sdlc new spec <slug>` (or `bug`) runs without `--apply`, then it outputs the planned next free `NNN`, folder path, and branch without creating files or branches; when run with `--apply`, it creates `.sdlc/specs/NNN-slug/spec.md` (or `.sdlc/bugs/NNN-slug/bug.md`) from the template, creates `feature/NNN-slug` (or `fix/NNN-slug`, or the name passed with `--branch-name`, recorded in the item's `Branch` header) from refreshed `origin/<base>`, updates `.sdlc/index.md` (for specs), leaves the user's uncommitted changes untouched and out of the files it creates, and refuses with a non-zero exit code if the branch already exists, the ID collides, the target path escapes the project root, or Git refuses the branch switch (showing Git's own error) (running a second time fails safely without overwriting or modifying existing files/branches).
- **AC-02 (`list` command and `.sdlc/index.md` generation):** given a project with specs in multiple states, when `sdlc list` runs without `--apply`, then it outputs specs grouped/filtered by `Status` (text and `--json`) without modifying any file; when run with `--apply`, it writes `.sdlc/index.md` with one row per spec (`ID`, `Title`, `Status`, `Front`, `Link`), and running `sdlc list --apply` twice in a row produces byte-for-byte identical output (`changed: false` on the second run).
- **AC-03 (`check` command — frozen contract & stage preconditions):** given valid and invalid artifacts (missing headers, invalid `Status`, `spec.md` with `## Open items`, `bug.md` with open decisions, `blocked`/`cancelled` contracts, or `approved` artifacts with a post-approval contract-body diff against `Approved commit`), when `sdlc check <target> [--stage <stage>] [--json]` runs, then it never modifies files or Git, exits `0` when all contract and stage preconditions pass, exits non-zero with specific machine-readable failure diagnostics on every invalid case, and running twice yields identical output.
- **AC-04 (`state` command — validated transitions, `C1 → C2`, `blocked`/`cancelled`, and index update):** given a spec, plan, or bug artifact, when `sdlc state <target> <new-status>` runs without `--apply`, then it validates the transition and previews changes read-only; when run with `--apply`, it enforces the frozen transition table (executing `C1 → C2` local commits on `approved` only when readiness gates pass, staging only the target artifact for `C1`, and the target artifact plus the regenerated `.sdlc/index.md` (a spec) for `C2`, never sweeping other changes and never pushing; requiring `--reason` and `--return-to` on `blocked` with `## Status history`; restoring/invalidating properly on `resume`; and recording `cancelled` in `## Status history`), updates `.sdlc/index.md` for specs, rejects invalid transitions with non-zero exit code and zero side effects, and is idempotent when invoked twice with the same target state (`changed: false`, zero duplicate commits or history entries).
- **AC-05 (`evidence` command — Git references and changed files in `execution.md`):** given a workflow folder with an approved upstream contract and local delivery commits, when `sdlc evidence <target>` runs without `--apply`, then it previews `Approved commit`, `Base commit`, delivery commits, and changed files from Git read-only; when run with `--apply`, it updates `## References` in `execution.md` preserving all prior delivery commits and `## Checks` rows (and keeping all 5 frozen sections intact), refuses invalid/out-of-root targets, and running twice with no new commits produces zero changes (`changed: false`).
- **AC-06 (`--json`, safety boundaries, and scanner hygiene across all commands):** given all five commands (`new`, `list`, `check`, `state`, `evidence`), when invoked with `--json` or with unsafe inputs (path traversal outside project root, symlink escaping project root, existing branch on `new`, a branch switch Git refuses on `new`, invalid state transition), then every command emits valid structured JSON (with `"schema_version": 1`), never writes without `--apply`, never overwrites user artifacts, never deletes any file or branch, never touches paths outside the project root, and `skills/sdlc-lite/scripts/sdlc.py` contains zero unsafe execution/network/credential patterns (`eval`, `exec`, `os.system`, `os.popen`, `shell=True`, HTTP clients, `.env`/`os.environ` harvesting).
- **AC-07 (Stage instructions replace mechanical prose & index read boundaries):** given the updated `skills/sdlc-lite/commands/`, `guidelines/`, `SKILL.md`, `README.md`, and `docs/index.html`, when inspecting every stage procedure, then mechanical steps (ID selection, folder/template scaffolding, branch creation/clean-tree check, header/`Status`/`Approved commit`/diff precondition checks, `Status` transitions including `C1 → C2`, and Git reference/changed-files collection) delegate to `sdlc` commands rather than manual prose procedures, `.sdlc/index.md` is read only in `backlog`/`spec`/`bug` triage and never in `code` or `review`, and `workflow.md` freezes `.sdlc/index.md` in the Frozen artifact contract table.
- **AC-08 (End-to-end feature walkthrough and local security gate):** given an isolated test project, when running a full test feature (`spec → code → review`) using `sdlc`, then the agent never chooses ID, branch, or state transitions by hand, and `python3 tools/skill-security-gate.py` passes locally with zero unapproved findings (before merge, only the local security gate applies; remote `skills.sh` audits are out of scope pre-merge per bug 002, and any post-publish remote alert is opened as a follow-up bug).

## Impacts and verifications

- **Risk triggers:** public contract change (CLI), security (introduces the `sdlc` CLI subcommands, flags, `--json` output, exit codes, and `.sdlc/index.md` format; adds the first executable Python script inside `skills/sdlc-lite/` subject to the local SkillSpector `2.14.0` security gate and post-publish `skills.sh` audits; enforces filesystem and Git safety boundaries).
- **Affected files, consumers, and contracts:**
  - New CLI script: `skills/sdlc-lite/scripts/sdlc.py` (Option A — stdlib-only Python).
  - Automated test suite: `tests/test_sdlc.py` (outside `skills/sdlc-lite/`, not installed with the skill).
  - Skill instructions and templates: `skills/sdlc-lite/commands/{spec,plan,bug,code,review}.md`, `skills/sdlc-lite/guidelines/{workflow,branching}.md`, `skills/sdlc-lite/templates/execution.md`, `skills/sdlc-lite/SKILL.md`.
  - Public documentation: `README.md`, `docs/index.html`.
  - Consumers: every project using SDLC Lite, plus upcoming items 008 (stateless context), 009 (per-front backlog reading `.sdlc/index.md`), 012 (extension contract for `--json`), and 013 (end-to-end measurement).
- **Applicable verification gate:**
  - `python3 -m unittest discover -s tests -v` (failure and idempotency tests for every `sdlc` command).
  - `python3 tools/skill-security-gate.py` (mandatory local SkillSpector `2.14.0` static security gate per `.sdlc/project-context.md` — sole pre-merge security gate; remote `skills.sh` audits cannot be verified pre-merge per bug 002 because the installer reflects `main` and the API has no branch parameter, and pushing is out of scope; any post-publish remote alert becomes a bug).
  - End-to-end feature walkthrough in an isolated temporary Git repository (no manual ID, branch, or state selection).
  - Manual cross-file consistency, link, and diff check across `skills/sdlc-lite/`, `README.md`, and `docs/index.html`.
- **Resolved POCs:** [POC-01-install-alert-check.md](pocs/POC-01-install-alert-check.md) — `declined` (2026-12-22): `skills.sh` audit alerts (Gen Agent Trust Hub, Socket, Snyk) cannot be verified pre-merge (per bug 002, the installer displays `main`'s audit and the API has no branch parameter, and testing remotely would require pushing) and target unsafe code/prompt patterns rather than the mere presence of a `.py` file; user chose Option A directly with scanner-safe code hygiene by construction and the local `tools/skill-security-gate.py` gate pre-merge, treating any post-publish remote alert as a follow-up bug.

## Technical decision

- **Decision (2026-12-22):** **Option A — Bundled stdlib script inside the skill (`skills/sdlc-lite/scripts/sdlc.py`)** with:
  1. **Scanner-safe code hygiene by construction and local-only pre-merge security gate:** `subprocess.run(["git", ...], shell=False)` only, zero `eval`/`exec`/`os.system`/`os.popen`/`shell=True`, zero network calls in Python, zero credential/`.env`/`os.environ` harvesting, and strict project-root containment — verified pre-merge exclusively by the local gate (`python3 tools/skill-security-gate.py`). Remote `skills.sh` audits cannot be verified before merge (bug 002: the installer shows `main`'s audit and the API has no branch parameter, and pushing is out of scope); any remote alert raised after publishing to `main` is opened and resolved as a follow-up bug (retaining Option B as fallback if needed).
  2. **Universal `--apply` dry-run safety:** all mutating commands (`new`, `list`, `state`, `evidence`) are read-only by default and write only when `--apply` is explicitly passed (`check` is always read-only), matching `tools/migrate-v1.py` and Decision 4.
  3. **Automated `C1 → C2` local commits in `sdlc state <target> approved --apply`:** after verifying readiness gates (`spec.md` has no `## Open items`; `bug.md` has `Open decisions: None`), `sdlc state` stages and commits **only** the target artifact locally as `C1` (reusing `C1` if cleanly committed), updates `Status: approved` and `Approved commit: <C1-short-sha>`, and commits **only** the target artifact locally as `C2` (never pushing, never sweeping unrelated changes).
- **Rationale and accepted tradeoffs:** Preserves single-command installation (`npx skills add paulobezerra/sdlc-lite -g`, **Agile**) and guarantees zero version skew between skill instructions and the CLI (**Efficient**), avoids unnecessary POC overhead after consulting `skills.sh` audit docs and bugs 001/002 (**Economical**, **Agile**), and eliminates manual `git commit` variation during `C1 → C2` approval (**Effective**, **Efficient**). Accepted tradeoff: before merge, only the local SkillSpector `2.14.0` gate is verified; if a remote `skills.sh` audit flags the bundled script after publishing to `main`, it will be tracked and resolved in a follow-up bug (falling back to Option B if required).

## Alternatives

Decision 1 of item 007 locks the implementation to a Python standard-library-only script, bundled inside the skill by default or packaged separately if installation testing shows an alert. Because **public contract change (CLI)** and **security** risk triggers apply, two materially different packaging and distribution options were compared.

### Option cards

#### Option A — Bundled stdlib script inside the skill (`skills/sdlc-lite/scripts/sdlc.py`)

- **Approach:** place the single-file stdlib Python script inside `skills/sdlc-lite/scripts/sdlc.py`. Stage instructions invoke it relative to the skill directory (`python3 <skill-dir>/scripts/sdlc.py <subcommand> ...`). Zero external dependencies, single-command installation (`npx skills add paulobezerra/sdlc-lite -g`).
- **Affected components:** `skills/sdlc-lite/scripts/sdlc.py`, `skills/sdlc-lite/commands/{spec,plan,bug,code,review}.md`, `skills/sdlc-lite/guidelines/{workflow,branching}.md`, `skills/sdlc-lite/templates/execution.md`, `skills/sdlc-lite/SKILL.md`, `README.md`, `docs/index.html`, `tests/test_sdlc.py`.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-01 through AC-08 via scanner-safe code hygiene and the local SkillSpector `2.14.0` gate (`python3 tools/skill-security-gate.py`); post-publish `skills.sh` remote audit risk remains conditional (⚠) until published on `main` (handled as a follow-up bug if an alert occurs).
- **Benefits:** preserves single-command installation (`npx skills add paulobezerra/sdlc-lite -g`, strong **Agile** fit); script version always matches the installed skill instructions and templates (no version skew); works identically across every project without per-repo setup.
- **Costs and risks:** first executable script inside `skills/sdlc-lite/` — must maintain strict scanner-safe patterns to pass SkillSpector `2.14.0` locally and avoid post-publish `skills.sh` alerts (Gen Agent Trust Hub, Socket, Snyk); agents resolve `<skill-dir>/scripts/sdlc.py` rather than a bare `sdlc` binary on `PATH`.
- **Constraints or conditions:** must pass `python3 tools/skill-security-gate.py` locally with zero unapproved findings before merge; any post-publish `skills.sh` alert is tracked as a follow-up bug (with Option B as fallback if needed).
- **Evidence:** `sdlc-lite-backlog-de-melhorias.md` (item 007 Decision 1), `tools/skill-security-gate.py`, `.sdlc/bugs/001-security-audit-findings/bug.md`, `.sdlc/bugs/002-skill-security-gate/bug.md`, `README.md`.

#### Option B — Separate installable CLI package outside `skills/sdlc-lite/` (`sdlc` on `PATH`)

- **Approach:** keep `skills/sdlc-lite/` 100% Markdown-only and distribute the Python stdlib CLI as a separate installable package (e.g., `cli/` with `pyproject.toml` providing an `sdlc` console entry point installed via `uv tool install` / `pipx install` / `pip install`). Stage instructions invoke `sdlc <subcommand> ...` directly.
- **Affected components:** new `cli/` package (`pyproject.toml`, `sdlc_cli/...`), `skills/sdlc-lite/commands/{spec,plan,bug,code,review}.md`, `skills/sdlc-lite/guidelines/{workflow,branching}.md`, `skills/sdlc-lite/templates/execution.md`, `skills/sdlc-lite/SKILL.md`, `README.md`, `docs/index.html`, `tests/test_sdlc.py`.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-01 through AC-08 with zero risk of `skills.sh` script alerts or SkillSpector script findings; partial fit on **Agile** (⚠) because every user must perform a second installation and upgrade step (`npx skills add ...` + CLI install) and keep both versions aligned.
- **Benefits:** zero executable code inside `skills/sdlc-lite/` (zero skill-install alerts and zero SkillSpector script findings); shorter, cleaner `sdlc <cmd>` invocation on `PATH` without resolving `<skill-dir>`.
- **Costs and risks:** adds a mandatory second installation and update step for every user (weighs against **Agile**); introduces skill-vs-CLI version skew risk; requires publishing/maintaining a second distribution channel.
- **Constraints or conditions:** per Decision 1 of item 007, chosen only if `npx skills add` / `skills.sh` audit testing shows an alert for Option A.
- **Evidence:** `sdlc-lite-backlog-de-melhorias.md` (item 007 Decision 1), `README.md`.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| Single-command install & zero version skew (Agile, Efficient) | ✓ | ⚠ |
| Zero post-publish `skills.sh` audit alert risk | ⚠ | ✓ |
| Zero unapproved local SkillSpector `2.14.0` findings (AC-08) | ⚠ | ✓ |
| Meets all 5 CLI commands, `--json`, safety & idempotency criteria (AC-01..AC-07) | ✓ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** **Option A** (nonbinding, aligned with Decision 1), enforcing scanner-safe code hygiene by construction and verifying pre-merge with `python3 tools/skill-security-gate.py`. Decisive criteria: single-command installation and zero skill/CLI version skew (**Agile**, **Efficient**); accepted tradeoff: any post-publish `skills.sh` remote alert is handled as a follow-up bug (falling back to Option B if needed).

**Decision requested:** Resolved on 2026-12-22 — **Option A** chosen, `POC-01` declined, universal `--apply` and automated `C1 → C2` in `sdlc state approved --apply` confirmed; see `## Technical decision`.
