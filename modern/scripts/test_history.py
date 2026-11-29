import pathlib
import tempfile
import unittest
from history import report

class HistoryTest(unittest.TestCase):
    def put(self, root, env, run, state, name="example"):
        folder = root / env / run
        folder.mkdir(parents=True, exist_ok=True)
        child = {"pass": "", "fail": "<failure/>", "skip": "<skipped/>"}[state]
        (folder / "TEST-demo.xml").write_text(
            f'<testsuite><testcase classname="Demo" name="{name}">{child}</testcase></testsuite>')
    def test_mixed_results_same_device(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            self.put(root, "api35", "1", "pass")
            self.put(root, "api35", "2", "fail")
            self.put(root, "api35", "3", "skip")
            result = report(root)
            self.assertEqual(len(result["candidates"]), 1)
            self.assertEqual(result["candidates"][0]["runs"], 2)
    def test_different_devices_not_flaky(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            self.put(root, "api34", "1", "pass")
            self.put(root, "api35", "2", "fail")
            self.assertEqual(report(root)["candidates"], [])
    def test_no_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(report(pathlib.Path(tmp))["status"], "no_history")

if __name__ == "__main__":
    unittest.main()
