#!/usr/bin/env python3
"""Validate required metadata on production CodeQL queries.

Enforces the repository's query metadata policy:
- required annotations present (@name, @description, @kind, @problem.severity,
  @id, @tags, @precision for security queries)
- globally unique query IDs
- valid @kind and severity values
- security-severity in range for security-tagged queries
- CWE tag for security-tagged queries
- a sibling .md documentation file exists and contains a remediation section
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REQUIRED = {"name", "description", "kind", "problem.severity", "id", "tags"}
VALID_KINDS = {"problem", "path-problem", "diagnostic", "metric", "graph"}
VALID_SEVERITIES = {"error", "warning", "recommendation", "note"}
VALID_PRECISIONS = {"very-high", "high", "medium", "low"}
ANNOTATION_RE = re.compile(r"@([A-Za-z][\w.-]*)\s+(.+)")
REMEDIATION_RE = re.compile(r"^#+\s.*remediat", re.IGNORECASE | re.MULTILINE)


def read_metadata(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"/\*\*(.*?)\*/", text, re.DOTALL)
    metadata = {}
    if not match:
        return metadata
    in_tags = False
    for line in match.group(1).splitlines():
        line = line.strip().lstrip("*").strip()
        found = ANNOTATION_RE.match(line)
        if not found:
            if in_tags and line:
                metadata["tags"] += " " + line
            continue
        key, value = found.group(1), found.group(2).strip()
        in_tags = key == "tags"
        metadata[key] = value
    return metadata


def is_security_query(metadata: dict[str, str]) -> bool:
    return "security" in metadata.get("tags", "").split()


def main() -> int:
    failures = []
    ids = {}
    checked = 0
    for qlpack in sorted(REPO_ROOT.glob("*/src/qlpack.yml")):
        for query in sorted(qlpack.parent.rglob("*.ql")):
            rel = query.relative_to(REPO_ROOT)
            checked += 1
            metadata = read_metadata(query)
            missing = sorted(REQUIRED - metadata.keys())
            if missing:
                failures.append(f"{rel}: missing {', '.join(missing)}")
                continue

            kind = metadata.get("kind", "")
            if kind not in VALID_KINDS:
                failures.append(f"{rel}: invalid @kind '{kind}'")

            severity = metadata.get("problem.severity", "")
            if severity not in VALID_SEVERITIES:
                failures.append(f"{rel}: invalid @problem.severity '{severity}'")

            precision = metadata.get("precision", "")
            if precision and precision not in VALID_PRECISIONS:
                failures.append(f"{rel}: invalid @precision '{precision}'")

            query_id = metadata.get("id", "")
            if not re.fullmatch(r"[a-z0-9][a-z0-9/-]*", query_id):
                failures.append(f"{rel}: @id '{query_id}' is not lowercase kebab/delimited")
            elif query_id in ids:
                failures.append(
                    f"{rel}: duplicate id {query_id}; also used by {ids[query_id]}"
                )
            else:
                ids[query_id] = str(rel)

            security = is_security_query(metadata)
            if security:
                if "precision" not in metadata:
                    failures.append(f"{rel}: security query missing @precision")
                sev = metadata.get("security-severity", "")
                if not sev:
                    failures.append(f"{rel}: security query missing @security-severity")
                else:
                    try:
                        value = float(sev)
                        if not 0.0 <= value <= 10.0:
                            failures.append(
                                f"{rel}: @security-severity {sev} outside 0.0-10.0")
                    except ValueError:
                        failures.append(f"{rel}: @security-severity '{sev}' not numeric")
                tags = metadata.get("tags", "")
                if "external/cwe/cwe-" not in tags:
                    failures.append(f"{rel}: security query missing CWE tag")

            doc = query.with_suffix(".md")
            if not doc.is_file():
                failures.append(f"{rel}: missing documentation {doc.name}")
            else:
                doc_text = doc.read_text(encoding="utf-8", errors="replace")
                if not REMEDIATION_RE.search(doc_text):
                    failures.append(f"{doc.relative_to(REPO_ROOT)}: no remediation section")

    if failures:
        print("Metadata validation failed:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print(f"Metadata validation passed for {checked} queries ({len(ids)} unique IDs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
