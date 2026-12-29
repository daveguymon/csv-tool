# CSV Tool

Inspect a CSV file from the command line using Python 3.11 or later. No third-party packages are required.

## Usage

From the project root, pass a relative or absolute path to a UTF-8 CSV file.

```bash
python3 csv_tool.py path/to/file.csv
```

For JSON output, place `--json` before or after the file path. Both commands produce the same summary.

```bash
python3 csv_tool.py --json path/to/file.csv
python3 csv_tool.py path/to/file.csv --json
```

Values are separated by commas by default. For a file that uses another character, see [Delimiter](#delimiter).

## Example

Save the following as `employees.csv`.

```csv
name,department,salary
Alice,Engineering,95000
Bob,Marketing,78000
Carol,Finance,85000
```

Run the command.

```bash
python3 csv_tool.py employees.csv
```

Expected output

```text
File: employees.csv
Rows: 3
Columns: 3

Column names:
  - name
  - department
  - salary
```

`File` shows the filename without its directory. The first CSV record supplies the column names and determines the column count. Names appear in their original order. `Rows` counts all subsequent CSV records, so a header-only file reports zero rows. Quoted fields can contain the selected delimiter (a comma by default) and line breaks.

## Delimiter

Use `--delimiter` to set the character that separates values. The default is a comma. Quote a semicolon so that the shell does not treat it as the end of the command.

```bash
python3 csv_tool.py --delimiter ';' path/to/file.csv
```

For a tab-separated file, pass an actual tab character. In Bash or Zsh, write it as `$'\t'`.

```bash
python3 csv_tool.py --delimiter $'\t' path/to/file.tsv
```

The option also works with `--json`.

```bash
python3 csv_tool.py --delimiter ';' --json path/to/file.csv
```

The value must be exactly one character and cannot be a double quote, carriage return, or line feed. It is taken literally, so `'\t'` is two characters and is rejected. Invalid values produce a usage error and exit status 2.

## JSON output

```bash
python3 csv_tool.py --json employees.csv
```

On success, the command writes one JSON object to standard output and leaves standard error empty.

```json
{
  "file": "employees.csv",
  "rows": 3,
  "columns": 3,
  "column_names": ["name", "department", "salary"]
}
```

| Field | Type | Meaning |
| --- | --- | --- |
| `file` | string | Filename without its directory |
| `rows` | integer | Number of CSV records after the header |
| `columns` | integer | Number of fields in the header |
| `column_names` | array of strings | Header names in their original order |

The summary excludes row data.

## Exit codes

The command returns 0 on success. In both output modes, an empty, missing, or unreadable file leaves standard output empty, writes a plain-text error to standard error, and returns 1. Omitting the file path or passing an invalid `--delimiter` value produces a plain-text usage error on standard error and returns 2.

## Tests

Run the test suite from the project root.

```bash
python3 -m unittest discover -s tests
```
