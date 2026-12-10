# REVIEW — <feature name>

**Source:** <feature: [feature.md](feature.md) · [spec.md](spec.md) · [plan.md](plan.md) | bug: [bug.md](bug.md)> · **Date:** YYYY-MM-DD · **Status:** <open | corrections pending | complete>

## Baseline and limits

<Branch, diff, and commit examined; whether publication was proven; relevant execution entries checked against approved criteria, changed paths, and actual checks; tests run and not run. Separate observation, test, and inference.>

## Verified requirements

<For each requirement: Plan task (or Bug task), observed behavior, execution-record claim where relevant, independent evidence, and actual pending work. Check claims and task criteria against code, diff, and applicable checks.>

## Findings

- **R-01 — <title>.** **Status:** open. **Evidence:** <file/line or command and result>. **Impact:** <concrete effect>. **Correction:** <smallest sufficient change>. **Acceptance and test:** <what proves the correction>.

<Omit the example if there are no findings. In re-audits, update status and evidence in this same file, preserving IDs.>

## Decision audit

- **P-01 — <title>.** **Status:** open | resolved. **Source:** <execution entry and `D-NN`, Upstream deficiency, or task review>. **Criterion:** <acceptance, `observed`/`decided` convention, business criterion, or `assumption` it diverges from>. **Impact:** <concrete effect>. **Classification:** blocking | non-blocking. **Correction:** <`code P-NN` or upstream stage>. **Re-audit:** <evidence when resolved>.

<Write `None` when every decision is consistent or no entry has decision fields. Omit the example otherwise unused. A blocking point open keeps Status below `complete`.>

## Conclusion

<Feature state, verified gate, blockers (open `R-NN` and blocking `P-NN`), and limits. Do not claim an unrun test passed.>
