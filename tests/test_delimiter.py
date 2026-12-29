import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "csv_tool.py"


class DelimiterTests(unittest.TestCase):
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

    def write_file(self, filename, content):
        (self.directory / filename).write_text(content, encoding="utf-8")

    def assert_summaries(self, args, filename, rows, names):
        """Check the text and JSON summaries produced by the same arguments."""
        with self.subTest(mode="text"):
            result = self.run_tool(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertEqual(
                result.stdout,
                f"File: {filename}\nRows: {rows}\nColumns: {len(names)}\n\n"
                "Column names:\n" + "".join(f"  - {name}\n" for name in names),
            )
        with self.subTest(mode="json"):
            result = self.run_tool(*args, "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertEqual(
                json.loads(result.stdout),
                {
                    "file": filename,
                    "rows": rows,
                    "columns": len(names),
                    "column_names": names,
                },
            )

    def test_semicolon(self):
        self.write_file(
            "employees.csv",
            "name;department;salary\n"
            "Alice;Engineering;95000,50\n"
            "Bob;Marketing;78000,00\n",
        )
        self.assert_summaries(
            ["--delimiter", ";", "employees.csv"],
            "employees.csv",
            2,
            ["name", "department", "salary"],
        )

    def test_tab(self):
        self.write_file(
            "inventory.tsv", "sku\tquantity\tlocation\nA\t2\tWest\nB\t4\tEast\n"
        )
        self.assert_summaries(
            ["--delimiter", "\t", "inventory.tsv"],
            "inventory.tsv",
            2,
            ["sku", "quantity", "location"],
        )

    def test_quoted_field_containing_delimiter(self):
        self.write_file(
            "contacts.csv",
            '"Last; First";notes, etc\n"Smith; Alice";"Hello;\nworld"\n',
        )
        self.assert_summaries(
            ["--delimiter", ";", "contacts.csv"],
            "contacts.csv",
            1,
            ["Last; First", "notes, etc"],
        )

    def test_default_is_comma(self):
        self.write_file("mixed.csv", "name;alias,city\nAlice;Al,Paris\n")
        for args in [["mixed.csv"], ["--delimiter", ",", "mixed.csv"]]:
            with self.subTest(args=args):
                self.assert_summaries(args, "mixed.csv", 1, ["name;alias", "city"])

    def test_invalid_delimiters(self):
        self.write_file("employees.csv", "name,department\nAlice,Engineering\n")
        for delimiter in ["", ";;", "\\t", '"', "\r", "\n"]:
            for flags in [[], ["--json"]]:
                with self.subTest(delimiter=delimiter, flags=flags):
                    result = self.run_tool(
                        "--delimiter", delimiter, "employees.csv", *flags
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("usage:", result.stderr.lower())
                    self.assertIn(
                        "argument --delimiter: must be exactly one character",
                        result.stderr,
                    )


if __name__ == "__main__":
    unittest.main()
