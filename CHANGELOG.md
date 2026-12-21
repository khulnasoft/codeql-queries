# Changelog

## Unreleased

### Changed

- Query suites now use metadata-based `include`/`exclude` filtering so that
  security, extended-security, quality, all, and experimental suites select
  disjoint, correctly-scoped query sets. Upstream-style suite names
  (`go-code-scanning`, `go-security-and-quality`, `go-lgtm`, etc.) received
  the same treatment.
- The query catalog generator now resolves suite membership through
  `codeql resolve queries` (with a metadata-evaluator fallback) instead of
  guessing membership from suite filenames.
- Metadata and suite validators now enforce query kind/severity/precision
  values, security-query requirements (security-severity range, CWE tag,
  precision), documentation presence with a remediation section, suite
  selector sanity, and `codeql resolve queries` success when the CLI is
  available.
- CI now verifies committed dependency locks with `codeql pack ci` instead of
  `codeql pack install`.
- The release workflow now supplies `GITHUB_TOKEN` to `codeql pack publish`,
  runs the full validation pipeline before publishing, and verifies the pack
  version matches the release tag.

### Added

- Added independent Go SQL injection detection at
  `khulnasoft/go/sql-injection`.
- Added independent Java SQL injection detection at
  `khulnasoft/java/sql-injection`.
- Added Go and Java SQL injection documentation and dedicated test fixtures.
- The Go SQL injection query treats `os.Getenv` as a threat-model source;
  this is documented in the query help and covered by a regression fixture.
- Java regression fixtures now cover additional JDBC execution variants,
  `PreparedStatement` construction with concatenated SQL, and a JPA
  `EntityManager.createQuery` case.

### Implementation audit

- Verified that the repository had no existing production `.ql` files or test
  fixtures before this milestone.
- Verified all existing production and test pack declarations, suites,
  validators, scripts, and workflows.
- The repository's existing KhulnaSoft stable suite definitions already include
  production-pack query membership; no duplicate suite was introduced.
- Official Go and Java CodeQL implementations broadly cover SQL injection
  sources and sinks. The KhulnaSoft implementations use separate query IDs and
  reusable local taint configurations, with Java regular-expression guards
  added as an explicit sanitizer and both languages retaining simple-type
  sanitization.
- Added a Go module context to the SQL injection fixture. This resolved test
  database extraction, and both Go and Java SQL injection regression suites
  now pass with learned positive and negative fixture coverage.

## 0.1.0

- Standardized independent Go and Java production packs.
- Added independent test-pack configuration.
- Added repository metadata, suite, and catalog validation tooling.
- Added named KhulnaSoft production suite files.
- Added initial engineering and contribution documentation.
