# PROJECT CONTEXT — SDLC Lite

**Updated:** 2026-12-22 · **Origin:** existing project (analyzed) · **Artifact language:** English (`assumption`, following the existing documentation)

## Purpose

SDLC Lite is a globally installable agent skill for a lightweight, documented development workflow. It guides users through project initialization, feature and bug planning, implementation, and review across projects and agents. Evidence: `README.md`, `skills/sdlc-lite/SKILL.md`.

## Stack and constraints

- **Languages/runtime:** Markdown instructions and templates; a standalone HTML/CSS/JavaScript documentation page. No application runtime, package manifest, or versioned toolchain is present.
- **Infrastructure:** `docs/` is described as a GitHub Pages site deployed from `main` / `/docs`; repository hosting configuration was not verified. The README documents consumer installation with `npx skills add paulobezerra/sdlc-lite -g` (not run here).
- **Constraint:** The skill is project-agnostic; a consuming project's knowledge belongs in that project's `.sdlc/`, not in this skill. Evidence: `README.md`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/guidelines/workflow.md`.

## Structure and boundaries

- `skills/sdlc-lite/SKILL.md` routes invocations to one command file in `commands/`. Shared behavior lives in `guidelines/`; artifact shapes live in `templates/`; `agents/openai.yaml` is an agent adapter.
- `docs/index.html` is the standalone public documentation page; `README.md` explains installation, commands, and publishing.
- `.sdlc/` records this repository's own context. `tools/` holds repository-local utilities (outside `skills/sdlc-lite/`, not installed with the skill), including `tools/skill-security-gate.py`. `.githooks/pre-commit` is the repository-local pre-commit hook. No application source, database, CI, or deployment configuration is tracked.

## Commands

- **Consumer installation (documented, unverified):** `npx skills add paulobezerra/sdlc-lite -g` on the host (`README.md`).
- **Skill static security gate (mandatory in Review):** `python3 tools/skill-security-gate.py` — runs pinned NVIDIA SkillSpector `2.14.0` (`uvx --from skillspector==2.14.0 skillspector scan skills/sdlc-lite/ --no-llm --format json --output <temp>`), checks findings against the approved exceptions listed below, and exits non-zero on any unapproved finding or scanner execution failure. Review must run this gate and fail on any unapproved finding.
- **Local pre-commit hook activation:** `git config core.hooksPath .githooks` — activates `.githooks/pre-commit`, which runs `python3 tools/skill-security-gate.py` whenever staged changes touch `skills/sdlc-lite/`.
- **Updating the pinned SkillSpector version (deliberate change):** bump `SKILLSPECTOR_VERSION` in `tools/skill-security-gate.py`, run `python3 tools/skill-security-gate.py`, review any new findings (resolve them in `skills/sdlc-lite/` or record user-approved exceptions below), and update the pinned version in `.sdlc/project-context.md`.
- **Unit tests for `sdlc.py`:** `python3 -m unittest tests/test_sdlc.py` (standard library only). Run it for any change to `skills/sdlc-lite/scripts/sdlc.py`. Most tests call the tool in the same process; a few go through the command line.
- **`sdlc.py` is internal to the skill:** only agents call it, following the instructions in the skill's `.md` files; anyone who runs it by hand does so at their own risk. Changing its parameters or behavior is therefore not a public contract change (no warning for that trigger), as long as every reference to the script in the `.md` files and the documentation is updated in the same change. The one exception is the `--json` contract in [docs/specs/cli-contract.md](../docs/specs/cli-contract.md): removing, renaming, or retyping a field or value it guarantees is a public contract change and raises `schema_version`.
- **Other repository checks (lint/format/CI):** no formatter or CI workflow is defined. Documentation changes still require a manual consistency, link, and diff review.
- **Publishing (documented, unverified):** configure GitHub Pages to deploy `main` / `/docs` in repository settings (`README.md`).

## Conventions

The origin integration branch for new feature and bug branches is `origin/main` (explicitly selected by the user). Refresh it before creating task branches.

Implementation rules live in [implementation.md](implementation.md).

### Approved SkillSpector exceptions

| Finding ID | File | Rationale | Approved by | Date |
| --- | --- | --- | --- | --- |
| `AST4` | `scripts/sdlc.py` | Restricted exclusively to `scripts/sdlc.py`'s single `run_git` helper invoking `git` via `subprocess.run(["git", ...], shell=False)` with fixed argument lists; all `git` calls must stay in this single helper and any other `subprocess` usage remains barred. | Paulo | 2026-12-22 |

`tools/skill-security-gate.py` parses this section for approved exceptions matching `Finding ID` and skill-relative `File` path, requiring a non-empty `Rationale` and `Approved by` user approval. To add an exception after explicit user approval, replace `None` with a Markdown table using this exact format:

```markdown
| Finding ID | File | Rationale | Approved by | Date |
| --- | --- | --- | --- | --- |
| `RULE_ID` | `relative/path.md` | Why the finding is a false positive or accepted risk | User name | YYYY-MM-DD |
```

## Authorization limits

Do not commit, push, publish, deploy, send messages, or perform destructive operations without an explicit request. Do not add credentials or sensitive data to the repository. Evidence: `skills/sdlc-lite/guidelines/workflow.md`.

## Open questions

- Confirm English as the language for this repository's SDLC artifacts.
- Decide whether to add an automated documentation/consistency gate and a repository publishing configuration.
