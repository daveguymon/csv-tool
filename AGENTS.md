# CSV Tool

## Project purpose

CSV Tool is a command-line application that allows users to
inspect and analyze CSV files without opening a spreadsheet
application.

The application should be simple, predictable, and easy to use.

## Technology

- Python 3.11 or later.
- Use the Python standard library.
- Use the built-in csv module for CSV processing.
- Use unittest for automated testing.

## Project structure

- csv_tool.py is the application entry point.
- tests/ contains automated tests.

## Development conventions

- Favor simple, readable implementations.
- Avoid unnecessary abstractions.
- Do not introduce third-party dependencies without approval.
- Preserve existing command-line behavior unless a feature
  explicitly requires a change.
- Provide clear error messages for invalid input.

## Testing expectations

- Include automated tests for every new feature.
- Cover normal usage, edge cases, and error conditions.
- Run tests using:

  python3 -m unittest discover -s tests

## Documentation

- Keep the README current when user-facing behavior changes.