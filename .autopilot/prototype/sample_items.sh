set -e
cd /workspace/sample
# Commit the pending review of 001, then add items 002 and 003 to the backlog on the sample's main branch.
git add .specs && git commit -qm "docs(001): record review"
git switch -q main
cat >> .specs/backlog.md <<'P'

### 002-summary-budget · `ready`

- **Need:** The user sees the month's amounts but not which categories went over what was planned.
- **Intended outcome:** `summary --month YYYY-MM --budget FILE` adds ` (over by <amount>)` to the line of each category whose amount is above its budget.
- **Depends on:** 001
- **Decisions:** FILE is a JSON object of category to integer cents; an amount equal to the budget is not over; a category without a budget gets no mark; budgeted categories without expenses in the month are not printed; ordering and the `total` line do not change; without `--budget` the output is the same as today; a missing or unreadable budget file needs no special handling.
- **Excludes:** editing budgets, a total budget.
- **Open:** None.

### 003-only-over-budget · `ready`

- **Need:** With many categories, the ones over budget are hard to spot.
- **Intended outcome:** `summary --month YYYY-MM --budget FILE --only-over` prints only the categories over budget, in the same format and order as the summary with a budget.
- **Depends on:** 002
- **Decisions:** the `total` line still covers the whole month; if nothing is over, only the `total` line is printed; `--only-over` without `--budget` exits 2 with an argparse error; reuse the over-budget rule from 002 instead of writing a second one.
- **Excludes:** other filters.
- **Open:** None.
P
git commit -qam "docs: add backlog items 002 and 003"
git push -q origin main
git log --oneline --all --graph | head -12
