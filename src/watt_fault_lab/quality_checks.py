"""Run the quality rules in sql/ on one file that is already loaded into Databricks.

Run: uv run --env-file .env python src/watt_fault_lab/quality_checks.py FILE_NAME
"""

import os
import sys
from dataclasses import dataclass

from databricks.sdk import WorkspaceClient

from watt_fault_lab.databricks_load import (
    REPOSITORY,
    LoadError,
    Totals,
    read_loaded_totals,
    run_sql,
)

RULES_FOLDER = REPOSITORY / "sql"

# Listed here and not searched for, so a rule file that goes missing is an error and not a pass.
RULE_NAMES = [
    "rule_1_amount_format",
    "rule_2_amount_size",
    "rule_3_duplicate_hours",
    "rule_4_missing_hours",
]


class CheckError(Exception):
    """The file could not be checked. This is not the same as a file that breaks a rule."""


@dataclass(frozen=True)
class CheckResult:
    source_file: str
    totals: Totals
    bad_rows: dict[str, int]  # rule name -> number of rows the rule returned

    @property
    def passed(self) -> bool:
        return not any(self.bad_rows.values())


def read_rules() -> dict[str, str]:
    """Return the SQL text of every rule by its name."""
    try:
        return {
            name: (RULES_FOLDER / f"{name}.sql").read_text(encoding="utf-8") for name in RULE_NAMES
        }
    except FileNotFoundError as error:
        raise CheckError(f"Rule file is missing: {error.filename}") from error


def check_file(client: WorkspaceClient, warehouse_id: str, source_file: str) -> CheckResult:
    rules = read_rules()

    # A rule returns no rows for a file that is not there, which would look like a pass.
    totals = read_loaded_totals(client, warehouse_id, source_file)
    if totals.rows == 0:
        raise CheckError(f"No rows are loaded for '{source_file}'. Check the file name.")

    bad_rows = {}
    for name, rule in rules.items():
        # Databricks counts, because it may send a long list of rows in several parts.
        # The line breaks keep a comment at the end of a rule from hiding the closing bracket.
        statement = f"SELECT count(*) FROM (\n{rule}\n)"
        [[count]] = run_sql(client, warehouse_id, statement, source_file)
        bad_rows[name] = int(count)
    return CheckResult(source_file, totals, bad_rows)


def print_result(result: CheckResult) -> None:
    print(f"{result.source_file}: {result.totals.rows} rows, {result.totals.kwh} kWh")
    for name, count in result.bad_rows.items():
        print(f"  {name}: {count} bad rows")


def main(arguments: list[str]) -> None:
    if len(arguments) != 1:
        sys.exit("Usage: quality_checks.py FILE_NAME")
    warehouse_id = os.environ.get("DATABRICKS_WAREHOUSE_ID")
    if not warehouse_id:
        sys.exit("DATABRICKS_WAREHOUSE_ID is missing. Run with: uv run --env-file .env")

    try:
        result = check_file(WorkspaceClient(), warehouse_id, arguments[0])
    except (LoadError, CheckError) as error:
        sys.exit(str(error))

    print_result(result)
    if not result.passed:
        sys.exit("FAILED: at least one rule found bad rows.")
    print("PASSED")


if __name__ == "__main__":
    main(sys.argv[1:])
