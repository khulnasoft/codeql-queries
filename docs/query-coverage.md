# Query coverage report

Per-query summary of detection scope, regression coverage, and known gaps.
This report is maintained manually and must be updated whenever a query's
sources, sinks, sanitizers, or fixtures change.

## khulnasoft/go/sql-injection

- **Kind:** path-problem taint tracking (`SQLInjectionLib.qll`)
- **Sources:** `RemoteFlowSource`, `ActiveThreatModelSource`, and `os.Getenv`
  (environment variables are a deliberate threat-model source; see the query
  documentation).
- **Sinks:** `SQL::QueryString` — string values passed to modeled
  `database/sql` query/execution APIs.
- **Sanitizers:** `SimpleTypeSanitizer`.
- **Fixtures:** `go/test/security/injection/sql-injection/test.go` covers
  direct request input, `fmt.Sprintf`, helper-method flow, `ExecContext`,
  constant SQL and parameterized negatives, and `os.Getenv`.
- **Known gaps:** third-party SQL wrappers are only detected when already
  modeled as `SQL::QueryString`; dynamic identifier construction is not
  separately modeled.
- **Relationship to upstream:** extends `go/sql-injection` with the
  environment-variable source. A differential corpus analysis is pending.

## khulnasoft/java/sql-injection

- **Kind:** path-problem taint tracking (`SQLInjectionLib.qll`)
- **Sources:** `ActiveThreatModelSource` (servlet, Spring, and other modeled
  remote input).
- **Sinks:** `QueryInjectionSink` — JDBC `Statement` execution,
  `PreparedStatement` construction with dynamic SQL text, and persistence
  query APIs such as JPA `EntityManager.createQuery`.
- **Sanitizers:** `SimpleTypeSanitizer`, `RegexpCheckBarrier`.
- **Fixtures:** `java/test/security/injection/sql-injection/test.java`
  covers servlet input, JDBC `Statement` variants, `PreparedStatement`
  concatenation, JPA `EntityManager.createQuery` (with minimal
  `javax.persistence` stubs under `javax/`), constant SQL,
  parameterized binding, regexp sanitization, and numeric conversion.
- **Known gaps:** Spring JDBC, MyBatis, and Hibernate behavior depends on
  the pinned `codeql/java-all` models and real framework jars on the
  analysis classpath; dedicated fixtures for those frameworks do not exist
  yet.
- **Relationship to upstream:** currently detection parity with
  `java/sql-injection` under an independent query ID; see the query
  documentation for the duplication caveat.
