# SQL injection

## Overview

This query identifies Java JDBC and persistence query strings that receive
untrusted input and are executed dynamically.

## Security impact

SQL injection can expose or modify database data and may cause unauthorized
application actions.

## Vulnerable example

```java
String category = request.getParameter("category");
String sql = "SELECT * FROM products WHERE category = '" + category + "'";
statement.executeQuery(sql);
```

## Recommended remediation

Use `PreparedStatement` placeholders and bind values with `setString`, numeric
setters, or framework binding APIs. Keep SQL structure, table names, column
names, and operators static.

## Safe example

```java
PreparedStatement statement =
    connection.prepareStatement("SELECT * FROM products WHERE category = ?");
statement.setString(1, request.getParameter("category"));
statement.executeQuery();
```

## Detection methodology

The query uses global taint tracking from modeled Java threat sources to
modeled JDBC and persistence query sinks. Primitive/simple types and successful
regular-expression validation are barriers for this initial implementation.

## Sources and sinks

Sources include modeled servlet, Spring, and other remote application input
supported by the CodeQL threat-model API. Sinks include modeled JDBC statement
queries and persistence query construction APIs.

## Framework coverage

JDBC `Statement` and persistence APIs represented by CodeQL's
`QueryInjectionSink` models are covered. `PreparedStatement` parameter binding
is not modeled as a SQL-text sink. Spring and servlet sources depend on
available CodeQL framework extraction and models.

## Known limitations

Custom ORM wrappers, dynamic identifier construction, and framework APIs
outside CodeQL's sink models may be missed. Regex validation is treated as a
barrier only after the matcher guard is represented in the data-flow graph.

## False-positive considerations

The query should not report ordinary `PreparedStatement` parameter binding.
Integer, boolean, UUID, date, and enum values receive simple-type barriers.
Regexp checks are conservative: a match against a complete allowlist pattern
can be considered sanitizing, while permissive or partial patterns are not
guaranteed to be safe.

## References

- CWE-89: SQL Injection
- Oracle JDBC `PreparedStatement` documentation
- CodeQL Java taint-tracking and query-injection documentation
