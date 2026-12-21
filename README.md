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

## Using the published packs

Once a release is published, install a pack and analyze a database with one
of its suites:

```bash
codeql pack download khulnasoft/go-queries@0.1.0
codeql database analyze ./codeql-db \
  'khulnasoft/go-queries@0.1.0:codeql-suites/khulnasoft-go-security.qls' \
  --format=sarif-latest --output=results.sarif
```

```bash
codeql pack download khulnasoft/java-queries@0.1.0
codeql database analyze ./codeql-db \
  'khulnasoft/java-queries@0.1.0:codeql-suites/khulnasoft-java-security.qls' \
  --format=sarif-latest --output=results.sarif
```

Available suites per pack: `-security`, `-security-extended`,
`-security-experimental`, `-quality`, `-quality-extended`, `-all`, and
`-experimental`, plus upstream-style aliases (`go-code-scanning`,
`go-security-and-quality`, `go-lgtm`, ...). See
[docs/publishing.md](docs/publishing.md) for details and
[docs/compatibility.md](docs/compatibility.md) for supported CLI versions.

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
