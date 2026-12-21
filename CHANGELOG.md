# Changelog

## Unreleased

### Added

- Added independent Go SQL injection detection at
  `khulnasoft/go/sql-injection`.
- Added independent Java SQL injection detection at
  `khulnasoft/java/sql-injection`.
- Added Go and Java SQL injection documentation and dedicated test fixtures.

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
