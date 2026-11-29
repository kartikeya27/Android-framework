#!/usr/bin/env python3
"""Summarize JUnit XML without copying failure messages or device data."""
import argparse
import json
import pathlib
import xml.etree.ElementTree as ET
from collections import Counter

def classify(kind, error_type):
    name = error_type.lower()
    if kind == "skipped":
        return "skipped"
    if any(x in name for x in ("sessionnotcreated", "unreachablebrowser", "connectexception")):
        return "infrastructure"
    if any(x in name for x in ("timeout", "nosuchelement", "staleelement", "elementnotinteractable")):
        return "synchronization_or_locator"
    if "assert" in name or kind == "failure" and not name:
        return "assertion"
    return "unclassified"

def canonical_reports(paths):
    """Prefer Surefire aggregate XML over duplicate TestNG class reports."""
    files = sorted({p for root in paths for p in pathlib.Path(root).rglob("TEST-*.xml")})
    aggregate_dirs = {p.parent for p in files if p.name == "TEST-TestSuite.xml"}
    return [p for p in files if not any(
        p.is_relative_to(folder / "junitreports") for folder in aggregate_dirs
    )]

def summarize(paths):
    counts = Counter()
    files = canonical_reports(paths)
    malformed = 0
    for path in files:
        try:
            tree = ET.parse(path)
        except (ET.ParseError, OSError):
            malformed += 1
            continue
        for case in tree.iter("testcase"):
            counts["total"] += 1
            result = next((child for child in case if child.tag in ("error", "failure", "skipped")), None)
            if result is None:
                counts["passed"] += 1
            else:
                counts[classify(result.tag, result.get("type", ""))] += 1
    return {"report_files": len(files), "malformed_reports": malformed,
            "status": "no_test_results" if not counts["total"] else "results_available",
            "counts": dict(sorted(counts.items()))}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="+")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = pathlib.Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summarize(args.roots), indent=2) + "\n", encoding="utf-8")
