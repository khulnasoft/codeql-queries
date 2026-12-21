# Compatibility

## Supported CodeQL CLI versions

These packs are developed and tested against CodeQL CLI 2.27.x. The query
suite syntax (`include`/`exclude` metadata filters, including
`tags contain all`) and `codeql pack ci` lock-file verification require a
reasonably recent CLI; older versions may fail to resolve suites.

Pin the CodeQL CLI version in CI (for example with a specific
`github/codeql-action` release or an explicit CLI download) and keep
dependency lock files committed. Resolve dependency updates through
`codeql pack install` locally rather than editing lock files manually; CI
verifies the locks with `codeql pack ci`.

## Pack versions

- `khulnasoft/go-queries` and `khulnasoft/java-queries` are versioned
  independently. The pack version must equal the release tag suffix
  (`go-vX.Y.Z` / `java-vX.Y.Z`); the release workflow enforces this.
- Each pack depends on `codeql/go-all` / `codeql/java-all` through its
  committed `codeql-pack.lock.yml`, so analyses are reproducible.
