# SPEC — Stateless project context

**ID:** 008-stateless-project-context · **Status:** approved · **Date:** 2026-12-22
**Branch:** `feature/008-stateless-project-context`
**Approved commit:** 495e253

## Origin

[Item 008 — Contexto do projeto sem estado](../../../sdlc-lite-backlog-de-melhorias.md) from `sdlc-lite-backlog-de-melhorias.md`. Decision 2 of the item ("`init` only fills what AGENTS.md and CLAUDE.md do not cover") was **overridden by the user** on 2026-12-22: `init` keeps filling both templates in full. Replaced by decision 4 below.

## Need

`project-context.md` and `implementation.md` are meant to hold only what is stable in a project (stack, architecture, validation gate, implementation conventions). Today the template and `init` also ask for a "Current state and known risks" section, so the agent writes progress into them, and `init` is suggested again after each feature. Progress belongs in specs and the generated index (and, later, the backlog and docs). Separately, other commands tolerate missing project files ("suggest `init`", "warn and proceed if the user insists"), so work can start in a project with no agreed local rules.

Desired outcome: both files describe only stable facts; `init` is the mandatory first command and the only one that runs without them.

## Scope

- **Included:**
  1. Remove the "Current state and known risks" section from the `project-context.md` template, the matching step 5 of `init` analysis mode, and the same section in this repository's `.sdlc/project-context.md`.
  2. Remove every instruction that writes progress into the two files or suggests `init` outside a stack, architecture, validation-gate or convention change.
  3. `sdlc new` and `sdlc check` refuse (non-zero exit, clear message naming `init`, no writes) when `.sdlc/project-context.md` or `.sdlc/implementation.md` is missing. Since `spec`, `bug`, `plan`, `code`, and `review` all call one of them first, `init` becomes the only command that runs without the files. The stage instructions drop their prose existence checks and just say to stop and run `init` if the tool refuses.
  4. `init` keeps filling both templates in full (not limited by `AGENTS.md`/`CLAUDE.md`); it still references an existing agent-rules file instead of copying it.
  5. README, docs page, and `CHANGELOG.md` aligned with the above.
- **Out of scope:** changing the templates other than removing the state section; new `sdlc` subcommands, flags, or JSON fields (only a new refusal inside `new` and `check`); the backlog command (009); the `doc` command (010).
- **Constraints and baseline:** `init` still resolves the backlog and PR-draft preferences saved in `project-context.md` (configuration, not progress). `Open questions` stays in both templates (unresolved facts about stack or conventions, not progress). Changes to `skills/sdlc-lite/` must pass `python3 tools/skill-security-gate.py`. `sdlc new` already refuses without `project-context.md`; this extends that refusal to `implementation.md` and to `check`. `sdlc.py` keeps its single `run_git` helper and adds no other subprocess use.

## Acceptance criteria

- **AC-01:** given a project without `.sdlc/project-context.md` or without `.sdlc/implementation.md`, when `sdlc new` or `sdlc check` runs (text or `--json`), then it exits non-zero with a message that names the missing file and says to run `init`, and writes nothing; running it twice gives the same result. With both files present, behavior is unchanged. Consequently `spec`, `bug`, `plan`, `code`, and `review` stop at their first tool call.
- **AC-02:** given the same project, when the user runs `init`, then it runs normally (interview or analysis mode) and creates both files from the full templates.
- **AC-03:** given the `project-context.md` template and `init` instructions, when read, then no section or step records current state, features delivered, or progress; this repository's `.sdlc/project-context.md` has no such section.
- **AC-04:** given the instructions, README, and docs page, when searched, then no text writes progress into the two files, and none suggests `init` or tolerates missing project files ("warn and proceed", "if the user insists") except in `init` itself and in the refusal of AC-01.
- **AC-05:** given a test project with `init` already run, when a test feature goes through `spec → code → review`, then neither file is edited and `init` is never suggested.

## Impacts and verifications

- **Risk triggers:** none
- **Affected files, consumers, and contracts:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`, `skills/sdlc-lite/SKILL.md`, `commands/{init,spec,plan,bug,code,review}.md`, `guidelines/workflow.md`, `templates/project-context.md`, `.sdlc/project-context.md`, `README.md`, `docs/index.html`, `CHANGELOG.md`. No artifact format, state name, header, path, subcommand, flag, or JSON field changes; the only CLI change is one more precondition error. That is why the risk-trigger line below says none, even though the CLI is a public surface: no consumer that works today with both files present is affected.
- **Applicable verification gate:** `python3 -m unittest tests/test_sdlc.py` (all existing tests plus the new ones); `python3 tools/skill-security-gate.py`; text search for leftover state/suggestion wording (`Current state`, `suggest .*init`, `insist`); link and consistency review of the diff.
- **Behavior check for AC-05:** run on a throwaway project outside this repository, recorded in `execution.md`.

## Technical decision

- **Decision (2026-12-22):** the "`init` first" gate is a precondition inside `sdlc new` and `sdlc check`, through one shared helper that checks both files and raises the refusal. It is not waivable by the general "user insists" exception: it costs one command and protects every later stage. Command files only say to stop and run `init` when the tool refuses.
- **Rationale and accepted tradeoffs:** checking that two files exist is a mechanical step, so by the efficient value and the 007 precedent it belongs in the tool, not in prose repeated in five command files. Accepted tradeoff: a small code and test addition to `sdlc.py`, and the gate only holds for commands that call `new` or `check`, which is all five.

## Tasks

- **T008-01 — Remove state from the context template, `init`, and this repository's context; update this repository's validation gate.**
  - **Criteria:** AC-03, AC-04
  - **Write paths:** `skills/sdlc-lite/templates/project-context.md`, `skills/sdlc-lite/commands/init.md`, `.sdlc/project-context.md`, `.sdlc/implementation.md`
  - **Acceptance:** given the template, `init` analysis steps, and this repository's context, when read, then no "Current state and known risks" section or step exists, `init` still fills both templates in full, and `init` suggests nothing outside a stack, architecture, gate, or convention change; this repository's `.sdlc/project-context.md` lists `python3 -m unittest tests/test_sdlc.py` (created by 007) in its validation gate and no longer says that no test runner exists (same fix in `.sdlc/implementation.md`, line on test runners).
  - **Test:** `grep -rni "current state" skills .sdlc/project-context.md` returns nothing; `grep -rniE "no (general )?test runner" .sdlc/*.md` returns nothing.
  - **Gate:** `python3 tools/skill-security-gate.py`
- **T008-02 — Make `sdlc new` and `sdlc check` refuse without both project files.**
  - **Criteria:** AC-01
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`
  - **Acceptance:** given a project missing either file, when `sdlc new` or `sdlc check` runs, then it exits non-zero naming the missing file and `init`, creates no branch, folder, or index change, and repeats identically; given both files, existing behavior is unchanged.
  - **Test:** new tests for each file missing, for `new` and `check`, text and `--json`, with a repeat run and a no-writes assertion; the existing fixture helper creates `implementation.md` so current tests keep passing. The new tests fail before the change.
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`; `python3 tools/skill-security-gate.py`
- **T008-03 — Point the commands at the tool refusal and drop the "proceed if insisted" wording.**
  - **Criteria:** AC-01, AC-04
  - **Write paths:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/commands/{spec,plan,bug,code,review}.md`
  - **Acceptance:** given the instructions, when read, then `spec`, `bug`, `plan`, `code`, and `review` say only to stop and run `init` if `sdlc` refuses for missing project files; `init` has no such precondition; no "suggest `init`" or "warn and proceed if the user insists" wording remains.
  - **Test:** `grep -rniE "suggest .*init|proceed with a warning|if the user insists" skills` finds no leftover about project files.
  - **Gate:** `python3 tools/skill-security-gate.py`
- **T008-04 — Align README, docs page, and changelog; verify end to end.**
  - **Criteria:** AC-04, AC-05
  - **Write paths:** `README.md`, `docs/index.html`, `CHANGELOG.md`
  - **Acceptance:** given README and docs, when read, then they say the two files hold only stable project knowledge, `init` must run first, and the FAQ "Do I have to run init?" answers yes; `CHANGELOG.md` records the change. A throwaway project with `init` run goes `spec → code → review` without touching the two files or suggesting `init`.
  - **Test:** throwaway-project run recorded in `execution.md`; text search of README and docs for the old wording.
  - **Gate:** `python3 tools/skill-security-gate.py`
