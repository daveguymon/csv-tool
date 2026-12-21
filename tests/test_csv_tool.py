import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "csv_tool.py"


class CsvToolTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.directory,
            capture_output=True,
            text=True,
            timeout=5,
        )

    def assert_summary(self, result, expected):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, expected)

    def test_employees_example(self):
        path = self.directory / "employees.csv"
        path.write_text(
            "name,department,salary\n"
            "Alice,Engineering,95000\n"
            "Bob,Marketing,78000\n"
            "Carol,Finance,85000\n",
            encoding="utf-8",
        )
        self.assert_summary(
            self.run_tool("employees.csv"),
            "File: employees.csv\nRows: 3\nColumns: 3\n\n"
            "Column names:\n  - name\n  - department\n  - salary\n",
        )

    def test_absolute_path_and_header_order(self):
        path = self.directory / "inventory list.csv"
        path.write_text("sku,quantity,location\nA,2,West\nB,4,East\n", encoding="utf-8")
        self.assert_summary(
            self.run_tool(path),
            "File: inventory list.csv\nRows: 2\nColumns: 3\n\n"
            "Column names:\n  - sku\n  - quantity\n  - location\n",
        )

    def test_header_only(self):
        path = self.directory / "header.csv"
        path.write_text("zeta,alpha", encoding="utf-8")
        self.assert_summary(
            self.run_tool(path),
            "File: header.csv\nRows: 0\nColumns: 2\n\n"
            "Column names:\n  - zeta\n  - alpha\n",
        )

    def test_quoted_commas_and_multiline_record(self):
        path = self.directory / "contacts.csv"
        path.write_text(
            '"Last, First",notes\n"Smith, Alice","Hello,\nworld"\n',
            encoding="utf-8",
        )
        self.assert_summary(
            self.run_tool(path),
            "File: contacts.csv\nRows: 1\nColumns: 2\n\n"
            "Column names:\n  - Last, First\n  - notes\n",
        )

    def test_empty_file(self):
        path = self.directory / "empty.csv"
        path.touch()
        result = self.run_tool(path)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("is empty", result.stderr.lower())

    def test_missing_file(self):
        result = self.run_tool("missing.csv")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("not found", result.stderr.lower())
        self.assertIn("missing.csv", result.stderr)

    def test_unreadable_input(self):
        path = self.directory / "invalid.csv"
        path.write_bytes(b"name\n\xff\n")
        result = self.run_tool(path)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("Cannot read", result.stderr)
        self.assertIn("invalid.csv", result.stderr)

    def test_required_path(self):
        result = self.run_tool()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("usage:", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
