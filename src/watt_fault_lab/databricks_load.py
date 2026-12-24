"""Load one made-up Datahub export file into Databricks and check that all of it arrived.

Run: uv run --env-file .env python src/watt_fault_lab/databricks_load.py FILE
"""

import csv
import io
import os
import re
import sys
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import AlreadyExists
from databricks.sdk.service.sql import (
    ExecuteStatementRequestOnWaitTimeout,
    StatementParameterListItem,
    StatementState,
)

REPOSITORY = Path(__file__).resolve().parents[2]
SCHEMA = "workspace.watt_fault_lab"
VOLUME_FOLDER = "/Volumes/workspace/watt_fault_lab/raw_files"

# Python and Databricks accept different odd numbers (NaN, 1_2, 1e3), so both sides use this rule:
# up to 12 digits, then up to 6 decimals after a comma or a point. That fits DECIMAL(18, 6).
READABLE_AMOUNT = "^-?[0-9]{1,12}([.,][0-9]{1,6})?$"

# Every column is text, so a faulty value is not changed or rejected. Empty fields become NULL.
SETUP_STATEMENTS = [
    f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}",
    f"CREATE VOLUME IF NOT EXISTS {SCHEMA}.raw_files",
    f"""CREATE TABLE IF NOT EXISTS {SCHEMA}.readings_raw (
        source_file STRING, metering_point STRING, product_type STRING, resolution STRING,
        unit STRING, reading_type STRING, start_time STRING, amount STRING, quality STRING
    )""",
]

TOTALS_STATEMENT = f"""
    WITH amounts AS (
        SELECT CASE WHEN amount RLIKE '{READABLE_AMOUNT}'
                    THEN try_cast(replace(amount, ',', '.') AS DECIMAL(18, 6)) END AS kwh
        FROM {SCHEMA}.readings_raw
        WHERE source_file = :source_file
    )
    SELECT count(*), coalesce(sum(kwh), 0), count_if(kwh IS NULL) FROM amounts
"""


class LoadError(Exception):
    """The file was not loaded, or not all of it arrived."""


@dataclass(frozen=True)
class Totals:
    rows: int
    kwh: Decimal
    unreadable: int  # rows whose amount is not a number; they are not part of kwh


def read_local_totals(content: bytes) -> Totals:
    rows = 0
    unreadable = 0
    kwh = Decimal(0)
    text = io.StringIO(content.decode("utf-8"), newline="")
    for row in csv.DictReader(text, delimiter=";"):
        rows += 1
        amount = row["Määrä"] or ""
        if re.fullmatch(READABLE_AMOUNT, amount):
            kwh += Decimal(amount.replace(",", "."))
        else:
            unreadable += 1
    return Totals(rows, kwh, unreadable)


def insert_statement(file_name: str) -> str:
    # The path is written into the SQL text, so only plain file names are allowed.
    if not re.fullmatch(r"[A-Za-z0-9_-]+\.csv", file_name):
        raise LoadError(
            f"File name may only have letters, digits, _ and - before .csv: {file_name}"
        )
    return f"""
        INSERT INTO {SCHEMA}.readings_raw
        SELECT :source_file, `Mittauspisteen tunnus`, `Tuotteen tyyppi`, `Resoluutio`,
               `Yksikkötyyppi`, `Lukeman tyyppi`, `Alkuaika`, `Määrä`, `Laatu`
        FROM read_files('{VOLUME_FOLDER}/{file_name}', format => 'csv', sep => ';',
                        header => true, encoding => 'UTF-8', inferColumnTypes => false)
    """


def run_sql(
    client: WorkspaceClient, warehouse_id: str, statement: str, source_file: str | None = None
) -> list[list[str]]:
    """Run one statement and return its rows. Databricks sends every value as text."""
    parameters = None
    if source_file is not None:
        parameters = [StatementParameterListItem(name="source_file", value=source_file)]
    response = client.statement_execution.execute_statement(
        statement,
        warehouse_id,
        parameters=parameters,
        wait_timeout="50s",  # the longest wait the API allows
        on_wait_timeout=ExecuteStatementRequestOnWaitTimeout.CANCEL,
    )
    status = response.status
    if status is None or status.state is not StatementState.SUCCEEDED:
        state = status.state.value if status and status.state else "unknown state"
        reason = status.error.message if status and status.error else "no reason given"
        raise LoadError(f"Databricks statement ended as {state}: {reason}")
    if response.result is None or response.result.data_array is None:
        return []
    return response.result.data_array


def read_loaded_totals(client: WorkspaceClient, warehouse_id: str, source_file: str) -> Totals:
    """Return the totals of one file in readings_raw. A file that is not there has 0 rows."""
    [[rows, kwh, unreadable]] = run_sql(client, warehouse_id, TOTALS_STATEMENT, source_file)
    return Totals(int(rows), Decimal(kwh), int(unreadable))


def load_file(client: WorkspaceClient, warehouse_id: str, path: Path) -> Totals:
    """Upload the file, copy it into readings_raw and compare the totals with the local file."""
    path = path.resolve()
    # Real electricity data is kept outside the repository and must never be uploaded.
    if not path.is_relative_to(REPOSITORY):
        raise LoadError("Only made-up files inside this repository may be uploaded.")
    insert = insert_statement(path.name)
    content = path.read_bytes()  # read once, so the checked and the uploaded bytes are the same
    local = read_local_totals(content)

    # Setup runs before the upload, so a wrong key or a stopped warehouse fails before data is sent.
    for statement in SETUP_STATEMENTS:
        run_sql(client, warehouse_id, statement)

    # Each file name is loaded once. This prevents overwritten files and duplicate rows.
    try:
        client.files.upload(f"{VOLUME_FOLDER}/{path.name}", io.BytesIO(content), overwrite=False)
    except AlreadyExists as error:
        raise LoadError(
            f"{path.name} was uploaded before. Give a changed file a new name. "
            f"To check this one again, use: pipeline.py --loaded {path.name}"
        ) from error

    run_sql(client, warehouse_id, insert, source_file=path.name)

    remote = read_loaded_totals(client, warehouse_id, path.name)
    if remote != local:
        raise LoadError(f"Totals differ. Local file: {local}. Databricks: {remote}")
    return remote


def main(arguments: list[str]) -> None:
    if len(arguments) != 1:
        sys.exit("Usage: databricks_load.py FILE")
    path = Path(arguments[0])
    warehouse_id = os.environ.get("DATABRICKS_WAREHOUSE_ID")
    if not warehouse_id:
        sys.exit("DATABRICKS_WAREHOUSE_ID is missing. Run with: uv run --env-file .env")

    try:
        # WorkspaceClient reads DATABRICKS_HOST and DATABRICKS_TOKEN itself.
        totals = load_file(WorkspaceClient(), warehouse_id, path)
    except LoadError as error:
        sys.exit(str(error))
    print(f"Loaded {path.name}: {totals.rows} rows, {totals.kwh} kWh, same as the local file.")
    print(f"Rows with an unreadable amount: {totals.unreadable}")


if __name__ == "__main__":
    main(sys.argv[1:])
