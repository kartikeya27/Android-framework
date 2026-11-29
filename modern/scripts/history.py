#!/usr/bin/env python3
"""Detect mixed outcomes across distinct runs of the same device environment."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

def report(root):
    candidates = []
    observed = 0
    malformed = 0
    if not root.exists():
        return {"status": "no_history", "observed_test_environments": 0, "malformed_reports": 0, "candidates": []}
    for env in sorted(p for p in root.iterdir() if p.is_dir()):
        histories = collections.defaultdict(dict)
        for run in sorted(p for p in env.iterdir() if p.is_dir()):
            outcomes = collections.defaultdict(set)
            for xml in run.rglob("TEST-*.xml"):
                try:
                    tree = ET.parse(xml)
                except (ET.ParseError, OSError):
                    malformed += 1
                    continue
                for case in tree.iter("testcase"):
                    if case.find("skipped") is not None:
                        continue
                    key = case.get("classname", "") + "::" + case.get("name", "")
                    if not case.get("name"):
                        continue
                    outcome = "fail" if case.find("failure") is not None or case.find("error") is not None else "pass"
                    outcomes[key].add(outcome)
            for key, values in outcomes.items():
                # Conflicting duplicates cannot be assigned a single outcome.
                if len(values) == 1:
                    histories[key][run.name] = next(iter(values))
        for key, runs in histories.items():
            observed += 1
            values = collections.Counter(runs.values())
            if values["pass"] and values["fail"]:
                candidates.append({"environment": env.name, "test_id": hashlib.sha256(key.encode()).hexdigest()[:16],
                                   "test_class": key.split("::", 1)[0],
                                   "passes": values["pass"], "failures": values["fail"],
                                   "runs": len(runs)})
    return {"status": "history_available" if observed else "no_history",
            "observed_test_environments": observed, "malformed_reports": malformed,
            "candidates": sorted(candidates, key=lambda x: (x["environment"], x["test_id"]))}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report(args.root), indent=2) + "\n", encoding="utf-8")
