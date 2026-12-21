#!/usr/bin/env python3
"""Validate required metadata on production CodeQL queries."""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REQUIRED = {"name", "description", "kind", "problem.severity", "id", "tags"}
ANNOTATION_RE = re.compile(r"@([A-Za-z][\w.-]*)\s+(.+)")


def read_metadata(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"/\*\*(.*?)\*/", text, re.DOTALL)
    metadata = {}
    if not match:
        return metadata
    for line in match.group(1).splitlines():
        line = line.strip().lstrip("*").strip()
        found = ANNOTATION_RE.match(line)
        if found:
            metadata[found.group(1)] = found.group(2).strip()
    return metadata


def main() -> int:
    failures = []
    ids = {}
    for qlpack in sorted(REPO_ROOT.glob("*/src/qlpack.yml")):
        for query in sorted(qlpack.parent.rglob("*.ql")):
            metadata = read_metadata(query)
            missing = sorted(REQUIRED - metadata.keys())
            if missing:
                failures.append(f"{query.relative_to(REPO_ROOT)}: missing {', '.join(missing)}")
            query_id = metadata.get("id")
            if query_id:
                if query_id in ids:
                    failures.append(
                        f"{query.relative_to(REPO_ROOT)}: duplicate id {query_id}; "
                        f"also used by {ids[query_id]}"
                    )
                else:
                    ids[query_id] = str(query.relative_to(REPO_ROOT))
    if failures:
        print("Metadata validation failed:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print(f"Metadata validation passed for {len(ids)} query IDs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
