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

    def test_surefire_aggregate_not_counted_twice(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            duplicate = root / "junitreports"
            duplicate.mkdir()
            xml = '<testsuite><testcase classname="Demo" name="sample"/></testsuite>'
            (root / "TEST-TestSuite.xml").write_text(xml)
            (duplicate / "TEST-Demo.xml").write_text(xml)
            result = summarize([root])
            self.assertEqual(result["counts"]["total"], 1)
            self.assertEqual(result["report_files"], 1)

    def test_independent_suites_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            for name in ("A", "B"):
                (root / ("TEST-" + name + ".xml")).write_text('<testsuite><testcase/></testsuite>')
            self.assertEqual(summarize([root])["counts"]["total"], 2)

if __name__ == "__main__":
    unittest.main()
