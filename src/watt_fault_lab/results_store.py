"""Save the results of the quality rules in PostgreSQL and read them back."""

import os

import psycopg

from watt_fault_lab.databricks_load import REPOSITORY, Totals
from watt_fault_lab.quality_checks import CheckResult

TABLES_FILE = REPOSITORY / "sql" / "results_tables.sql"


class StoreError(Exception):
    """The result was not saved."""


def connect() -> psycopg.Connection:
    """Connect with the PG... settings from .env, which psycopg reads itself."""
    if not os.environ.get("PGPASSWORD"):
        raise StoreError("PGPASSWORD is missing. Run with: uv run --env-file .env")
    try:
        # autocommit: a change is saved at once, except inside a transaction() block.
        return psycopg.connect(autocommit=True, connect_timeout=10)
    except psycopg.OperationalError as error:
        raise StoreError(
            f"PostgreSQL does not answer. Start it with: docker compose up -d --wait\n{error}"
        ) from error


def create_tables(connection: psycopg.Connection) -> None:
    connection.execute(TABLES_FILE.read_bytes())


def save_result(connection: psycopg.Connection, result: CheckResult) -> int:
    """Save one result and return its run number. Saves all of it or nothing."""
    with connection.transaction():
        row = connection.execute(
            """INSERT INTO runs (source_file, row_count, kwh, unreadable_amounts)
               VALUES (%s, %s, %s, %s) RETURNING run_id""",
            (result.source_file, result.totals.rows, result.totals.kwh, result.totals.unreadable),
        ).fetchone()
        assert row is not None  # an INSERT with RETURNING gives one row or raises an error
        run_id = int(row[0])
        for name, count in result.bad_rows.items():
            connection.execute(
                "INSERT INTO rule_results (run_id, rule_name, bad_rows) VALUES (%s, %s, %s)",
                (run_id, name, count),
            )

        # An error inside the block undoes both inserts.
        saved = read_result(connection, run_id)
        if saved != result:
            raise StoreError(f"Saved result differs. Expected: {result}. PostgreSQL: {saved}")
    return run_id


def read_result(connection: psycopg.Connection, run_id: int) -> CheckResult:
    run = connection.execute(
        "SELECT source_file, row_count, kwh, unreadable_amounts FROM runs WHERE run_id = %s",
        (run_id,),
    ).fetchone()
    if run is None:
        raise StoreError(f"There is no run {run_id}.")
    source_file, rows, kwh, unreadable = run
    rules = connection.execute(
        "SELECT rule_name, bad_rows FROM rule_results WHERE run_id = %s ORDER BY rule_name",
        (run_id,),
    ).fetchall()
    return CheckResult(source_file, Totals(rows, kwh, unreadable), dict(rules))
