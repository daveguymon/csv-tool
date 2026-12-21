"""Display a summary of a CSV file."""

import argparse
import csv
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Display a CSV file summary.")
    parser.add_argument("file", type=Path, help="Path to a CSV file")
    path = parser.parse_args().file

    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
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
