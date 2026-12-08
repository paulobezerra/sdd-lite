# FEATURE — Optional project backlog and pull request draft

**ID:** 004-optional-backlog-and-pr · **Status:** approved · **Date:** 2026-12-08

**Branch:** `feature/004-optional-backlog-and-pr`

## Business need

Teams using SDD Lite may want a shared queue of future features, a ready-to-copy pull request title and description, or both. Today teams maintain these files themselves. Each project owner needs to choose which documents suit the team and have that choice carry across sessions.

## Desired outcome

`init` resolves the backlog and PR draft preferences independently. For each artifact, it honors any saved preference, including an explicit “no”. When the preference is missing and either `.specs/implementation.md` or `.specs/project-context.md` references an existing file serving that purpose, `init` recognizes its use and records the preference as enabled.

For each preference still unresolved, `init` asks the corresponding yes/no question:

1. Do you want a project backlog?
2. Do you want a file with the title and description for each feature PR?

SDD Lite saves each answer in the consuming project. Subsequent runs and later commands reuse both detected and explicitly chosen preferences.

## Boundaries and context

- The backlog lives at `.specs/backlog.md`. An entry has an identifier, status, need and intended outcome so a user can start a feature by referring to its entry. Feature approval continues to use the status in `feature.md`.
- The PR draft lives at `.specs/features/NNN-name/pr.md`. Its title and description summarize the delivered changes, checks actually run, and outstanding review or merge considerations when applicable.
- Existing projects can make the same choices on their next `init`. Refreshing project context preserves recorded preferences and user-authored content.
- External issue tracking, opening or publishing pull requests, and importing another project's backlog are outside this feature.

## Success signals

- When only one artifact has a documented reference to an existing file and neither preference is saved, the user is asked only about the other artifact. When both are documented and present, initialization completes without either question.
- When a reference points to a missing file and the preference is unknown, the user gets the corresponding question.
- For every combination of the two answers, users receive only the documents they enabled. A user who declines both can complete the existing workflow without either file.
- A contributor starting a fresh session can rerun `init` and work on another feature without being asked to repeat either decision.
- With the backlog enabled, a contributor can locate a pending item by ID and use its recorded need to start the corresponding feature without retyping it.
- With PR drafts enabled, a contributor preparing a feature PR can copy its title and description from that feature's folder and identify any outstanding checks.

## Template references

The examples below are in Brazilian Portuguese. Use their structure as a reference and write both SDD Lite templates in English. When filling a template, use the consuming project's configured artifact language.

- The [Let’s Bio backlog](references/backlog.md) illustrates an intake queue with an ID and status per item, followed by the need, desired outcome, scope and success signals.
- The [Let’s Bio feature 010 PR draft](references/pr.md) illustrates a copyable PR title followed by a change summary, pre-merge decisions, verification results and post-merge checks.

## Product questions

- Should the PR draft preference also cover the short bug workflow? The supplied example and the proposed scope cover feature PRs.
