# docs(006) Require cleanup of temporary implementation tests

## Delivered changes

- Code removes passing implementation-only tests added by the feature before task completion and records deletions in `execution.md`. Failing and pre-existing tests stay.
- Quality defines which tests to retain, favors unit tests for business rules, and reserves end-to-end tests for main paths. Affected client flows and relevant errors are checked with the application active.
- Review applies the shared retention rule and reports leftover tests through its existing findings process.

## Open issues and decisions before merge

The audit is complete with no open findings or blocking points. Live Docker, login, and sample-project runs are deferred until items 006–009 are delivered. [Review](review.md)

## Verification

- `python3 .autopilot/check.py` passed for 14 files and 7 commands during Review.
- `git diff --check origin/main...HEAD` and manual comparison with the approved Plan passed.
- The feature commits are local. The configured `origin` has no item 006 branch.
