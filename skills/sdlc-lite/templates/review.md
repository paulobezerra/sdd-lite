# REVIEW — <feature name>

**Source:** <feature: [spec.md](spec.md) or [spec.md](spec.md) · [plan.md](plan.md) | bug: [bug.md](bug.md)> · **Date:** YYYY-MM-DD · **Status:** open | corrections pending | complete · **Result:** pass | changes_requested | blocked · **Self-review:** yes | no | unknown
**Verdict:** <one-line consolidated rollup of open `R-NN` by severity (`critical`/`major`/`minor`), open blocking `P-NN`, and `awaiting user acceptance` on `pass`>

<!-- Keep all section headings, header keys, Status values (`open | corrections pending | complete`), Result values (`pass | changes_requested | blocked`), Self-review values (`yes | no | unknown`, never inferred), Severity values (`critical | major | minor`), and structural markers (`Verdict`, `AC-XX`, `R-NN`, `P-NN`, `Risk triggers`, etc.) fixed in English; write prose in the project's configured artifact language. -->

## Baseline and limits

<Approved contract (`Approved commit: <C1-short-sha>`), branch, actual Git diff (`<Base commit>..HEAD` plus delivery working-tree changes), and commits examined (from `execution.md` `## References`); execution `Mode` and `Status`; whether publication was proven; out-of-scope diff check against approved `Scope` and declared `Write paths`; `execution.md` `## Checks`, `## Acceptance criteria`, `## Spec deviations`, and `## Pending items` verified against approved criteria, repository diff, and actual checks; tests run and not run. Separate observation, test, and inference.>

## Verified requirements

<For each acceptance criterion (`AC-XX`): task (from `plan.md` when present, otherwise `spec.md` `Tasks`; or `bug.md`), observed behavior, `execution.md` claim (`## Acceptance criteria` / `## Checks`) where relevant, independent evidence, and actual pending work. For features, also verify `spec.md`'s `Risk triggers` line against the actual diff/scope (confirming `Alternatives` was not omitted when a risk trigger applied). Check claims and task criteria against code, diff, and applicable checks.>

## Findings

- **R-01 — <title>.** **Severity:** critical | major | minor. **Status:** open. **Evidence:** <file/line or command and result>. **Impact:** <concrete effect>. **Correction:** <smallest sufficient change>. **Acceptance and test:** <what proves the correction>.

<Omit the example if there are no findings. Any out-of-scope change, unmet `AC-XX`, failing gate, or `observed`/`decided` convention violation is `major` or `critical` (never `minor`). In re-audits, update status and evidence in this same file, preserving IDs.>

## Decision audit

- **P-01 — <title>.** **Status:** open | resolved. **Source:** <`execution.md` `## Spec deviations` (`D-NN`) or `## Pending items`>. **Criterion:** <acceptance, `observed`/`decided` convention, business criterion, or `assumption` it diverges from>. **Impact:** <concrete effect>. **Classification:** blocking | non-blocking. **Correction:** <`code P-NN` or upstream stage>. **Re-audit:** <evidence when resolved>.

<Write `None` when every decision is consistent or `execution.md` records no deviations or pending upstream items. Omit the example otherwise unused. An open upstream-routed blocking `P-NN` sets `Result: blocked`; an open code-routed blocking `P-NN` sets `Result: changes_requested`; both keep `Status: corrections pending`.>

## Conclusion

<Feature state, consolidated `Result`, verified gates, blockers (open `critical`/`major` `R-NN` and blocking `P-NN`), advisory notes (`minor` `R-NN` / `non-blocking` `P-NN`), and limits. Do not claim an unrun test passed. On `Result: pass`, explicitly state that `pass` completes the review audit only and does not close or accept the delivery — final acceptance belongs to the user.>

## Round history

<Only for a change record or a round (rules in `guidelines/change.md`). When `Pending round: N` is the first line of this file, write the dated entry "Round N — YYYY-MM-DD" at the top of this section (instruction audited, `Risk triggers` check, `Result`) and delete that line; earlier rounds stay below as history. Omit this section otherwise.>
