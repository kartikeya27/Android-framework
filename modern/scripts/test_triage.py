import pathlib
import tempfile
import unittest
from triage import classify, summarize

class TriageTest(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(classify("error", "org.openqa.selenium.TimeoutException"), "synchronization_or_locator")
        self.assertEqual(classify("error", "SessionNotCreatedException"), "infrastructure")
        self.assertEqual(classify("failure", "AssertionError"), "assertion")
        self.assertEqual(classify("skipped", ""), "skipped")

    def test_summarizes_without_sensitive_messages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "TEST-demo.xml").write_text(
                '<testsuite><testcase/><testcase><failure type="AssertionError">private</failure></testcase>'
                '<testcase><skipped/></testcase></testsuite>', encoding="utf-8")
            result = summarize([root])
            self.assertEqual(result["counts"], {"assertion": 1, "passed": 1, "skipped": 1, "total": 3})
            self.assertNotIn("private", str(result))

    def test_empty_and_malformed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "TEST-bad.xml").write_text("<broken", encoding="utf-8")
            result = summarize([root])
            self.assertEqual(result["malformed_reports"], 1)
            self.assertEqual(result["status"], "no_test_results")

if __name__ == "__main__":
    unittest.main()
