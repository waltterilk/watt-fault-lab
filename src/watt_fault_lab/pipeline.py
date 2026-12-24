"""Load one made-up file into Databricks, check it and save the result in PostgreSQL.

Run: uv run --env-file .env python src/watt_fault_lab/pipeline.py FILE
A file name loads only once. For a file that is loaded already, use --loaded FILE_NAME instead.
"""

import argparse
import os
import sys
from pathlib import Path

import psycopg
from databricks.sdk import WorkspaceClient

from watt_fault_lab.databricks_load import LoadError, load_file
from watt_fault_lab.quality_checks import CheckError, CheckResult, check_file, print_result
from watt_fault_lab.results_store import StoreError, connect, create_tables, save_result


def load_and_check(client: WorkspaceClient, warehouse_id: str, file: Path) -> CheckResult:
    file = file.resolve()  # the real name, even if it was typed in other upper or lower case
    loaded = load_file(client, warehouse_id, file)
    print(f"Loaded {file.name}: {loaded.rows} rows, {loaded.kwh} kWh, same as the local file.")
    print(f"If a later step fails, run the same command with: --loaded {file.name}")

    result = check_file(client, warehouse_id, file.name)
    if result.totals != loaded:
        raise CheckError(f"Totals changed after the load. Then: {loaded}. Now: {result.totals}")
    return result


def main(arguments: list[str]) -> None:
    parser = argparse.ArgumentParser(description="Load a file, check it and save the result.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("file", metavar="FILE", type=Path, nargs="?", help="a new file")
    source.add_argument("--loaded", metavar="FILE_NAME", help="a file that is loaded already")
    options = parser.parse_args(arguments)
    if options.file and not options.file.is_file():
        parser.error(f"there is no file {options.file}")
    warehouse_id = os.environ.get("DATABRICKS_WAREHOUSE_ID")
    if not warehouse_id:
        sys.exit("DATABRICKS_WAREHOUSE_ID is missing. Run with: uv run --env-file .env")

    try:
        # PostgreSQL comes first: if it is stopped, the file name is not used up in Databricks.
        with connect() as connection:
            create_tables(connection)
            client = WorkspaceClient()
            if options.file:
                result = load_and_check(client, warehouse_id, options.file)
            else:
                result = check_file(client, warehouse_id, options.loaded)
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
