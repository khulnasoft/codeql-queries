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
import shutil
import subprocess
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


def suite_files(root: Path):
    """Yield every .qls suite shipped inside a */src/ pack."""
    for qlpack in sorted(root.glob("*/src/qlpack.yml")):
        suite_dir = qlpack.parent / "codeql-suites"
        if suite_dir.is_dir():
            yield from sorted(suite_dir.glob("*.qls"))


def resolve_suite_with_codeql(suite: Path, root: Path):
    """Return the set of repo-relative .ql paths a suite resolves to, or None."""
    codeql = shutil.which("codeql")
    if not codeql:
        return None
    try:
        proc = subprocess.run(
            [codeql, "resolve", "queries", str(suite)],
            cwd=root, capture_output=True, text=True, timeout=120,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    queries = set()
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.endswith(".ql"):
            continue
        path = Path(line)
        if not path.is_absolute():
            path = root / path
        try:
            queries.add(str(path.resolve().relative_to(root.resolve())))
        except ValueError:
            continue
    return queries


def _scalar(value):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        return [v.strip().strip("'\"") for v in inner.split(",") if v.strip()] if inner else []
    return value.strip("'\"")


def _constraint_map(lines, start, block_indent):
    """Parse constraint lines indented deeper than block_indent.

    Returns (constraints, next_index). 'key: value' sets a scalar, 'key:'
    followed by '- item' lines builds a list.
    """
    constraints = {}
    last_key = None
    i = start
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        indent = len(line) - len(line.lstrip())
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if indent <= block_indent:
            break
        if stripped.startswith("- "):
            if last_key is not None:
                constraints.setdefault(last_key, [])
                if not isinstance(constraints[last_key], list):
                    constraints[last_key] = [constraints[last_key]]
                constraints[last_key].append(_scalar(stripped[2:]))
            i += 1
            continue
        if ":" in stripped:
            key, _, val = stripped.partition(":")
            key = key.strip()
            val = val.strip()
            last_key = key
            constraints[key] = _scalar(val) if val else []
        i += 1
    return constraints, i


def parse_suite(path: Path):
    """Minimal parser for the suite subset used in this repository.

    Returns (specs, includes, excludes); each spec has 'queries' and 'from'.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    specs, includes, excludes = [], [], []
    i = 0
    current_spec = None
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        indent = len(raw) - len(raw.lstrip())
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if stripped.startswith("- queries:"):
            current_spec = {"queries": _scalar(stripped.split(":", 1)[1]), "from": None}
            specs.append(current_spec)
            i += 1
            continue
        if stripped.startswith("from:") and current_spec is not None:
            current_spec["from"] = _scalar(stripped.split(":", 1)[1])
            i += 1
            continue
        if stripped == "- include:":
            constraints, i = _constraint_map(lines, i + 1, indent)
            includes.append(constraints)
            continue
        if stripped == "- exclude:":
            constraints, i = _constraint_map(lines, i + 1, indent)
            excludes.append(constraints)
            continue
        i += 1
    return specs, includes, excludes


def _match_value(actual, expected):
    if isinstance(expected, list):
        return any(_match_value(actual, e) for e in expected)
    if actual is None:
        return False
    actual = str(actual)
    if expected == "":
        return True
    return re.fullmatch(expected, actual) is not None or expected == actual


def _constraint_matches(meta, key, expected):
    if key == "tags contain":
        tags = set(meta.get("tags", "").split())
        values = expected if isinstance(expected, list) else [expected]
        return any(v in tags for v in values)
    if key == "tags contain all":
        tags = set(meta.get("tags", "").split())
        values = expected if isinstance(expected, list) else [expected]
        return all(v in tags for v in values)
    if key == "query path":
        values = expected if isinstance(expected, list) else [expected]
        qpath = meta.get("query", "")
        return any(re.search(v, qpath) for v in values)
    return _match_value(meta.get(key), expected)


def _constraints_pass(meta, constraints):
    return all(_constraint_matches(meta, k, v) for k, v in constraints.items())


def evaluate_suite(suite: Path, rows, root: Path):
    """Evaluate a suite's selectors against collected query metadata."""
    specs, includes, excludes = parse_suite(suite)
    pack_root = suite.parents[1]  # */src
    pack_names = {}
    for qlpack in root.glob("*/src/qlpack.yml"):
        for line in qlpack.read_text().splitlines():
            if line.startswith("name:"):
                pack_names[line.split(":", 1)[1].strip()] = qlpack.parent
                break
    selected = set()
    for spec in specs:
        base = pack_names.get(spec["from"], pack_root)
        query_dir = (base / spec["queries"]).resolve()
        for row in rows:
            qpath = (root / row["query"]).resolve()
            try:
                qpath.relative_to(query_dir)
            except ValueError:
                continue
            if includes and not any(_constraints_pass(row, c) for c in includes):
                continue
            if any(_constraints_pass(row, c) for c in excludes):
                continue
            selected.add(row["query"])
    return selected


def suite_memberships(rows, root: Path) -> dict[str, list[str]]:
    memberships = {r["query"]: [] for r in rows}
    for suite in suite_files(root):
        resolved = resolve_suite_with_codeql(suite, root)
        if resolved is None:
            resolved = evaluate_suite(suite, rows, root)
        for query in resolved:
            if query in memberships:
                memberships[query].append(suite.name)
    for query in memberships:
        memberships[query].sort()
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
