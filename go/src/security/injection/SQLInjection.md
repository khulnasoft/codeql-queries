# SQL injection

## Overview

This query identifies Go `database/sql` queries that receive untrusted
request data and are executed as dynamically constructed SQL.

## Security impact

A successful SQL injection attack can disclose, modify, or delete database
records and may allow unauthorized application actions.

## Vulnerable example

```go
func handler(db *sql.DB, req *http.Request) {
    category := req.URL.Query().Get("category")
    query := "SELECT * FROM products WHERE category = '" + category + "'"
    db.Query(query)
}
```

## Recommended remediation

Use SQL placeholders and pass user-controlled values as arguments. Keep SQL
keywords and identifiers static; do not try to escape dynamic values manually.

## Safe example

```go
func handler(db *sql.DB, req *http.Request) {
    category := req.URL.Query().Get("category")
    db.Query("SELECT * FROM products WHERE category = ?", category)
}
```

## Detection methodology

The query uses taint tracking from Go threat-model sources to modeled SQL
query-string sinks. Global taint flow follows helpers and string construction,
and simple primitive/boolean values are barriers.

## Sources and sinks

Sources include modeled Go remote and application input sources
(`RemoteFlowSource`, `ActiveThreatModelSource`) plus `os.Getenv` calls.
Environment variables are treated as untrusted by design: in deployments where
configuration or secrets are injected through the environment, an attacker who
influences that configuration can reach SQL sinks. If your threat model treats
the process environment as fully trusted, remove the `EnvironmentSource` class
in `SQLInjectionLib.qll`. Sinks include string values passed to modeled
`database/sql` query and execution APIs.

## Relationship to official CodeQL queries

The upstream `go/sql-injection` query covers remote flow sources into
`database/sql` sinks. This query intentionally extends the source model with
`os.Getenv`, flagging SQL built from environment-provided configuration — a
deliberate threat-model choice for deployments where environment values are
not fully trusted. It uses an independent query ID and data-flow
configuration so the packs can evolve separately. A differential analysis
against the upstream query on a representative corpus is planned before the
next stable release.

## Framework coverage

This initial implementation relies on the CodeQL Go library models for
`database/sql` and HTTP input. Third-party SQL wrappers are detected only when
they are already represented as SQL query-string models.

## Known limitations

The query may miss custom database wrappers, dynamic table or identifier
construction that is not represented by a modeled sink, and sources outside
the configured threat model. Because `os.Getenv` is modeled as a source,
queries built from environment-provided configuration will be flagged even
when the value is not attacker-controlled in a given deployment; review these
findings against your environment trust boundary.

## False-positive considerations

Constant SQL and parameter binding are not tainted sinks. Primitive or
boolean-tainted values are treated as simple-type sanitizers, but a value
converted from text to a number can still be semantically unsafe in identifier
or list-context SQL and should be reviewed.

## References

- CWE-89: SQL Injection
- Go `database/sql` package documentation
- CodeQL Go taint-tracking and threat-model documentation
