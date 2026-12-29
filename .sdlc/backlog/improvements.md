# SDLC Lite improvements

## Objective

Deliver at the same level as other market players (Spec Kit, OpenSpec, Kiro) while eliminating their bureaucracy: more economical and more agile than them, with the same level of efficiency and effectiveness. A cut that drops efficiency or effectiveness below market level does not enter; a control that only adds a step without improving either one comes out.

One item at a time, in this order, in the SDLC Lite flow. The decisions listed in an item are already taken and are not reopened; what an item leaves out of scope belongs to the item it names. A choice that weighs against one of the four values is pointed out in the spec. Anything in the project that contradicts a decision or blocks an acceptance criterion becomes an open item, and the user is asked before going on.

Items 000 to 010 are delivered; their specs are in `.sdlc/specs/`.

## Items

### doc-command
- **Key:** 011
- **ID:** 011

Add the `doc` command. Depends on 006. Value: effective.

Decisions:

1. `doc <id>` or `doc <area>` describes the system as it is today.
2. Behavior by capability in `docs/specs/<capability>.md`, OpenSpec format: `### Requirement:` with SHALL/MUST and `#### Scenario:` with WHEN/THEN.
3. Decisions in `docs/decisions/`, MADR format, only for a decision that is hard to reverse.
4. No arc42.
5. Delivered specs are not updated: they are history.
6. Documentation that a change requires remains an acceptance criterion of its spec and does not depend on `doc`.

Acceptance: `doc` on a delivered spec generates the capability file without copying the spec.

### no-surplus-tests-rule
- **Key:** 012
- **ID:** 012

Rule against surplus tests. Depends on 005. Values: economical, agile.

Decisions: bring the rule of feature 006 from the `v1-autopilot` tag into the rules of `code` and `review`. A regression test for a reproducible bug stays mandatory.

Acceptance: the rule is present only in the rules of `code` and `review`.

### extension-contract
- **Key:** 013
- **ID:** 013

Contract for extensions. Depends on 007. Value: effective.

Decisions:

1. Document the tool's `--json` output with a version field.
2. Document the states, headers, and paths frozen in 004.
3. No unsupervised execution, container, model, or message channel in `sdlc-lite`.

Acceptance: a test consumer lists specs, validates one, and reads its state through JSON only, without reading Markdown.

### end-to-end-measurement
- **Key:** 014

End-to-end measurement per feature. Depends on 007. Reference for the four values.

Goal: check whether SDLC Lite is more economical and more agile than other players, with the same level of efficiency and effectiveness. It guides the next cycles and does not decide what gets in.

Decisions:

1. The same real feature, from the same starting commit, with the same agent and model, run in SDLC Lite and in OpenSpec (Spec Kit if there is time).
2. Economical: total session tokens, from request to acceptance.
3. Agile: your steps, approvals, and interactions; total time.
4. Efficient: rework and mechanical steps done by hand by the agent.
5. Effective: acceptance criteria met, review done, documentation delivered, the same demands on both.
6. Reference set by the user: the same number of steps or fewer, in 50% of the time and 50% of the tokens, with equal efficiency and effectiveness.

Acceptance: one feature measured in both flows, with the numbers of the four values recorded. Where the competitor is more economical or more agile, note the reason as a candidate for a new item; the same where it is more efficient or effective.

### archive-command
- **Key:** 015
- **ID:** 015

Add the `archive` command. Depends on 010. Values: efficient, effective. Only registered; not started.

Decisions:

1. `archive <type> <id|slug>`, for backlog, spec, bug, and change, always at the user's request.
2. It creates a tag `archive/<type>/<id|slug>` and removes the item with a commit on the current branch.
3. The tag keeps the ID reserved, validates references to the item, and allows recovering it.
4. It refuses when the item has uncommitted changes; when the item was not delivered, it asks for confirmation.
5. It is the only exception to the "never deletes" rule of 007. It does not push: it warns that the tag has to be sent.
6. Deleting without archiving stays allowed: a reference to a deleted item gives a warning, not an error.

Out of scope: everything but the `archive` command.

Acceptance: to be defined when the item is opened.

### mechanical-sdlc-files
- **Key:** 016
- **ID:** 016

Mechanical and validated `.sdlc/` files. Depends on 007. Values: efficient, effective.

Goal: predictable behavior, where no `.sdlc/` file depends on the agent or a person getting the format right.

Decisions:

1. Every file generated and read in `.sdlc/` is created mechanically by the tool from a template.
2. Every file has static validation in `sdlc check`: structure, not prose.
3. Editing any `.sdlc/` file by hand is strongly discouraged, and the documentation says so.
4. The validation of the backlog front still goes into 010.

Out of scope: to be defined when the item is opened.

Acceptance: to be defined when the item is opened. Missing today: mechanical generation of `plan.md`, `review.md`, POC, `pr.md`, `project-context.md`, `implementation.md`, and the front; validation of POC, `pr.md`, `project-context.md`, and `implementation.md`.

### when-to-use-plan
- **Key:** 017
- **ID:** 017

Criterion for using `plan`. Depends on 003. Values: agile, economical.

Problem: any dependency between tasks forces `plan`, even when running them in order is enough. That costs one more document and one more approval.

Decisions:

1. Revisits decision 5 of item 003.
2. Tasks that depend only on order stay in the spec, in execution order.
3. `plan` is used for parallel subagents, for a large delivery, or when the user asks. For a large delivery, the agent suggests it in one line and the user decides.

Out of scope: to be defined when the item is opened.

Acceptance: to be defined when the item is opened.
