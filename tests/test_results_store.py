"""Tests saving results in a real PostgreSQL. They are skipped when no database is set up.

Run: uv run --env-file .env pytest tests/test_results_store.py
Everything happens in a separate schema that is undone after each test, so saved results are safe.
"""

import os
from collections.abc import Iterator
from decimal import Decimal

import psycopg
import pytest

from watt_fault_lab import results_store
from watt_fault_lab.databricks_load import Totals
from watt_fault_lab.quality_checks import CheckResult
from watt_fault_lab.results_store import (
    StoreError,
    connect,
    create_tables,
    read_result,
    save_result,
)

needs_postgres = pytest.mark.skipif(
    not os.environ.get("PGPASSWORD"), reason="PGPASSWORD is not set"
)

RESULT = CheckResult(
    source_file="mixed.csv",
    totals=Totals(rows=744, kwh=Decimal("617.528630"), unreadable=1),
    bad_rows={"rule_1_amount_format": 1, "rule_2_amount_size": 0},
)


@pytest.fixture
def database() -> Iterator[psycopg.Connection]:
    with connect() as connection, connection.transaction(force_rollback=True):
        connection.execute("CREATE SCHEMA only_for_tests")
        connection.execute("SET LOCAL search_path TO only_for_tests")
        create_tables(connection)
        yield connection


def count_rows(connection: psycopg.Connection) -> tuple[int, int]:
    row = connection.execute(
        "SELECT (SELECT count(*) FROM runs), (SELECT count(*) FROM rule_results)"
    ).fetchone()
    assert row is not None
    return row[0], row[1]


@needs_postgres
def test_saved_result_is_read_back_the_same(database: psycopg.Connection) -> None:
    run_id = save_result(database, RESULT)

    assert read_result(database, run_id) == RESULT
    assert count_rows(database) == (1, 2)


@needs_postgres
def test_checking_a_file_again_keeps_the_older_run(database: psycopg.Connection) -> None:
    first = save_result(database, RESULT)
    create_tables(database)  # happens at the start of every run
    fixed = CheckResult(RESULT.source_file, RESULT.totals, {"rule_1_amount_format": 0})
    second = save_result(database, fixed)

    assert read_result(database, first) == RESULT
    assert read_result(database, second) == fixed


@needs_postgres
def test_difference_after_saving_undoes_everything(
    database: psycopg.Connection, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = CheckResult("other.csv", RESULT.totals, RESULT.bad_rows)
    monkeypatch.setattr(results_store, "read_result", lambda connection, run_id: other)

    with pytest.raises(StoreError, match="differs"):
        save_result(database, RESULT)
    assert count_rows(database) == (0, 0)


@needs_postgres
def test_run_is_not_saved_when_one_of_its_rules_is_refused(database: psycopg.Connection) -> None:
    broken = CheckResult("a.csv", RESULT.totals, {"rule_1_amount_format": 0, "rule_2": -1})

    with pytest.raises(psycopg.errors.CheckViolation):
        save_result(database, broken)
    assert count_rows(database) == (0, 0)


@needs_postgres
def test_file_name_is_stored_as_text_and_not_run_as_sql(database: psycopg.Connection) -> None:
    result = CheckResult("a'); DROP TABLE runs; --", RESULT.totals, RESULT.bad_rows)

    assert read_result(database, save_result(database, result)) == result


@needs_postgres
def test_unknown_run_is_an_error(database: psycopg.Connection) -> None:
    with pytest.raises(StoreError, match="no run 999"):
        read_result(database, 999)


def test_missing_password_says_what_to_do(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PGPASSWORD", raising=False)

    with pytest.raises(StoreError, match="--env-file .env"):
        connect()


def test_stopped_database_says_what_to_do(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PGPASSWORD", "fakepassword")
    monkeypatch.setenv("PGHOST", "127.0.0.1")
    monkeypatch.setenv("PGPORT", "1")  # nothing listens here

    with pytest.raises(StoreError, match="docker compose up"):
        connect()
