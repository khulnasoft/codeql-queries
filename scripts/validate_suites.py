#!/usr/bin/env python3
"""Validate production query suite files.

Checks that every .qls suite:
- is non-empty and declares a description
- contains at least one query selector (queries:, qlpack:, or query:)
- uses only supported include/exclude constraint keys
- resolves successfully with `codeql resolve queries` when the CLI is available
"""

import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

ALLOWED_CONSTRAINT_KEYS = {
    "id",
    "kind",
    "precision",
    "problem.severity",
    "security-severity",
    "tags",
    "tags contain",
    "tags contain all",
    "query path",
    "deprecated",
}
SELECTOR_KEYS = ("- queries:", "- qlpack:", "- query:", "queries:", "qlpack:", "query:")


def suite_problems(suite: Path) -> list[str]:
    rel = suite.relative_to(REPO_ROOT)
    problems = []
    text = suite.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        return [f"{rel}: suite is empty"]
    if "- description:" not in text and "description:" not in text:
        problems.append(f"{rel}: missing description")
    if not any(key in text for key in SELECTOR_KEYS):
        problems.append(f"{rel}: no query selector (queries:, qlpack:, or query:)")

    constraint_indent = None
    for line in text.splitlines():
        indent = len(line) - len(line.lstrip())
        stripped = line.strip()
        if stripped in ("- include:", "- exclude:"):
            constraint_indent = indent
            continue
        if constraint_indent is not None and indent <= constraint_indent \
                and stripped.startswith("- "):
            constraint_indent = None
        if constraint_indent is not None and indent > constraint_indent \
                and ":" in stripped and not stripped.startswith("- "):
            key = stripped.split(":", 1)[0].strip()
            if key not in ALLOWED_CONSTRAINT_KEYS:
                problems.append(f"{rel}: unsupported constraint key '{key}'")
    return problems


def resolve_suite(suite: Path):
    codeql = shutil.which("codeql")
    if not codeql:
        return None
    try:
        proc = subprocess.run(
            [codeql, "resolve", "queries", str(suite)],
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return f"{suite.relative_to(REPO_ROOT)}: resolve failed: {exc}"
    if proc.returncode != 0:
        detail = proc.stderr.strip().splitlines()
        suffix = f": {detail[-1]}" if detail else ""
        return f"{suite.relative_to(REPO_ROOT)}: resolve failed{suffix}"
    return None


def main() -> int:
    failures = []
    suites = []
    for qlpack in sorted(REPO_ROOT.glob("*/src/qlpack.yml")):
        suite_dir = qlpack.parent / "codeql-suites"
        if not suite_dir.is_dir():
            failures.append(f"{suite_dir.relative_to(REPO_ROOT)}: suite directory missing")
            continue
        suites.extend(sorted(suite_dir.glob("*.qls")))
    if not suites:
        failures.append("no suite files found")

    for suite in suites:
        failures.extend(suite_problems(suite))
        resolved = resolve_suite(suite)
        if resolved:
            failures.append(resolved)

    if failures:
        print("Suite validation failed:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print(f"Suite validation passed for {len(suites)} suites.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
