"""Tests the made-up data generator."""

import csv
import hashlib
import io
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from watt_fault_lab.databricks_load import read_local_totals
from watt_fault_lab.make_readings import main, make_csv

SAMPLE = Path(__file__).parent / "data" / "sample_readings.csv"
FIRST_DAY = date(2026, 1, 1)
START_TIME, AMOUNT = 5, 6  # column positions


def read_rows(content: bytes) -> list[list[str]]:
    return list(csv.reader(io.StringIO(content.decode("utf-8"), newline=""), delimiter=";"))


def fixed_columns(row: list[str]) -> list[str]:
    return row[:START_TIME] + row[AMOUNT + 1 :]


def test_same_settings_give_the_same_bytes() -> None:
    content = make_csv(FIRST_DAY, days=2, seed=1)

    assert make_csv(FIRST_DAY, days=2, seed=1) == content
    assert make_csv(FIRST_DAY, days=2, seed=2) != content


def test_header_and_fixed_columns_match_the_sample_file() -> None:
    sample_header, sample_row, *_ = read_rows(SAMPLE.read_bytes())
    content = make_csv(FIRST_DAY, days=2, seed=1)
    header, *rows = read_rows(content)

    assert header == sample_header
    assert all(fixed_columns(row) == fixed_columns(sample_row) for row in rows)
    assert content.startswith(b"Mittauspisteen")  # no byte order mark
    assert b"\r" not in content


def test_start_times_are_every_hour_across_a_month_change() -> None:
    _, *rows = read_rows(make_csv(date(2026, 1, 31), days=2, seed=1))

    january = [f"2026-01-31T{hour:02}:00:00Z" for hour in range(24)]
    february = [f"2026-02-01T{hour:02}:00:00Z" for hour in range(24)]
    assert [row[START_TIME] for row in rows] == january + february


def test_early_years_keep_four_digits() -> None:
    _, first_row, *_ = read_rows(make_csv(date(1, 1, 1), days=1, seed=1))

    assert first_row[START_TIME] == "0001-01-01T00:00:00Z"


def test_amounts_have_six_decimals_and_stay_in_range() -> None:
    _, *rows = read_rows(make_csv(FIRST_DAY, days=365, seed=1))

    for row in rows:
        assert re.fullmatch(r"[0-9],[0-9]{6}", row[AMOUNT])
        assert Decimal("0.1") <= Decimal(row[AMOUNT].replace(",", ".")) <= Decimal("3.0")


def test_loader_reads_every_amount() -> None:
    totals = read_local_totals(make_csv(FIRST_DAY, days=31, seed=1))

    assert (totals.rows, totals.unreadable) == (31 * 24, 0)


def test_output_for_one_day_never_changes() -> None:
    # If this fails, the output has changed and older files can no longer be made again.
    content = make_csv(FIRST_DAY, days=1, seed=1)

    assert read_local_totals(content).kwh == Decimal("19.660527")
    # The total stays the same if two hours are swapped. The hash does not.
    digest = "c4660fa684845e173cc43327d005851d021dfdbc10a336b750740ac20f0dfb65"
    assert hashlib.sha256(content).hexdigest() == digest


def test_zero_days_is_an_error() -> None:
    with pytest.raises(ValueError, match="at least 1"):
        make_csv(FIRST_DAY, days=0, seed=1)


def test_negative_seed_is_an_error() -> None:
    with pytest.raises(ValueError, match="0 or higher"):
        make_csv(FIRST_DAY, days=1, seed=-1)


def test_existing_file_is_not_overwritten(tmp_path: Path) -> None:
    file = tmp_path / "readings.csv"
    arguments = [str(file), "--first-day", "2026-01-01", "--days", "1", "--seed"]
    main([*arguments, "1"])
    assert file.read_bytes() == make_csv(FIRST_DAY, days=1, seed=1)

    with pytest.raises(SystemExit, match="already exists"):
        main([*arguments, "2"])
    assert file.read_bytes() == make_csv(FIRST_DAY, days=1, seed=1)


@pytest.mark.parametrize(
    ("first_day", "days", "message"),
    [("2026-02-30", "1", "not a date"), ("2026-01-01", "0", "at least 1")],
)
def test_wrong_settings_give_a_message(
    first_day: str, days: str, message: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = tmp_path / "readings.csv"
    with pytest.raises(SystemExit) as stopped:
        main([str(file), "--first-day", first_day, "--days", days, "--seed", "1"])

    assert stopped.value.code == 2
    assert message in capsys.readouterr().err
    assert not file.exists()
