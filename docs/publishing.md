# Publishing

The Go and Java query packs are published independently to GitHub Packages:

- `khulnasoft/go-queries`
- `khulnasoft/java-queries`

## Release process

Releases are triggered by pushing a tag matching `go-v*` or `java-v*`. The
release workflow runs the full validation pipeline before publishing:

1. Metadata and suite validation (`./scripts/validate.sh`), including
   `codeql resolve queries` on every suite when the CLI is available.
2. Strict dependency verification (`codeql pack ci`) for the production and
   test packs.
3. Compilation of every production query.
4. Regression tests for the language's test pack.
5. Verification that the pack version in `qlpack.yml` equals the tag suffix.
6. `codeql pack publish --dry-run` followed by the real publish.

`GITHUB_TOKEN` is provided to the publish step through the job environment;
no additional secrets are required.

## Consumer installation

Once published, users can download a pack and run a suite directly:

```bash
codeql pack download khulnasoft/go-queries@0.1.0
codeql database analyze ./codeql-db \
  'khulnasoft/go-queries@0.1.0:codeql-suites/khulnasoft-go-security.qls' \
  --format=sarif-latest \
  --output=results.sarif
```

The Java equivalent:

```bash
codeql pack download khulnasoft/java-queries@0.1.0
codeql database analyze ./codeql-db \
  'khulnasoft/java-queries@0.1.0:codeql-suites/khulnasoft-java-security.qls' \
  --format=sarif-latest \
  --output=results.sarif
```

Add `--sarif-add-query-help` to embed query documentation in the SARIF
output (requires CodeQL CLI >= 2.7.1).

## Suite selection policy

Each pack ships suites under `codeql-suites/`:

| Suite suffix | Contents |
| --- | --- |
| `-security` | Stable security queries with high or very-high precision |
| `-security-extended` | Stable security queries at all precision levels |
| `-security-experimental` | Experimental security queries only |
| `-quality` | Stable non-security queries |
| `-quality-extended` | Non-security queries including experimental |
| `-all` | All stable queries |
| `-experimental` | Experimental queries only |

Suites named after the upstream CodeQL conventions (`go-code-scanning`,
`go-security-and-quality`, `go-lgtm`, etc.) provide equivalent selections
for users migrating from the standard packs.

## Local dry-run

```bash
codeql pack publish --dry-run -- go/src
codeql pack publish --dry-run -- java/src
```
