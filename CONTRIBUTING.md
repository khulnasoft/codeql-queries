# Contributing

## Query maturity

Queries progress through draft, experimental, reviewed, stable, deprecated, and removed states. Only stable, reviewed queries belong in recommended production suites.

## Query requirements

Every public query must include:

- Complete metadata and a stable unique `@id`.
- A vulnerability or quality rationale and reviewed CWE mapping.
- Positive and negative test fixtures.
- Relevant sanitizer coverage.
- A Markdown remediation document.
- A precision and performance review.
- License and attribution review when adapted.

## Validation

Run:

```bash
./scripts/validate.sh
./scripts/compile_all.sh
./scripts/test_all.sh
python3 scripts/queries_table_generator.py
```
