# PROJECT CONTEXT — SDD Lite

**Updated:** 2026-12-18 · **Origin:** existing project (analyzed) · **Artifact language:** English (`assumption`, following the existing documentation)

## Purpose

SDD Lite is a globally installable agent skill for a lightweight, documented development workflow. It guides users through project initialization, feature and bug planning, implementation, and review across projects and agents. Evidence: `README.md`, `skills/sdd-lite/SKILL.md`.

## Stack and constraints

- **Languages/runtime:** Markdown instructions and templates; a standalone HTML/CSS/JavaScript documentation page. No application runtime, package manifest, or versioned toolchain is present.
- **Infrastructure:** `docs/` is described as a GitHub Pages site deployed from `main` / `/docs`; repository hosting configuration was not verified. The README documents consumer installation with `npx skills add paulobezerra/sdd-lite -g` (not run here).
- **Constraint:** The skill is project-agnostic; a consuming project's knowledge belongs in that project's `.specs/`, not in this skill. Evidence: `README.md`, `skills/sdd-lite/SKILL.md`, `skills/sdd-lite/guidelines/workflow.md`.

## Structure and boundaries

- `skills/sdd-lite/SKILL.md` routes invocations to one command file in `commands/`. Shared behavior lives in `guidelines/`; artifact shapes live in `templates/`; `agents/openai.yaml` is an agent adapter.
- `docs/index.html` is the standalone public documentation page; `README.md` explains installation, commands, and publishing.
- `.specs/` records this repository's own context. No application source, database, tests, CI, or deployment configuration is tracked.

## Commands

- **Consumer installation (documented, unverified):** `npx skills add paulobezerra/sdd-lite -g` on the host (`README.md`).
- **Full quality gate:** `python3 .autopilot/check.py` (links resolve; every command is documented in `SKILL.md`, `README.md`, and `docs/index.html`). It does not judge content: documentation changes also require a manual consistency and diff review.
- **Repository run/focused test/lint/format/static analysis:** no project command is defined; there is no CI.
- **Publishing (documented, unverified):** configure GitHub Pages to deploy `main` / `/docs` in repository settings (`README.md`).

## Optional SDD artifacts

- **Project backlog:** enabled
- **Backlog path:** `.specs/backlog.md`
- **Feature PR drafts:** enabled
- **Autopilot delivery:** defined under `## Definition of Done` below (`release/v2.0`, pushed to `origin`, no PR or merge to `main`)

## Definition of Done

Decided by the owner on 2026-12-18 for the current release (replacing PR-to-`main` delivery):

- **Done means:** Every `ready` spec is implemented, independently reviewed, passes the quality gate, is merged into `release/v2.0`, and `release/v2.0` is pushed to `origin` — with no PR to `main` and no merge into `main`.
- **Pace:** `per-feature` — merge each reviewed spec into `release/v2.0` and push `release/v2.0` to `origin` before starting the next spec.
- **Steps:** (1) Verify the quality gate passes on the reviewed spec branch; (2) create local `release/v2.0` from freshly fetched `origin/main` if it does not yet exist, then merge the reviewed spec branch into `release/v2.0`; (3) push `release/v2.0` to `origin` (`git push origin release/v2.0`).
- **Proof:** `python3 .autopilot/check.py` exits 0 on `release/v2.0`, and `git ls-remote origin refs/heads/release/v2.0` matches local `release/v2.0` HEAD containing the merged spec commit.
- **On failure:** Stop the run immediately; leave `release/v2.0` at the last verified commit (never force-push, never touch `main`), and report the failure to the owner.
- **Access:** Host Git credentials / SSH key for `origin` (host-only; never mounted into or exposed inside the agent container).
- **Autopilot may do alone:** Create and update `release/v2.0` from `origin/main`, merge reviewed spec branches into `release/v2.0`, and push `release/v2.0` to `origin`. Never push to `main`, never force-push, and never open a PR to `main`.

## Agent routing policy

Decided by the owner on 2026-12-18 (offline `opencode` #1 for Code; `sonnet` fast-equivalent for Spec/Plan/Review; `sonnet` medium-equivalent for independent Approval; zero expensive top-tier models):

- **Principle:** Agent support must be generic and adaptable per project (no hardcoded CLIs). Selection balances **task demand**, **agent capability**, **remaining quota percentage** (respecting reserves and 5-hour window pacing), and **financial cost**.
- **5-hour window quota protection:** Code runs **task by task** (never draining a single cloud CLI across dozens of tasks in one session). Cloud CLIs rotate dynamically toward the CLI with the largest free margin above its reserve and enforce a rolling hourly consumption cap (`max_quota_per_hour: 12%` → max ~60% over 5h, plus in-session reserve checks every 60s) so no CLI is ever drained to 0% in 1 hour. Never use expensive top-tier models (`GPT-6.3 Astra`, `Opus 5.5`, `Gemini 4 Carbon`).
- **Configured CLIs and nodes:**
  - `opencode` (offline Ollama on host, `ornith-1.5:9b`; $0 cost, unlimited quota, exempt from pacing): **priority #1 for Code**.
  - `agy` (reserve 15%): `gemini-4-hydrogen-low` (Code fallback), `gemini-4-hydrogen-medium` (Spec/Plan/Review), `gemini-4-neon-medium` (Approver).
  - `claude` (reserve 35%): `haiku` (Code fallback), `sonnet --effort low` (Spec/Plan/Review), `sonnet` (Approver).
  - `codex` (reserve 15%): `gpt-6-luna` (Code fallback), `gpt-6.1-terra` (Spec/Plan/Review), `gpt-6.2-sol` (Approver).
- **Active routing table in `.autopilot/autopilot.json`:**

  | Role / Runner key | Capability level | 1st (priority) | Cloud rotation (largest free margin above reserve, <=12%/h) |
  |---|---|---|---|
  | **Code** (`cheap` / `medium`, task-by-task) | Offline / Cheap | `opencode` (`ollama/ornith-1.5:9b`, $0) | `agy` (`gemini-4-hydrogen-low`), `claude` (`haiku`), `codex` (`gpt-6-luna`) |
  | **Spec, Plan & Review** (`strong` / `author_row`) | `sonnet` fast / low-effort equivalent | — (cloud balanced) | `agy` (`gemini-4-hydrogen-medium`), `claude` (`sonnet --effort low`), `codex` (`gpt-6.1-terra`) |
  | **Approver** (`top`, ceiling) | `sonnet` medium equivalent | — (cloud balanced) | `agy` (`gemini-4-neon-medium`), `claude` (`sonnet`), `codex` (`gpt-6.2-sol`) |

## Conventions

The origin integration branch for new feature and bug branches is `origin/main` (explicitly selected by the user). Refresh it before creating task branches.

Implementation rules live in [implementation.md](implementation.md).

## Authorization limits

Do not commit, push, publish, deploy, send messages, or perform destructive operations without an explicit request. Do not add credentials or sensitive data to the repository. Evidence: `skills/sdd-lite/guidelines/workflow.md`.

## Current state and known risks

- The seven command procedures, four shared guidelines, and eight artifact templates are present; the README and one-page site describe the workflow. Feature workflows use five files (`feature.md`, `spec.md`, `plan.md`, `execution.md`, `review.md`); bug workflows use three (`bug.md`, `execution.md`, `review.md`).
- The quality gate checks only links and command coverage; no CI runs it.
- The README's GitHub Pages publishing instructions describe a manual setup; its live configuration was not verified.

## Open questions

- Confirm English as the language for this repository's SDD artifacts.
- Decide whether to add CI and a repository publishing configuration.
