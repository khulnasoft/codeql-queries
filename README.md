# KhulnaSoft Public CodeQL Queries

Independent CodeQL query packs for Go and Java.

- Production Go pack: `khulnasoft/go-queries`
- Production Java pack: `khulnasoft/java-queries`

## Repository layout

- `go/src` and `java/src`: production packs and reusable libraries.
- `go/test` and `java/test`: dedicated CodeQL test packs.
- `*/src/codeql-suites`: production suite definitions.
- `scripts`: dependency, validation, test, and catalog tooling.
- `docs`: engineering and contribution documentation.

## Local validation

Install the CodeQL CLI and make it available on `PATH`, then run:

```bash
./scripts/install_all.sh
./scripts/validate.sh
./scripts/compile_all.sh
./scripts/test_all.sh
```

## Generate the query catalog

```bash
python3 scripts/queries_table_generator.py generated/queries.md
```

Generate language-specific catalogs and machine-readable query metadata:

```bash
python3 scripts/queries_table_generator.py generated/queries-go.md --format markdown
python3 scripts/queries_table_generator.py generated/queries-java.md --format markdown
python3 scripts/queries_table_generator.py generated/query-index.json --format json
```
