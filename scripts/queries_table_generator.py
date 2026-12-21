#!/usr/bin/env python3
"""Generate a markdown table of CodeQL queries in this repository.

Scans every query pack (qlpack.yml under */src/) for .ql files and extracts
query metadata (@id, @name, @description, @severity, @tags) from the leading
doc comment. Prints a markdown table to stdout.

Usage:
    python3 scripts/queries_table_generator.py [--format markdown|csv] [output]
"""

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Matches a line like:  * @id js/xxx  or  @kind problem
ANNOTATION_RE = re.compile(r"@([A-Za-z][\w.-]*)\s+(.+)")


def find_query_files(root: Path):
    """Yield .ql files that live in a */src/ pack directory."""
    for qlpack in root.rglob("qlpack.yml"):
        if "src" not in qlpack.parts:
            continue
        yield from sorted(qlpack.parent.rglob("*.ql"))


def extract_metadata(path: Path) -> dict:
    """Pull @-annotations out of the leading /** ... */ doc comment."""
    meta = {"id": "", "name": "", "description": "", "severity": "",
            "tags": "", "kind": "", "precision": "", "problem.severity": ""}
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return meta

    # Only inspect the first doc comment block.
    m = re.search(r"/\*\*(.*?)\*/", text, re.DOTALL)
    if not m:
        return meta

    in_tags = False
    for line in m.group(1).splitlines():
        line = line.strip().lstrip("*").strip()
        am = ANNOTATION_RE.match(line)
        if not am:
            if in_tags and line:
                meta["tags"] += " " + line
            continue
        key, value = am.group(1), am.group(2).strip()
        in_tags = key == "tags"
        if key == "problem.severity":
            meta["problem.severity"] = value
        elif key in meta:
            meta[key] = value
    return meta


def collect_queries(root: Path):
    rows = []
    for ql_file in find_query_files(root):
        meta = extract_metadata(ql_file)
        rel = ql_file.relative_to(root)
        language = rel.parts[0] if rel.parts else ""
        pack = next((p for p in rel.parts if p == "src"), "")
        rows.append({
            "query": str(rel),
            "pack": pack,
            "language": language,
            **meta,
        })
    return rows


def markdown_table(rows):
    if not rows:
        return "_No queries found._\n"
    cols = ["Query", "Language", "ID", "Name", "Severity", "Tags", "Description"]
    lines = ["| " + " | ".join(cols) + " |",
             "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        sev = r["problem.severity"] or r["severity"]
        cells = [
            f"`{r['query']}`",
            r["language"],
            f"`{r['id']}`",
            r["name"].replace("|", "\\|"),
            sev,
            r["tags"].replace("|", "\\|"),
            r["description"].replace("|", "\\|"),
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def csv_output(rows):
    if not rows:
        return ""
    fields = ["query", "pack", "language", "id", "name", "description", "severity",
              "problem.severity", "tags", "kind", "precision"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields)
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def suite_memberships(rows, root: Path) -> dict[str, list[str]]:
    memberships = {r["query"]: [] for r in rows}
    for suite in sorted((root / "go/src/codeql-suites").glob("*.qls")):
        if suite.name.startswith("khulnasoft-go"):
            for r in rows:
                if r["language"] == "go" and "experimental" not in suite.name:
                    memberships[r["query"]].append(suite.name)
    for suite in sorted((root / "java/src/codeql-suites").glob("*.qls")):
        if suite.name.startswith("khulnasoft-java"):
            for r in rows:
                if r["language"] == "java" and "experimental" not in suite.name:
                    memberships[r["query"]].append(suite.name)
    return memberships


def json_output(rows, root: Path) -> str:
    memberships = suite_memberships(rows, root)
    output = []
    for r in rows:
        output.append({
            "id": r["id"],
            "name": r["name"],
            "description": r["description"],
            "language": r["language"],
            "severity": r["problem.severity"] or r["severity"],
            "precision": r["precision"],
            "cwe": [tag.split("/")[-1].upper() for tag in r["tags"].split()
                    if tag.startswith("external/cwe/cwe-")],
            "documentation": str(Path(r["query"]).with_suffix(".md")),
            "source": r["query"],
            "suites": memberships[r["query"]],
        })
    return json.dumps(output, indent=2) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", nargs="?", default=None,
                    help="output file (default: stdout)")
    ap.add_argument("--format", choices=["markdown", "csv", "json"], default="markdown")
    ap.add_argument("--root", default=str(REPO_ROOT))
    ap.add_argument("--language", choices=["go", "java"], default=None)
    args = ap.parse_args()

    rows = collect_queries(Path(args.root))
    if args.language:
        rows = [r for r in rows if r["language"] == args.language]
    if args.format == "csv":
        out = csv_output(rows)
    elif args.format == "json":
        out = json_output(rows, Path(args.root))
    else:
        out = markdown_table(rows)

    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"Wrote {len(rows)} queries to {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
