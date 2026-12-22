"""Tests the order and the messages of the pipeline command. Databricks and PostgreSQL are fakes."""

from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from watt_fault_lab import pipeline
from watt_fault_lab.databricks_load import Totals
from watt_fault_lab.quality_checks import CheckError, CheckResult
from watt_fault_lab.results_store import StoreError


@pytest.fixture
def steps(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Replaces every step with a fake. steps.check_file is the fake of pipeline.check_file."""
    fakes = MagicMock()
    fakes.save_result.return_value = 7
    monkeypatch.setenv("DATABRICKS_WAREHOUSE_ID", "warehouse")
    for name in ["WorkspaceClient", "connect", "create_tables", "check_file", "save_result"]:
        monkeypatch.setattr(pipeline, name, getattr(fakes, name))
    # A real connection passes errors on. A plain MagicMock would hide them.
    fakes.connect.return_value.__exit__.return_value = False
    return fakes


def result_with(bad_rows: int) -> CheckResult:
    return CheckResult("a.csv", Totals(744, Decimal("1.5"), 0), {"rule_1": bad_rows})


def test_passing_file_is_saved(steps: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
    steps.check_file.return_value = result_with(bad_rows=0)

    pipeline.main(["--loaded", "a.csv"])

    assert steps.check_file.call_args.args[1:] == ("warehouse", "a.csv")
    assert steps.save_result.call_args.args[1] == result_with(bad_rows=0)
    output = capsys.readouterr().out
    assert "run 7" in output and "PASSED" in output


def test_file_that_breaks_a_rule_is_saved_too(steps: MagicMock) -> None:
    steps.check_file.return_value = result_with(bad_rows=3)

    with pytest.raises(SystemExit, match="FAILED"):
        pipeline.main(["--loaded", "a.csv"])
    steps.save_result.assert_called_once()


def test_stopped_database_is_noticed_before_databricks_is_used(steps: MagicMock) -> None:
    steps.connect.side_effect = StoreError("PostgreSQL does not answer")

    with pytest.raises(SystemExit, match="does not answer"):
        pipeline.main(["--loaded", "a.csv"])
    steps.check_file.assert_not_called()


def test_file_that_could_not_be_checked_is_not_saved(steps: MagicMock) -> None:
    steps.check_file.side_effect = CheckError("No rows are loaded")

    with pytest.raises(SystemExit, match="Nothing was saved. No rows"):
        pipeline.main(["--loaded", "typo.csv"])
    steps.save_result.assert_not_called()
