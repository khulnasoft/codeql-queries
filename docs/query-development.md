# Query Development

1. Research the weakness, affected APIs, attack scenario, and CWE.
2. Identify sources, sinks, sanitizers, and framework APIs.
3. Implement the query with appropriate taint tracking or control flow.
4. Add positive and negative test fixtures.
5. Review precision, performance, metadata, and remediation guidance.
6. Add the query to the appropriate stable suite only after review.

## SQL injection implementation pattern

The first Go and Java SQL injection vertical slices establish two reusable
patterns:

- Production `.ql` files contain metadata and result rendering.
- A sibling `.qll` file owns the taint configuration, sources, sinks, and
  sanitizers for that query family.
- Test packs use the same library under `go/test` or `java/test` and include
  positive and negative fixture functions.
- Test fixtures should cover direct flow, helper flow, formatting or
  concatenation, constant queries, parameter binding, alternate execution
  APIs, and sanitization.
- Query help should be stored beside the production query as
  `SQLInjection.md`.
