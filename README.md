# CSV Tool

Inspect a CSV file from the command line using Python 3.11 or later. No third-party packages are required.

## Usage

From the project root, pass a relative or absolute path to a UTF-8 CSV file.

```bash
python3 csv_tool.py path/to/file.csv
```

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

`File` shows the filename without its directory. The first CSV record supplies the column names and determines the column count. Names appear in their original order. `Rows` counts all subsequent CSV records, so a header-only file reports zero rows. Quoted fields can contain commas and line breaks.

## Exit codes

The command returns 0 on success. An empty, missing, or unreadable file produces an error on standard error and a nonzero exit code. Omitting the file path also produces a usage error.

## Tests

Run the test suite from the project root.

```bash
python3 -m unittest discover -s tests
```
