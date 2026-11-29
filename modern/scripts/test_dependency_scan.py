import unittest
from dependency_scan import inventory_maven, inventory_gradle, scan

class DependencyScanTest(unittest.TestCase):
    def test_resolved_transitive_maven_dependencies(self):
        tree = {"children": [{"groupId": "a", "artifactId": "b", "version": "1",
            "children": [{"groupId": "c", "artifactId": "d", "version": "2"}]}]}
        self.assertEqual(inventory_maven(tree), [("a:b", "1"), ("c:d", "2")])
    def test_gradle_inventory_deduplicates(self):
        self.assertEqual(inventory_gradle("a\tb\t1\na\tb\t1\n"), [("a:b", "1")])
    def test_known_vulnerability_is_reported(self):
        result = scan([("a:b", "1")], lambda _: [{"vulns": [{"id": "TEST-ONLY"}]}])
        self.assertEqual(result["status"], "vulnerabilities_found")
        self.assertEqual(result["findings"][0]["id"], "TEST-ONLY")
    def test_missing_or_incomplete_inventory_fails(self):
        with self.assertRaises(ValueError):
            scan([], lambda _: [])
        with self.assertRaises(ValueError):
            scan([("a:b", "1")], lambda _: [])

if __name__ == "__main__":
    unittest.main()
