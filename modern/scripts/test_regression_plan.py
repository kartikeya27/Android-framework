import unittest
from regression_plan import select

class RegressionPlanTest(unittest.TestCase):
    def test_documentation_advisory(self):
        result = select(["README.md"], "ios")
        self.assertEqual(result["recommended_suites"], ["reliability"])
    def test_ios_fixture_includes_both_automation_engines(self):
        result = select(["modern/native-ios/App/CommerceApp.swift"], "ios")
        self.assertIn("native-xcuitest", result["recommended_suites"])
        self.assertIn("commerce", result["recommended_suites"])
    def test_shared_espresso_source(self):
        result = select(["modern/app/src/main/Foo.kt"], "espresso")
        self.assertIn("compose", result["recommended_suites"])
        self.assertIn("http-contract", result["recommended_suites"])
    def test_unknown_and_build_paths_full(self):
        for path in ("old/src/Test.java", "modern/pom.xml", ".github/workflows/x.yml", "../secret"):
            self.assertEqual(select([path], "android")["mode"], "full")
    def test_empty_paths_and_mixed_history_full(self):
        self.assertEqual(select([], "android")["mode"], "full")
        self.assertEqual(select(["README.md"], "android", {"status": "history_available", "candidates": [1]})["mode"], "full")
    def test_history_unavailable(self):
        self.assertEqual(select(["README.md"], "android", {"status": "no_history"})["mode"], "full")

if __name__ == "__main__":
    unittest.main()
