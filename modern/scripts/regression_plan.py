#!/usr/bin/env python3
"""Conservative regression recommendations. Never changes CI execution."""
import argparse
import json
import subprocess
from pathlib import Path, PurePosixPath

def select(paths, platform, history=None):
    all_suites = {
        "android": {"framework", "device-smoke", "commerce", "security", "reliability"},
        "ios": {"framework", "device-smoke", "commerce", "native-xcuitest", "security", "reliability"},
        "espresso": {"unit", "espresso", "compose", "http-contract", "security", "reliability"}
    }[platform]
    selected = {"reliability"}
    reasons = []
    full = not paths
    for raw in paths:
        p = PurePosixPath(raw)
        if p.is_absolute() or ".." in p.parts:
            full = True
            reasons.append("Unrecognized path format")
        elif raw == "README.md" or raw.startswith("modern/docs/"):
            reasons.append("Documentation change")
        elif raw.startswith(".github/") or raw.endswith(("pom.xml", ".gradle", ".gradle.kts", "gradle.properties", "AndroidManifest.xml")):
            full = True
            reasons.append("Build, manifest or CI configuration changed")
        elif raw.startswith("modern/scripts/"):
            selected.add("reliability")
            reasons.append("Quality tooling changed")
            if "dependency" in raw or "security" in raw:
                selected.add("security")
            if "run-" in raw:
                full = True
        elif platform in ("android", "ios") and raw.startswith("modern/src/test/java/mobile/"):
            selected.update({"framework", "device-smoke", "commerce"})
            reasons.append("Shared Appium framework changed")
        elif platform == "android" and raw.startswith("modern/fixture/"):
            selected.update({"device-smoke", "commerce"})
            reasons.append("Android fixture changed")
        elif platform == "ios" and raw.startswith("modern/native-ios/"):
            selected.update({"commerce", "device-smoke", "native-xcuitest"})
            reasons.append("SwiftUI fixture or native tests changed")
        elif platform == "espresso" and raw.startswith("modern/app/src/"):
            selected.update({"unit", "espresso", "compose", "http-contract"})
            reasons.append("Android application or test source changed")
        else:
            full = True
            reasons.append("Unmapped or historical source changed")
    if history is not None:
        if not isinstance(history, dict) or history.get("status") != "history_available" or history.get("malformed_reports", 0):
            full = True
            reasons.append("Historical evidence unavailable or incomplete")
        elif history.get("candidates"):
            full = True
            reasons.append("Mixed historical outcomes require full regression")
    if full:
        selected = set(all_suites)
    return {"platform": platform, "mode": "full" if selected == all_suites else "targeted_advisory",
            "recommended_suites": sorted(selected), "reasons": sorted(set(reasons)),
            "limitations": "Advisory only; mandatory CI remains unchanged. Unknown paths, renames and missing evidence should not reduce coverage."}

def changed_paths(base, head):
    # NUL delimiters preserve filenames. Disable rename detection to include old and new paths.
    output = subprocess.check_output(["git", "diff", "--no-renames", "--name-only", "-z", base, head, "--"])
    return [p.decode("utf-8", errors="replace") for p in output.split(b"\0") if p]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", required=True, choices=["android", "ios", "espresso"])
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--history", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        # Resolve only commit references, avoiding option injection into git.
        base, head = [subprocess.check_output(["git", "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"], text=True).strip()
                      for ref in (args.base, args.head)]
        paths = changed_paths(base, head)
    except subprocess.CalledProcessError:
        paths = []
    history = json.loads(args.history.read_text()) if args.history else None
    result = select(paths, args.platform, history)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
