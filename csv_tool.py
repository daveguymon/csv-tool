"""Display a summary of a CSV file."""

import argparse
import csv
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Display a CSV file summary.")
    parser.add_argument("file", type=Path, help="Path to a CSV file")
    parser.add_argument("--json", action="store_true", help="Print the summary as JSON")
    parser.add_argument(
        "--delimiter",
        default=",",
        help="Single character that separates values (default: comma)",
    )
    args = parser.parse_args()
    path = args.file

    if len(args.delimiter) != 1 or args.delimiter in '"\r\n':
        parser.error(
            "argument --delimiter: must be exactly one character, "
            "and not a double quote or line break"
        )

    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, delimiter=args.delimiter)
            header = next(reader, None)
            if header is None:
                print(f"Error: {path} is empty.", file=sys.stderr)
                return 1
            row_count = sum(1 for _ in reader)
    except FileNotFoundError:
        print(f"Error: File not found: {path}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError, csv.Error) as error:
        print(f"Error: Cannot read {path}: {error}", file=sys.stderr)
        return 1

    if args.json:
        summary = {
            "file": path.name,
            "rows": row_count,
            "columns": len(header),
            "column_names": header,
        }
        print(json.dumps(summary))
        return 0

    print(f"File: {path.name}")
    print(f"Rows: {row_count}")
    print(f"Columns: {len(header)}")
    print()
    print("Column names:")
    for name in header:
        print(f"  - {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
