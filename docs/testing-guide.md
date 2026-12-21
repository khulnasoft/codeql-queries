# Testing Guide

Use dedicated test packs and keep fixtures separate from production content.

Each security query should cover vulnerable input, safe input, sanitization, boundary behavior, alternative APIs, frameworks, and multiple execution paths.

```bash
codeql test run --additional-packs=go go/test
codeql test run --additional-packs=java java/test
```

Go test fixtures that import standard-library packages should include a minimal
`go.mod` in the fixture directory. This gives the test extractor enough module
context to resolve `database/sql`, `net/http`, and other language libraries.
