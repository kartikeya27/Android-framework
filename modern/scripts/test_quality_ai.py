import unittest
from quality_ai import analyze

class QualityAiTest(unittest.TestCase):
    def test_rule_based_infrastructure(self):
        report = analyze({"counts": {"total": 2, "passed": 1, "infrastructure": 1}})
        self.assertEqual(report["status"], "failures_observed")
        self.assertEqual(report["hypotheses"][0]["category"], "infrastructure")
    def test_zero_results_not_success(self):
        self.assertEqual(analyze({"counts": {}})["status"], "incomplete_evidence")
    def test_all_skipped_not_success(self):
        self.assertEqual(analyze({"counts": {"total": 2, "skipped": 2}})["status"], "no_executed_tests")
    def test_inconsistent_counts_rejected(self):
        with self.assertRaises(ValueError):
            analyze({"counts": {"total": 2, "passed": 1}})
    def test_model_only_receives_aggregate_evidence(self):
        def fake(model, evidence):
            self.assertNotIn("raw_log", evidence)
            return {"hypotheses": [{"category": "assertion", "hypothesis": "Possible expectation mismatch", "next_check": "Reproduce on fixture"}]}
        result = analyze({"counts": {"total": 1, "assertion": 1}, "raw_log": "PRIVATE"}, "demo", fake)
        self.assertEqual(result["source"], "deterministic_with_local_model")
        self.assertNotIn("PRIVATE", str(result))
    def test_model_fallback(self):
        def fake(model, evidence):
            raise OSError("not reachable")
        result = analyze({"counts": {"total": 1, "assertion": 1}}, "demo", fake)
        self.assertEqual(result["source"], "deterministic")
        self.assertEqual(result["model_status"], "unavailable_or_invalid")
    def test_unsupported_model_category_rejected(self):
        result = analyze({"counts": {"total": 1, "assertion": 1}}, "demo",
            lambda *_: {"hypotheses": [{"category": "infrastructure", "hypothesis": "x", "next_check": "y"}]})
        self.assertNotIn("model_suggestions", result)

if __name__ == "__main__":
    unittest.main()
