"""Check one file that is already loaded into Databricks and save the result in PostgreSQL.

Run: uv run --env-file .env python src/watt_fault_lab/pipeline.py --loaded FILE_NAME
"""

import argparse
import os
import sys

import psycopg
from databricks.sdk import WorkspaceClient

from watt_fault_lab.databricks_load import LoadError
from watt_fault_lab.quality_checks import CheckError, check_file, print_result
from watt_fault_lab.results_store import StoreError, connect, create_tables, save_result


def main(arguments: list[str]) -> None:
    parser = argparse.ArgumentParser(description="Check a loaded file and save the result.")
    parser.add_argument("--loaded", metavar="FILE_NAME", required=True)
    options = parser.parse_args(arguments)
    warehouse_id = os.environ.get("DATABRICKS_WAREHOUSE_ID")
    if not warehouse_id:
        sys.exit("DATABRICKS_WAREHOUSE_ID is missing. Run with: uv run --env-file .env")

    try:
        # PostgreSQL comes first, so a stopped database is noticed before Databricks does any work.
        with connect() as connection:
            create_tables(connection)
            result = check_file(WorkspaceClient(), warehouse_id, options.loaded)
            run_id = save_result(connection, result)
    except (LoadError, CheckError, StoreError, psycopg.Error) as error:
        sys.exit(f"Nothing was saved. {error}")

    print_result(result)
    print(f"Saved in PostgreSQL as run {run_id}.")
    if not result.passed:
        sys.exit("FAILED: at least one rule found bad rows.")
    print("PASSED")


if __name__ == "__main__":
    main(sys.argv[1:])
