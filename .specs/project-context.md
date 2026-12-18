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

Decided by the owner on 2026-12-18 (only **offline**, **cheap**, and **medium** tiers; **no `strong` or `top` models** for this Markdown/script repository):

- **Principle:** Agent support must be generic and adaptable per project (no hardcoded CLIs). Selection is driven by a routing graph balancing **task demand**, **agent capability**, **remaining quota percentage** (respecting reserves), and **financial cost** — rather than a fixed static table.
- **Repository profile:** Mostly Markdown instructions, documentation, and small scripts. Prioritize **offline (`opencode` / Ollama)** and **cheap** for all day-to-day drafting, Code, and Review; cap escalation at **medium** (for independent one-pass approval and stuck fallback); **never use `strong` or `top` models** (`GPT-6.2 Sol`, `GPT-6.3 Astra`, `Sonnet` full, `Opus 5.5`, `Gemini 4 Neon`, `Gemini 4 Carbon`).
- **Configured CLIs and nodes:**
  - `opencode` (offline Ollama model on host, `ornith-1.5:9b`; $0 cost, unlimited quota): priority #1 once `022-generic-cli-and-routing-graph` delivers generic CLI + routing graph support.
  - `agy` (reserve 15%): `gemini-4-hydrogen-low` (cheap), `gemini-4-hydrogen-medium` (medium ceiling).
  - `claude` (reserve 35%): `haiku` (cheap), `sonnet --effort low` (medium ceiling).
  - `codex` (reserve 15%): `gpt-6-luna` (cheap), `gpt-6.1-terra` (medium ceiling).
- **Transitional table in `.autopilot/autopilot.json` (until `022-generic-cli-and-routing-graph` activates `opencode` offline):**

  | Runner v1 key | Role | 1st (`agy`) | 2nd (`claude`) | 3rd (`codex`) |
  |---|---|---|---|---|
  | `cheap` (`author_row`) | Spec/Plan draft, mechanical Code | `gemini-4-hydrogen-low` | `haiku` | `gpt-6-luna` |
  | `medium` | Code tasks | `gemini-4-hydrogen-low` | `haiku` | `gpt-6-luna` |
  | `strong` | Review | `gemini-4-hydrogen-low` | `haiku` | `gpt-6-luna` |
  | `top` (ceiling) | Independent approval (1 pass) / last fallback | `gemini-4-hydrogen-medium` | `sonnet --effort low` | `gpt-6.1-terra` |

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
