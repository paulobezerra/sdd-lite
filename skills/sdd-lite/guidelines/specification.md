# Specification guidelines

Reference standards for `spec.md` option evaluation, viability matrices, and contracts.

## Option cards and viability matrix

- **Option cards** state: `Approach`, `Affected components`, `Estimated code impact` (`low` | `moderate` | `high`), `Fit to Feature` (requirement IDs + evidence for any partial/failed fit), `Benefits`, `Costs and risks`, `Constraints or conditions`, and `Evidence` (repo paths, contracts, or authoritative sources).
- **Criteria catalog** (select only decision-distinguishing criteria as rows; link requirement IDs where practical): functional fit; security, data integrity, and safety; reliability; performance efficiency; compatibility; user interaction and accessibility; maintainability; flexibility; operational excellence; cost and effort (including sustainability when relevant).
- **Matrix rules:** Options as columns, distinguishing criteria as rows. Every cell holds **only** one symbol: `✓` (meets), `✗` (does not meet), or `⚠` (partial/conditional fit). Place this legend beside the matrix. No prose, scores, or totals in cells; never rank by counting symbols.

## Contract and credentials schema

- **Requirements:** Stable IDs describing initial state, action, observable result, failure cases, and preserved data, each linked to risk-proportional verification (include browser or DB integration when unit tests cannot prove the boundary). Define routes, payloads, status codes, permissions, session/CSRF, persistence, migrations, and consumers only to acceptance detail.
- **Credentials, permissions, and access:** For each item record **what it is**, **purpose**, **scope or permission level**, **who provides it**, **how Code receives it** (env var name or existing secret store), and **verified** (`yes`/`no`, and how)—never secret values. Write `None` if none needed. Close all business, scope, technology, credential, and permission questions in Spec before approval.
