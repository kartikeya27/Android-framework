#!/usr/bin/env python3
"""Scan resolved public Maven coordinates using the OSV batch API."""
import argparse
import json
from pathlib import Path
import urllib.request

OSV_URL = "https://api.osv.dev/v1/querybatch"

def inventory_maven(tree):
    result = set()
    def visit(node):
        result.add((node["groupId"] + ":" + node["artifactId"], node["version"]))
        for child in node.get("children", []):
            visit(child)
    for child in tree.get("children", []):
        visit(child)
    return sorted(result)

def inventory_gradle(text):
    result = set()
    for line in text.splitlines():
        if line.strip():
            group, artifact, version = line.split("\t")
            result.add((group + ":" + artifact, version))
    return sorted(result)

def query_osv(packages):
    request = urllib.request.Request(OSV_URL, data=json.dumps({
        "queries": [{"package": {"name": name, "ecosystem": "Maven"}, "version": version}
                    for name, version in packages]}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)["results"]

def scan(packages, query=query_osv):
    if not packages:
        raise ValueError("Resolved dependency inventory is empty; refusing an unverified scan")
    findings = []
    for start in range(0, len(packages), 100):
        batch = packages[start:start + 100]
        results = query(batch)
        if len(results) != len(batch):
            raise ValueError("OSV response does not match the submitted inventory")
        for (name, version), result in zip(batch, results):
            if "next_page_token" in result:
                raise ValueError("OSV returned an incomplete paginated result")
            for vuln in result.get("vulns", []):
                findings.append({"package": name, "version": version, "id": vuln["id"]})
    return {"packages_scanned": len(packages), "findings": findings,
            "status": "vulnerabilities_found" if findings else "no_known_vulnerabilities"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--format", choices=["maven", "gradle"], required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.inventory.read_text(encoding="utf-8")
    packages = inventory_maven(json.loads(raw)) if args.format == "maven" else inventory_gradle(raw)
    result = scan(packages)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Scanned {result['packages_scanned']} packages; {len(result['findings'])} known findings")
    raise SystemExit(1 if result["findings"] else 0)
