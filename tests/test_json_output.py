import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "csv_tool.py"


class JsonOutputTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name).resolve()

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.directory,
            capture_output=True,
            text=True,
            timeout=5,
        )

    def assert_json_summary(self, result, filename, rows, names):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        summary = json.loads(result.stdout)
        self.assertIs(type(summary), dict)
        self.assertEqual(set(summary), {"file", "rows", "columns", "column_names"})
        self.assertIs(type(summary["file"]), str)
        self.assertIs(type(summary["rows"]), int)
        self.assertIs(type(summary["columns"]), int)
        self.assertIs(type(summary["column_names"]), list)
        for name in summary["column_names"]:
            self.assertIs(type(name), str)
        self.assertEqual(summary["file"], filename)
        self.assertEqual(summary["rows"], rows)
        self.assertEqual(summary["columns"], len(names))
        self.assertEqual(summary["column_names"], names)

    def test_employees_example_and_flag_placement(self):
        path = self.directory / "employees.csv"
        path.write_text(
            "name,department,salary\n"
            "Alice,Engineering,95000\n"
            "Bob,Marketing,78000\n"
            "Carol,Finance,85000\n",
            encoding="utf-8",
        )
        for args in [("--json", path.name), (path.name, "--json")]:
            with self.subTest(args=args):
                self.assert_json_summary(
                    self.run_tool(*args),
                    "employees.csv",
                    3,
                    ["name", "department", "salary"],
                )

    def test_header_only_absolute_path(self):
        path = self.directory / "header only.csv"
        path.write_text("zeta,alpha", encoding="utf-8")
        self.assert_json_summary(
            self.run_tool("--json", path), path.name, 0, ["zeta", "alpha"]
        )

    def test_quoted_headers_and_multiline_record(self):
        path = self.directory / "contacts.csv"
        path.write_text(
            '"Last, First","Preferred ""name"""\n'
            '"Smith, Alice","Alice\nSmith"\n',
            encoding="utf-8",
        )
        self.assert_json_summary(
            self.run_tool(path, "--json"),
            path.name,
            1,
            ["Last, First", 'Preferred "name"'],
        )

    def test_file_errors_match_text_mode(self):
        (self.directory / "empty.csv").touch()
        (self.directory / "invalid.csv").write_bytes(b"name\n\xff\n")
        for filename in ["empty.csv", "missing.csv", "invalid.csv"]:
            with self.subTest(filename=filename):
                default = self.run_tool(filename)
                result = self.run_tool("--json", filename)
                self.assertEqual(default.returncode, 1)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(default.stdout, "")
                self.assertEqual(result.stdout, "")
                self.assertTrue(default.stderr)
                self.assertEqual(result.stderr, default.stderr)

    def test_missing_required_path(self):
        for args in [(), ("--json",)]:
            with self.subTest(args=args):
                result = self.run_tool(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("usage:", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
