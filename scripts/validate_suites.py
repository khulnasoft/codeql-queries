#!/usr/bin/env python3
"""Check that production suite files exist and are not empty."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    failures = []
    for qlpack in sorted(REPO_ROOT.glob("*/src/qlpack.yml")):
        suite_dir = qlpack.parent / "codeql-suites"
        if not suite_dir.is_dir():
            failures.append(f"{suite_dir.relative_to(REPO_ROOT)}: suite directory missing")
            continue
        for suite in sorted(suite_dir.glob("*.qls")):
            if not suite.read_text(encoding="utf-8").strip():
                failures.append(f"{suite.relative_to(REPO_ROOT)}: suite is empty")
    if failures:
        print("Suite validation failed:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print("Suite validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
