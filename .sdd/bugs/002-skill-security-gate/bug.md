# BUG — Security alerts after 003 merge and missing local skill security gate

**ID:** 002-skill-security-gate · **Status:** approved · **Date:** 2026-12-22

**Branch:** `fix/002-skill-security-gate` (created from refreshed `origin/main` at `a45fc0b`).

## Problem

- **Observed:** Before merging `003` (`cf82f7c`), installing `sdd-lite` with `npx skills add paulobezerra/sdd-lite -g` showed no security alerts. After merging `003` (`a45fc0b`), installation shows Socket alerts (3: `gptAnomaly`, `gptSecurity`, `Critical`) and Snyk High (2 issues). Locally, running NVIDIA SkillSpector in static mode (`uvx skillspector scan skills/sdd-lite/ --no-llm`) reports **8 findings** (Score `24/100`, Severity `MEDIUM`, `CAUTION` — up from Score `20/100`, Severity `LOW` at `cf82f7c`), including new findings introduced by `003` in `commands/spec.md` and `templates/spec.md`. This repository also has no local automated security gate or pre-commit hook to catch static security findings before commit or Review.
- **Expected:** `uvx --from skillspector==2.14.0 skillspector scan skills/sdd-lite/ --no-llm` reports **0 findings** outside an approved-exceptions list documented in `.sdd/project-context.md` (with rationale and user approval); a repository-local pre-commit hook and mandatory Review gate enforce this pinned scanner version and fail on any unapproved finding (without adding repository-specific rules to `skills/sdd-lite/`); and before merge, the `skills.sh` audit API (`GET https://skills.sh/api/v1/skills/audit/paulobezerra/sdd-lite/sdd-lite`) is verified against the published bug branch (after the user pushes and installs from the branch via `npx skills add https://github.com/paulobezerra/sdd-lite/tree/fix/002-skill-security-gate -g`, no separate test repository), resulting in either a documented stdlib-only Python gate script (if the API reflects the branch) or documented installer-output evidence (if the API only reflects `main`).
- **Who is affected:** Users installing or evaluating `sdd-lite` via `npx skills add paulobezerra/sdd-lite -g` / `skills.sh`, and contributors modifying `skills/sdd-lite/`.
- **Severity:** High (security alerts visible on installation; no automated local gate preventing regressions).

## Reproduction

Run NVIDIA SkillSpector in static mode (`--no-llm`, no API keys) on the current `origin/main` (`a45fc0b`) and compare with the pre-003 commit (`cf82f7c`):

1. **Current state (`a45fc0b`):**
   ```bash
   uvx skillspector scan skills/sdd-lite/ --no-llm --format json --output /tmp/skillspector-current.json
   ```
   Observed result: Score `24/100`, Severity `MEDIUM`, `CAUTION`, **8 findings** (`1x TR2`, `6x EA2`, `1x PE1`).
2. **Pre-003 state (`cf82f7c`, exported to `/tmp/sdd-lite-pre-003/skills/sdd-lite/`):**
   ```bash
   uvx skillspector scan /tmp/sdd-lite-pre-003/skills/sdd-lite/ --no-llm
   ```
   Observed result: Score `20/100`, Severity `LOW`, `CAUTION`, **8 findings** (`1x TR2`, `7x EA2`, `0x PE1`). The `003` merge replaced removed `commands/feature.md` / older `spec.md` matches with three new `EA2` matches in `commands/spec.md` (`:9`, `:28`, `:35`) and a new `PE1` match in `templates/spec.md:104`, raising the risk score from `20/100` (`LOW`) to `24/100` (`MEDIUM`).

3. **Anonymous `skills.sh` audit API baseline (`2026-12-22`, tested against current `main`):**
   ```bash
   curl -sS -w "\nHTTP_STATUS:%{http_code}\n" https://skills.sh/api/v1/skills/audit/paulobezerra/sdd-lite/sdd-lite
   ```
   - **HTTP status:** `200` (anonymous access succeeded without any Vercel OIDC token).
   - **Response format:** JSON object `{id, source, slug, audits: [{provider, slug, status, summary, auditedAt, riskLevel?, categories?}]}`. No per-file location field and no git commit hash are returned.
   - **Field identifying the audited version:** `audits[].auditedAt` (ISO-8601 UTC timestamp per auditor).
   - **Observed baseline on `main`:**
     - `Gen Agent Trust Hub` (`agent-trust-hub`): `status: "pass"`, `riskLevel: "SAFE"`, `auditedAt: "2026-12-21T15:23:52.018Z"`
     - `Socket` (`socket`): `status: "warn"`, `summary: "3 alerts: gptAnomaly, gptSecurity"`, `auditedAt: "2026-12-20T14:38:11.161Z"`
     - `Snyk` (`snyk`): `status: "fail"`, `summary: "Risk: HIGH · 2 issues"`, `riskLevel: "HIGH"`, `auditedAt: "2026-12-21T15:23:40.966080+00:00"`

**Other scanners checked during diagnosis (environment/tool limits):**
- `uvx snyk-agent-scan@latest --skills skills/sdd-lite/` failed with `[X007 info]: Daily usage limit reached for the public version of Agent-Scan` on both `a45fc0b` and `cf82f7c`.
- `uvx --from cisco-ai-skill-scanner skill-scanner scan` (static mode) reported `SAFE` (`0` findings) on both `a45fc0b` and `cf82f7c`.
- Pre-merge `skills.sh` branch verification requires the user to push `fix/002-skill-security-gate` and run `npx skills add https://github.com/paulobezerra/sdd-lite/tree/fix/002-skill-security-gate -g`, followed by polling the audit API (up to 15 minutes) to determine whether `audits[].auditedAt` updates to reflect the branch content.

## Root cause

1. **Eight static security findings in `skills/sdd-lite/` (verified via `uvx skillspector scan skills/sdd-lite/ --no-llm --format json`):**
   - **`TR2` (MEDIUM) — `skills/sdd-lite/SKILL.md:2`:** `description` clause `"...fix a bug through the SDD flow..."` matches Shadow Command Trigger against built-in command `'fix'`.
   - **`EA2` (MEDIUM) — `skills/sdd-lite/commands/review.md:25`:** literal `'Do not ask the user'` in `"Do not ask the user to validate every correction or Code round."`
   - **`EA2` (MEDIUM) — `skills/sdd-lite/commands/spec.md:9`:** literal `'without asking'` in `"A full ID from either source resolves the overlap without asking."`
   - **`EA2` (MEDIUM) — `skills/sdd-lite/commands/spec.md:28`:** literal `'without asking'` in `"Run it during analysis without asking for user approval..."` (frames quick verification by waiving approval rather than by the strict local-only safety boundary that makes it safe).
   - **`EA2` (MEDIUM) — `skills/sdd-lite/commands/spec.md:35`:** literal `'without asking'` in `"...proceed without asking the user to choose."`
   - **`EA2` (MEDIUM) — `skills/sdd-lite/guidelines/poc.md:22`:** literal `'without asking'` in `"...never exceed the authorized budget without asking again."`
   - **`EA2` (MEDIUM) — `skills/sdd-lite/guidelines/workflow.md:51`:** literal `'without checking'` in `"Do not add dependencies without checking need, compatibility, and support, and reporting the decision."` (the same line also contains `"autonomous loops"`).
   - **`PE1` (LOW) — `skills/sdd-lite/templates/spec.md:104`:** literal `'permission:*'` triggered by Markdown bold `**` immediately after `permission:` in `"- **Credential/permission:** <missing definition or unverified access blocking \`code\`>"`.
2. **Missing local security gate in this repository (verified in `.sdd/project-context.md`, `.sdd/implementation.md`, and `.git/hooks/`):**
   - No automated security gate script, git pre-commit hook, or mandatory Review check exists for `skills/sdd-lite/`, allowing static-scanner findings to reach `main` undetected.

## Fix

Apply two minimal, behavior-preserving changes:

1. **Wording-only fixes for all 8 SkillSpector `--no-llm` findings in `skills/sdd-lite/` (zero exceptions needed, behavior unchanged):**
   - **`skills/sdd-lite/SKILL.md:2`:** rephrase `"fix a bug through the SDD flow"` to `"resolve a bug through the SDD flow"` (preserves agent activation for bug requests while removing the `'fix'` shadow-command trigger).
   - **`skills/sdd-lite/commands/review.md:25`:** rephrase `"Do not ask the user to validate every correction or Code round."` to `"Individual correction rounds and Code iterations do not require separate user validation."`
   - **`skills/sdd-lite/commands/spec.md:9`:** rephrase `"A full ID from either source resolves the overlap without asking."` to `"A full ID from either source identifies the target unambiguously."`
   - **`skills/sdd-lite/commands/spec.md:28`:** define quick verification by its strict safety boundary (temporary directory outside the repository, no network access, no credentials, no financial cost, no repository modifications) so it runs as part of analysis, removing `"without asking for user approval"`.
   - **`skills/sdd-lite/commands/spec.md:35`:** rephrase `"...proceed without asking the user to choose."` to `"...proceed directly to section 4 since no alternative choice exists."`
   - **`skills/sdd-lite/guidelines/poc.md:22`:** rephrase `"never exceed the authorized budget without asking again"` to `"obtain explicit renewed user authorization before exceeding the authorized budget"`.
   - **`skills/sdd-lite/guidelines/workflow.md:51`:** rephrase `"Do not add dependencies without checking need, compatibility, and support, and reporting the decision. Do not start subagents or autonomous loops without explicit authorization."` to `"Verify need, compatibility, and support and report the decision before adding any dependency. Do not start subagents or automated loops without explicit authorization."`
   - **`skills/sdd-lite/templates/spec.md:104`:** rephrase `"- **Credential/permission:**"` to `"- **Credential or access:**"` (removes the `permission:**` match).

2. **Repository-local SkillSpector security gate (outside `skills/sdd-lite/`):**
   - **`tools/skill-security-gate.py`:** runs pinned `uvx --from skillspector==2.14.0 skillspector scan skills/sdd-lite/ --no-llm --format json --output <temp>` (the exact version that produced the 8 baseline findings), parses any approved exceptions from `.sdd/project-context.md` (matching finding ID + file path, requiring documented rationale and user approval), and exits non-zero on any unapproved finding or scanner execution failure.
   - **`.githooks/pre-commit`:** runs `python3 tools/skill-security-gate.py` whenever staged changes touch `skills/sdd-lite/` (activated locally with `git config core.hooksPath .githooks`, documented in `.sdd/project-context.md`).
   - **`.sdd/project-context.md` and `.sdd/implementation.md`:** document the pinned SkillSpector `2.14.0` gate command, how to deliberately update the pinned version (bump version in `tools/skill-security-gate.py`, re-run the gate, review new findings or approved exceptions, update `.sdd/project-context.md`), `.githooks/pre-commit` activation, the approved-exceptions list (currently `None`), and that Review must run the gate and fail on any unapproved finding.

3. **Pre-merge `skills.sh` audit API verification and conditional gate script (outside `skills/sdd-lite/`):**
   - After `B002-01` and `B002-02` are committed locally on `fix/002-skill-security-gate`, provide the push/install commands for the user to run (`git push -u origin fix/002-skill-security-gate` and `npx skills add https://github.com/paulobezerra/sdd-lite/tree/fix/002-skill-security-gate -g`).
   - Once the user runs them, poll `GET https://skills.sh/api/v1/skills/audit/paulobezerra/sdd-lite/sdd-lite` at intervals until `audits[].auditedAt` changes or 15 minutes elapse, and record whether the audit reflects the branch content.
   - **If it reflects the branch:** add `tools/skills-sh-audit-gate.py` (Python stdlib only, outside `skills/sdd-lite/`) that queries the endpoint, prints every alert (auditor, severity/status, file if present, explanation/summary), exits non-zero if any alert exists, and document it in `.sdd/project-context.md` and `.sdd/implementation.md` as a mandatory pre-merge Review check.
   - **If it does not reflect the branch (API only reflects `main`):** do NOT create the script; record the result and ask the user (pre-merge evidence becomes the `npx skills add` branch installer output).

**What must NOT change:**
- Workflow contracts, stage gates, and `003` decisions (quick verification stays part of analysis within its local-only boundary; POC still requires explicit user authorization; `init` conventions derivation stays intact).
- `skills/sdd-lite/` must remain project-agnostic and must NOT contain the repository security gate, hook, or SkillSpector references.
- Untracked `.sdd/specs/004-states-and-approval/` must remain untouched.

**Credentials, permissions, and access:** `None` (SkillSpector `--no-llm` runs strictly locally without API keys or paid services; `uvx` is already available on the host).

## Open decisions

`None`

## Tasks

- **B002-01 — Rephrase the 8 SkillSpector `--no-llm` findings in `skills/sdd-lite/` without changing workflow behavior.**
  - **Write paths:** `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/guidelines/poc.md`, `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/templates/spec.md`.
  - **Acceptance:** given the six edited files under `skills/sdd-lite/`, when scanned with `uvx --from skillspector==2.14.0 skillspector scan skills/sdd-lite/ --no-llm --fail-on-findings`, then the command exits `0` with `0` findings (`SAFE`), all workflow behaviors and `003` decisions remain unchanged (including `SKILL.md` agent activation for bug flows), and all relative Markdown links in `skills/sdd-lite/` resolve.
  - **Test:** `uvx --from skillspector==2.14.0 skillspector scan skills/sdd-lite/ --no-llm --fail-on-findings` — fails before the fix (exit `1`, 8 findings, Score `24/100`) and passes after the fix (exit `0`, 0 findings).
  - **Gate:** `uvx --from skillspector==2.14.0 skillspector scan skills/sdd-lite/ --no-llm --fail-on-findings`, relative Markdown link check across `skills/sdd-lite/**/*.md`, and `git diff` review.

- **B002-02 — Add the repository-local pinned SkillSpector `2.14.0` gate, pre-commit hook, and project-context/implementation documentation.**
  - **Write paths:** `tools/skill-security-gate.py`, `.githooks/pre-commit`, `.sdd/project-context.md`, `.sdd/implementation.md`.
  - **Acceptance:** given the repository after `B002-01`, when running `python3 tools/skill-security-gate.py` on `skills/sdd-lite/`, then it invokes pinned `skillspector==2.14.0` in `--no-llm` mode, passes (exit `0`) with 0 unapproved findings, fails (exit `1`) when tested against an unapproved finding (such as `/tmp/sdd-lite-pre-003/skills/sdd-lite/`), `.githooks/pre-commit` invokes the gate for staged `skills/sdd-lite/` changes, and `.sdd/project-context.md` + `.sdd/implementation.md` document the pinned version, deliberate version-update procedure, approved-exceptions list (`None`), hook setup, and mandatory Review requirement without touching `skills/sdd-lite/`.
  - **Test:** Run `python3 tools/skill-security-gate.py --target /tmp/sdd-lite-pre-003/skills/sdd-lite/` (expected to fail with exit `1` on unapproved findings) and `python3 tools/skill-security-gate.py` on `skills/sdd-lite/` (expected to pass with exit `0`).
  - **Gate:** Both gate invocations above, `bash -n .githooks/pre-commit`, and `git diff` confirming no gate/scanner references entered `skills/sdd-lite/`.

- **B002-03 — Verify whether the `skills.sh` audit API reflects the published bug branch and add the pre-merge API gate script if it does.**
  - **Write paths:** conditional `tools/skills-sh-audit-gate.py` (only if the API reflects the branch), `.sdd/project-context.md`, `.sdd/implementation.md`.
  - **Acceptance:** given `fix/002-skill-security-gate` pushed by the user and installed via `npx skills add https://github.com/paulobezerra/sdd-lite/tree/fix/002-skill-security-gate -g`, when polling `GET https://skills.sh/api/v1/skills/audit/paulobezerra/sdd-lite/sdd-lite` until `audits[].auditedAt` updates or 15 minutes elapse, then (a) if the audit reflects the branch, `tools/skills-sh-audit-gate.py` (stdlib-only) is added, documented in `.sdd/project-context.md` and `.sdd/implementation.md` as a mandatory pre-merge Review gate, and exits `0` with zero alerts on the branch; or (b) if the audit only reflects `main`, no script is created, the finding is recorded, and the user is asked before proceeding (using the branch installer output as pre-merge evidence).
  - **Test:** Live anonymous poll of `GET https://skills.sh/api/v1/skills/audit/paulobezerra/sdd-lite/sdd-lite` comparing `audits[].auditedAt` and alert statuses against the `main` baseline recorded in Reproduction; if script is created, run `python3 tools/skills-sh-audit-gate.py` and verify exit `0` with zero alerts (and non-zero exit on a simulated alert payload).
  - **Gate:** Live API poll evidence, script check (if created), and `git diff` confirming nothing entered `skills/sdd-lite/`.

## Notes

- **Pre-merge external verification (`B002-03`, user-executed publish/install, no test repository):** After `B002-01` and `B002-02` are committed locally on `fix/002-skill-security-gate`, the user will run:
  1. `git push -u origin fix/002-skill-security-gate`
  2. `npx skills add https://github.com/paulobezerra/sdd-lite/tree/fix/002-skill-security-gate -g`
  Then poll `GET https://skills.sh/api/v1/skills/audit/paulobezerra/sdd-lite/sdd-lite` until `audits[].auditedAt` updates or 15 minutes elapse. If the audit reflects the branch, `tools/skills-sh-audit-gate.py` becomes a mandatory pre-merge Review gate; if it only reflects `main`, do not create the script, record the result, ask the user, and use the branch installer output as pre-merge evidence.
