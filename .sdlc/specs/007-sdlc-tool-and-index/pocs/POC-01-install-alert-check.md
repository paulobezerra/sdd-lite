# POC-01 — install-alert-check

**Spec:** 007-sdlc-tool-and-index · **Status:** declined · **Date:** 2026-12-22

## Question and decision driver

Does placing a minimal standard-library-only Python script (`skills/sdlc-lite/scripts/sdlc.py`) inside the `skills/sdlc-lite/` directory trigger a security/script installation alert on `skills.sh` (`npx skills add ...`, covering Gen Agent Trust Hub, Socket, and Snyk) or an unresolvable finding in pinned SkillSpector `2.14.0`?

This feeds **Option A** (bundled inside `skills/sdlc-lite/scripts/sdlc.py`) vs. **Option B** (separate CLI package outside `skills/sdlc-lite/`) in [spec.md](../spec.md).

## Cost-benefit analysis and go/no-go

- **Estimated cost:** ~15–20 minutes of user + agent time; $0 financial cost; zero production or remote side effects.
- **Value:** Low — a local-only POC branch (never pushed per `guidelines/poc.md`) cannot trigger `skills.sh` external audits (Gen Agent Trust Hub, Socket, Snyk), which only scan published GitHub branches/commits (as verified in `.sdlc/bugs/002-skill-security-gate/bug.md`). Meanwhile, local static scanning is already enforced by `python3 tools/skill-security-gate.py` (SkillSpector `2.14.0`), and consulting `skills.sh` audit documentation confirms that auditors flag specific unsafe code patterns (`eval`/`exec`/`os.system`/`shell=True`, outbound network/exfiltration, credential/`.env`/`os.environ` harvesting, approval-bypass instructions) rather than the mere presence of a stdlib Python script.
- **Cheaper alternatives:** Consult `skills.sh` security audit documentation and `.sdlc/bugs/001-security-audit-findings/bug.md` + `.sdlc/bugs/002-skill-security-gate/bug.md`, enforce scanner-safe coding constraints by construction in Option A (`skills/sdlc-lite/scripts/sdlc.py`), verify locally with `python3 tools/skill-security-gate.py`, and verify `npx skills add` on the published feature branch before merge (falling back to Option B only if `skills.sh` flags the bundled script).
- **Recommendation:** Declined — a local POC adds bureaucracy without answering the real `skills.sh` audit question.
- **User go/no-go (2026-12-22):** Declined. Proceed directly with **Option A** (`skills/sdlc-lite/scripts/sdlc.py`) enforcing scanner-safe constraints by construction, local verification via `python3 tools/skill-security-gate.py`, and pre-merge `npx skills add` / `skills.sh` audit verification on the published branch (accepting the risk of refactoring to Option B if `skills.sh` raises an alert on the bundled script).

## Context

Analysis of [spec.md](../spec.md), `.sdlc/bugs/001-security-audit-findings/bug.md`, `.sdlc/bugs/002-skill-security-gate/bug.md`, `tools/skill-security-gate.py`, `README.md`, and `skills.sh` security audit documentation established that:
1. Installation alerts on `npx skills add ...` originate from `skills.sh` security auditors (Gen Agent Trust Hub, Socket, Snyk), not from agent-specific installers.
2. `skills.sh` audits only published GitHub content; a local unpushed POC branch cannot exercise them.
3. Auditors flag unsafe script/Markdown patterns (`eval`/`exec`/`os.system`/`os.popen`/`shell=True`, network exfiltration, credential harvesting, approval bypasses), which are preventable by construction in `sdlc.py` and checked locally by `python3 tools/skill-security-gate.py`.

## Hypotheses

- **Option A — Bundled inside `skills/sdlc-lite/scripts/sdlc.py`:** a stdlib-only Python script using `subprocess.run(["git", ...], shell=False)` with zero network calls, zero `eval`/`exec`, zero credential/`os.environ` reads, and strict project-root containment passes `python3 tools/skill-security-gate.py` and `npx skills add` / `skills.sh` audits without alerts.
- **Option B — Separate package outside `skills/sdlc-lite/`:** fallback if `skills.sh` audits flag the bundled script despite clean code hygiene.

## Method

Not executed (POC declined). Verification is performed directly during delivery via `python3 tools/skill-security-gate.py` locally and `npx skills add` / `skills.sh` audit check on the published feature branch before merge.

## Measures and success criteria (fixed before running)

Not executed (POC declined).

## Budget and actual cost

- **Authorized budget:** None (declined).
- **Actual cost:** 0.

## Environment and safety

No POC branch or worktree was created.

## Execution log

_None (POC declined before execution)._

## Results

_None (POC declined before execution)._

## Learning

Checking `.sdlc/bugs/001-security-audit-findings/bug.md`, `.sdlc/bugs/002-skill-security-gate/bug.md`, and `skills.sh` security audit documentation settled the question without running a POC: alerts come from `skills.sh` (Gen Agent Trust Hub, Socket, Snyk) on published commits and target unsafe code/prompt patterns rather than the mere presence of a `.py` file.

## User decision and date

2026-12-22 — Declined `POC-01`; selected **Option A** (`skills/sdlc-lite/scripts/sdlc.py`) with scanner-safe code constraints by construction, local `tools/skill-security-gate.py` verification, and pre-merge `npx skills add` / `skills.sh` verification on the published branch (with Option B as fallback if an alert occurs).

## Consequences

- Avoids unnecessary POC overhead and proceeds directly to Plan and Code with Option A.
- Accepted risk: if `skills.sh` raises an alert on the bundled script during pre-merge branch testing, packaging and command invocations will be refactored to Option B.

## Spec impact

Resolved `## Alternatives` → `## Technical decision` (Option A), added scanner-safe implementation constraints to `## Scope` and `AC-06`/`AC-08`, updated `## Impacts and verifications`, and removed `POC-01` from `## Open items` in [spec.md](../spec.md).

## Code location and runs history

- **POC branch:** none (declined before creation)

| Run | Date | Commit | Change from previous run | Result summary |
|---|---|---|---|---|
| — | 2026-12-22 | — | declined | Declined by user after `skills.sh` docs & bug 001/002 analysis |
