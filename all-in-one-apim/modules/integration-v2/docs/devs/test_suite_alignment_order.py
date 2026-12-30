"""Regression test for runner order diagnostic locations."""
import tempfile
import unittest
from pathlib import Path

import suite_alignment


class RunnerOrderTest(unittest.TestCase):
    def test_reports_actual_duplicate_occurrence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, d, ignore = root / "a.xml", root / "d.xml", root / "ignore"
            def suite(prefix, names):
                classes = "".join(f'<class name="{name}"/>\n' for name in names)
                return (f'<suite><test name="{prefix}Block"><parameter name="blockLabel" '
                        f'value="{ "distributed-" if prefix.endswith("Distributed-") else "" }label"/>'
                        f'<classes>\n{classes}</classes></test></suite>')
            a.write_text(suite("IntegrationV2-", ["A", "B", "A"]), encoding="utf-8")
            d.write_text(suite("IntegrationV2-Distributed-", ["A", "A", "B"]), encoding="utf-8")
            ignore.write_text("", encoding="utf-8")
            result = suite_alignment.validate(a, d, ignore)
            problems = [p for p in result.problems if "runner order differs" in p.message]
            self.assertEqual(len(problems), 1)
            self.assertEqual(problems[0].line, 3)


if __name__ == "__main__":
    unittest.main()
