#!/usr/bin/env python3
"""Produce evidence-limited quality advice; optional local Ollama inference."""
import argparse
import json
import re
from pathlib import Path
import urllib.request

CATEGORIES = ("passed", "assertion", "infrastructure", "synchronization_or_locator", "unclassified", "skipped")
MODEL_URL = "http://127.0.0.1:11434/api/generate"
MAX_BYTES = 1_000_000

def read_json(path):
    with Path(path).open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Input exceeds size limit")
    return json.loads(data)

def normalize(summary):
    if not isinstance(summary, dict) or not isinstance(summary.get("counts"), dict):
        raise ValueError("Expected triage summary with counts")
    counts = summary["counts"]
    result = {}
    for key in ("total", *CATEGORIES):
        value = counts.get(key, 0)
        if type(value) is not int or not 0 <= value <= 1_000_000:
            raise ValueError("Invalid test count")
        result[key] = value
    if result["total"] != sum(result[k] for k in CATEGORIES):
        raise ValueError("Inconsistent test counts")
    malformed = summary.get("malformed_reports", 0)
    if type(malformed) is not int or not 0 <= malformed <= 1_000_000:
        raise ValueError("Invalid malformed report count")
    return {"counts": result, "malformed_reports": malformed}

def baseline(evidence):
    counts = evidence["counts"]
    hypotheses = []
    rules = [
        ("infrastructure", "Device/session or transport failure", "Check Appium server, emulator boot and session logs."),
        ("synchronization_or_locator", "Timing or locator mismatch", "Inspect waits, accessibility identifiers and screen evidence."),
        ("assertion", "Observed behavior differs from assertion", "Compare expected behavior with actual fixture state and test data."),
        ("unclassified", "Unclassified failure", "Review sanitized exception types and reproduce locally.")
    ]
    for category, hypothesis, check in rules:
        if counts[category]:
            hypotheses.append({"category": category, "hypothesis": hypothesis, "next_check": check})
    if not counts["total"] or evidence["malformed_reports"]:
        status = "incomplete_evidence"
    elif hypotheses:
        status = "failures_observed"
    elif not counts["passed"]:
        status = "no_executed_tests"
    else:
        status = "no_classified_failures"
    return {"status": status, "source": "deterministic", "evidence": evidence,
            "hypotheses": hypotheses, "limitations": "Aggregate counts cannot establish root cause or prove a test is flaky."}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Redirects are not allowed")

def request_local(model, evidence):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,79}", model):
        raise ValueError("Invalid local model name")
    payload = {
        "model": model,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0, "num_predict": 600},
        "system": ("You are a mobile test reliability analyst. Only infer tentative hypotheses from counts. "
                   "Never invent stack traces, logs, product bugs or exact causes. Do not request secrets or recommend disabling checks. "
                   "Return JSON with a hypotheses array of objects containing category, hypothesis, next_check. "
                   "Use only categories with nonzero failure counts. At most four entries."),
        "prompt": json.dumps(evidence, sort_keys=True)
    }
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    req = urllib.request.Request(MODEL_URL, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with opener.open(req, timeout=90) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("Model response too large")
    envelope = json.loads(body)
    return json.loads(envelope["response"])

def validate_advice(advice, evidence):
    if not isinstance(advice, dict) or not isinstance(advice.get("hypotheses"), list):
        raise ValueError("Model did not return a hypotheses array")
    rows = advice["hypotheses"]
    if not 1 <= len(rows) <= 4:
        raise ValueError("Invalid hypothesis count")
    result = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid hypothesis")
        category = row.get("category")
        if category not in ("assertion", "infrastructure", "synchronization_or_locator", "unclassified"):
            raise ValueError("Invalid category")
        if not evidence["counts"][category] or category in seen:
            raise ValueError("Category not supported by evidence or duplicated")
        seen.add(category)
        clean = {"category": category}
        for field in ("hypothesis", "next_check"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip() or len(value) > 500:
                raise ValueError("Invalid model text")
            clean[field] = value.strip()
        result.append(clean)
    return result

def analyze(summary, model=None, request=request_local):
    evidence = normalize(summary)
    result = baseline(evidence)
    if model and result["hypotheses"] and result["status"] != "incomplete_evidence":
        try:
            result["model_suggestions"] = validate_advice(request(model, evidence), evidence)
            result["source"] = "deterministic_with_local_model"
        except (OSError, ValueError, KeyError, TypeError) as exc:
            result["model_status"] = "unavailable_or_invalid"
            result["model_error_type"] = type(exc).__name__
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--model", help="Optional installed Ollama model; localhost only")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(read_json(args.summary), args.model)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
