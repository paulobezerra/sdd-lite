# feat: add the backlog command (007)

## Delivered changes

The backlog command turns product intent or a Markdown brief into ordered feature entries. It records user decisions, agent proposals, and open points separately. It keeps existing entries and saved paths, protects Markdown sources from writes, and can enable an unresolved backlog preference after writing. Technical questions stay in Open for refinement. The docs site shows both invocation forms.

## Open issues and decisions before merge

The [audit](review.md) is complete. The re-audit closed all four findings. Live Docker, login, and sample-project checks are scheduled after items 006–009.

## Verification

On 2026-12-12, `python3 .autopilot/check.py` passed (15 files, 8 commands). `git diff --check origin/main...HEAD` and `git diff --check` passed. The re-audit reran those checks and verified all four corrections through manual walkthroughs. The local origin advertised no matching feature branch.
