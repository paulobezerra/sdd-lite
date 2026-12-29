# <type: concise title of the delivered change (feature ID)>

## Delivered changes

<Describe the user-visible result and relevant implementation changes supported by the diff and audit. Include scope or exclusions only when they help the reviewer assess the delivery.>

## Open issues and decisions before merge

<State the current review `Result` (`pass | changes_requested | blocked`), unresolved findings (with severity), acceptance blockers, operational checks, and verification limits. If none remain, say so within the audit's actual limits and note that `Result: pass` completes the review audit only — final acceptance belongs to the user. Link to the [review](review.md) for evidence, correction criteria, and current status. A draft conveys neither approval nor publication.>

## Verification

<Record actual command/check outcomes. Distinguish passed, failed, skipped and unverified checks; identify current versus inherited evidence. Report the failed step of an aggregate gate even if separate checks passed. Identify local simulations, environment limits and unverified publication where relevant.>

## After merge

<Include only follow-up actions supported by the audit or approved delivery contracts; omit this section when none apply.>
