# Validation and quality gates

Shared verification baseline for Plan, Bug, Code, and Review.

Validation checks the implemented scope and the risks at its boundaries. Consult the commands and limits in `.sdlc/project-context.md` and the testing and contract conventions in `.sdlc/implementation.md` before running checks; do not assume that required services or tools are available.

## Verification rules

- An aggregate gate verifies the feature across tasks; it does not replace focused checks. If it includes the complete suite, one run satisfies both requirements.
- Do not add artificial exclusions, suppressions, or tests that only mirror implementation to make a gate pass.
- Keep checks that write files (such as write-formatters) separate from verification gates.
- A gate explicitly required by an existing approved Spec or Plan still applies to that task; change its scope through the normal artifact decision process, not by silently omitting it.

## Evidence by change type

| Change | Additional expected evidence |
|---|---|
| HTTP/Auth contract | Relevant positive and negative payload, authentication, authorization, CSRF, rate limit, and session cases; API documentation kept in sync. |
| Persistence/migration | Integration test with existing data and failure/concurrency when integrity is affected; migration status without database reset. |
| Client application | End-to-end check with the application active, covering affected flows and relevant errors. |
| Deployment/configuration | Configuration validation and representative isolated smoke test, such as TLS behind a proxy when the `Secure` cookie depends on it. |
| Documentation/guidelines only | Check links, examples, consistency with current commands, and diff; run any explicitly applicable gates and record limits. |

## Evidence over claims

Record checks **actually run**, results, relevant environment, and limits. Distinguish product failures from environment blocks and follow the repository's execution instructions for retries. A failing applicable gate prevents marking the task complete or Review accepted. An unrun test is not a pass; explain residual risk and whether it blocks acceptance. Do not repeat a passed gate without a change or concrete doubt.
