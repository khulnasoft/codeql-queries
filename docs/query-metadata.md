# Query Metadata

Every production query requires:

- `@name`
- `@description`
- `@kind`
- `@problem.severity`
- `@id`
- `@tags`

Security queries should also include `@security-severity` and one or more reviewed CWE tags. IDs must remain unique and stable.
