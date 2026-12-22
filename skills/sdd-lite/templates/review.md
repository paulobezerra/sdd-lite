# REVIEW — <feature name>

**Source:** <feature: [spec.md](spec.md) or [spec.md](spec.md) · [plan.md](plan.md) | bug: [bug.md](bug.md)> · **Date:** YYYY-MM-DD · **Status:** open | corrections pending | complete

<!-- Keep all section headings, header keys, Status values (`open | corrections pending | complete`), and structural markers (`AC-XX`, `R-NN`, `P-NN`, `Risk triggers`, etc.) fixed in English; write prose in the project's configured artifact language. -->

## Baseline and limits

<Branch, diff, and commit examined; whether publication was proven; relevant execution entries checked against approved criteria, changed paths, and actual checks; tests run and not run. Separate observation, test, and inference.>

## Verified requirements

<For each acceptance criterion (`AC-XX`): task (from `plan.md`, `spec.md` `Tasks`, or `bug.md`), observed behavior, execution-record claim where relevant, independent evidence, and actual pending work. For features, also verify `spec.md`'s `Risk triggers` line against the actual diff/scope (confirming `Alternatives` was not omitted when a risk trigger applied). Check claims and task criteria against code, diff, and applicable checks.>

## Findings

- **R-01 — <title>.** **Status:** open. **Evidence:** <file/line or command and result>. **Impact:** <concrete effect>. **Correction:** <smallest sufficient change>. **Acceptance and test:** <what proves the correction>.

<Omit the example if there are no findings. In re-audits, update status and evidence in this same file, preserving IDs.>

## Decision audit

- **P-01 — <title>.** **Status:** open | resolved. **Source:** <execution entry and `D-NN`, Upstream deficiency, or task review>. **Criterion:** <acceptance, `observed`/`decided` convention, business criterion, or `assumption` it diverges from>. **Impact:** <concrete effect>. **Classification:** blocking | non-blocking. **Correction:** <`code P-NN` or upstream stage>. **Re-audit:** <evidence when resolved>.

<Write `None` when every decision is consistent or no entry has decision fields. Omit the example otherwise unused. A blocking point open keeps Status below `complete`.>

## Conclusion

<Feature state, verified gate, blockers (open `R-NN` and blocking `P-NN`), and limits. Do not claim an unrun test passed.>
