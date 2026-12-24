"""Tests the order and the messages of the pipeline command. Databricks and PostgreSQL are fakes."""

import os
from decimal import Decimal
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from watt_fault_lab import pipeline
from watt_fault_lab.databricks_load import LoadError, Totals
from watt_fault_lab.quality_checks import CheckError, CheckResult
from watt_fault_lab.results_store import StoreError

SAMPLE = Path(__file__).parent / "data" / "sample_readings.csv"
TOTALS = Totals(744, Decimal("1.5"), 0)

# In the order they must happen for a new file.
STEPS = ["connect", "create_tables", "WorkspaceClient", "load_file", "check_file", "save_result"]


@pytest.fixture
def steps(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Replaces every step with a fake. steps.check_file is the fake of pipeline.check_file."""
    fakes = MagicMock()
    fakes.load_file.return_value = TOTALS
    fakes.save_result.return_value = 7
    monkeypatch.setenv("DATABRICKS_WAREHOUSE_ID", "warehouse")
    for name in STEPS:
        monkeypatch.setattr(pipeline, name, getattr(fakes, name))
    # A real connection passes errors on. A plain MagicMock would hide them.
    fakes.connect.return_value.__exit__.return_value = False
    return fakes


def result_with(bad_rows: int) -> CheckResult:
    return CheckResult("a.csv", TOTALS, {"rule_1": bad_rows})


def test_new_file_goes_through_every_step_in_order(
    steps: MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    steps.check_file.return_value = result_with(bad_rows=0)

    pipeline.main([str(SAMPLE)])

    assert [call[0] for call in steps.mock_calls if call[0] in STEPS] == STEPS
    assert steps.load_file.call_args.args[1:] == ("warehouse", SAMPLE)
    assert steps.check_file.call_args.args[1:] == ("warehouse", SAMPLE.name)
    assert steps.save_result.call_args.args[1] == result_with(bad_rows=0)
    output = capsys.readouterr().out
    assert "Loaded sample_readings.csv: 744 rows, 1.5 kWh" in output
    assert "run 7" in output and "PASSED" in output


def test_passing_file_is_saved(steps: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
    steps.check_file.return_value = result_with(bad_rows=0)

    pipeline.main(["--loaded", "a.csv"])

    steps.load_file.assert_not_called()
    assert steps.check_file.call_args.args[1:] == ("warehouse", "a.csv")
    assert steps.save_result.call_args.args[1] == result_with(bad_rows=0)
    output = capsys.readouterr().out
    assert "run 7" in output and "PASSED" in output


@pytest.mark.parametrize("arguments", [["--loaded", "a.csv"], [str(SAMPLE)]])
def test_file_that_breaks_a_rule_is_saved_too(steps: MagicMock, arguments: list[str]) -> None:
    steps.check_file.return_value = result_with(bad_rows=3)

    with pytest.raises(SystemExit, match="FAILED"):
        pipeline.main(arguments)
    steps.save_result.assert_called_once()


@pytest.mark.parametrize("arguments", [["--loaded", "a.csv"], [str(SAMPLE)]])
def test_stopped_database_is_noticed_before_databricks_is_used(
    steps: MagicMock, arguments: list[str]
) -> None:
    steps.connect.side_effect = StoreError("PostgreSQL does not answer")

    with pytest.raises(SystemExit, match="does not answer"):
        pipeline.main(arguments)
    steps.load_file.assert_not_called()
    steps.check_file.assert_not_called()


def test_file_that_could_not_be_checked_is_not_saved(steps: MagicMock) -> None:
    steps.check_file.side_effect = CheckError("No rows are loaded")

    with pytest.raises(SystemExit, match="Nothing was saved. No rows"):
        pipeline.main(["--loaded", "typo.csv"])
    steps.save_result.assert_not_called()


def test_file_that_did_not_load_is_not_checked(steps: MagicMock) -> None:
    steps.load_file.side_effect = LoadError("Totals differ")

    with pytest.raises(SystemExit, match="Nothing was saved. Totals differ"):
        pipeline.main([str(SAMPLE)])
    steps.check_file.assert_not_called()
    steps.save_result.assert_not_called()


def test_failure_after_the_load_says_how_to_continue(
    steps: MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    steps.check_file.side_effect = LoadError("no quota")

    with pytest.raises(SystemExit, match="Nothing was saved. no quota"):
        pipeline.main([str(SAMPLE)])
    assert "--loaded sample_readings.csv" in capsys.readouterr().out


def test_totals_that_changed_after_the_load_are_not_saved(steps: MagicMock) -> None:
    steps.load_file.return_value = Totals(744, Decimal("1.4"), 0)
    steps.check_file.return_value = result_with(bad_rows=0)

    with pytest.raises(SystemExit, match="Nothing was saved. Totals changed"):
        pipeline.main([str(SAMPLE)])
    steps.save_result.assert_not_called()


@pytest.mark.parametrize("arguments", [[], ["missing.csv"], [str(SAMPLE), "--loaded", "a.csv"]])
def test_command_needs_exactly_one_file_that_exists(steps: MagicMock, arguments: list[str]) -> None:
    with pytest.raises(SystemExit) as stop:
        pipeline.main(arguments)
    assert stop.value.code == 2  # what argparse uses for a wrong command
    steps.connect.assert_not_called()


@pytest.mark.skipif(os.name != "nt", reason="only Windows ignores upper and lower case in names")
def test_file_typed_in_other_case_is_checked_under_its_real_name(steps: MagicMock) -> None:
    steps.check_file.return_value = result_with(bad_rows=0)

    pipeline.main([str(SAMPLE.with_name("SAMPLE_Readings.csv"))])

    assert steps.check_file.call_args.args[2] == "sample_readings.csv"
