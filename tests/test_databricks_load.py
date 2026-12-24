"""Tests the loader with a fake Databricks client. Nothing here uses the network."""

from decimal import Decimal
from pathlib import Path
from unittest.mock import Mock

import pytest
from databricks.sdk.errors import AlreadyExists
from databricks.sdk.service.sql import (
    ResultData,
    ServiceError,
    StatementResponse,
    StatementState,
    StatementStatus,
)

from watt_fault_lab.databricks_load import (
    LoadError,
    Totals,
    insert_statement,
    load_file,
    read_local_totals,
)

SAMPLE = Path(__file__).parent / "data" / "sample_readings.csv"
SAMPLE_TOTALS = Totals(rows=4, kwh=Decimal("13.875001"), unreadable=0)


def fake_client(totals_row: list[str]) -> Mock:
    """A client where every statement succeeds and returns the given totals."""
    client = Mock()
    client.statement_execution.execute_statement.return_value = StatementResponse(
        status=StatementStatus(state=StatementState.SUCCEEDED),
        result=ResultData(data_array=[totals_row]),
    )
    return client


def sent_statements(client: Mock) -> list[str]:
    calls = client.statement_execution.execute_statement.call_args_list
    return [call.args[0] for call in calls]


def test_local_totals_read_decimal_commas() -> None:
    assert read_local_totals(SAMPLE.read_bytes()) == SAMPLE_TOTALS


# Python and Databricks would treat the later ones differently without the shared number rule.
@pytest.mark.parametrize(
    "amount", ["", "abc", "NaN", "1_2", "1e3", "1e1000000", "1000000000000,0", "0,0000006"]
)
def test_unreadable_amounts_are_counted_not_summed(amount: str) -> None:
    content = f"Määrä;Laatu\n1,5;OK\n{amount};OK\n".encode()

    assert read_local_totals(content) == Totals(rows=2, kwh=Decimal("1.5"), unreadable=1)


def test_matching_totals_are_returned() -> None:
    client = fake_client(["4", "13.875001", "0"])

    assert load_file(client, "warehouse", SAMPLE) == SAMPLE_TOTALS
    client.files.upload.assert_called_once()
    assert client.files.upload.call_args.args[1].getvalue() == SAMPLE.read_bytes()
    assert client.files.upload.call_args.kwargs["overwrite"] is False


def test_file_name_is_sent_as_a_parameter_wherever_the_sql_uses_it() -> None:
    client = fake_client(["4", "13.875001", "0"])
    load_file(client, "warehouse", SAMPLE)

    calls = client.statement_execution.execute_statement.call_args_list
    with_marker = [call for call in calls if ":source_file" in call.args[0]]
    assert len(with_marker) == 2
    for call in with_marker:
        [parameter] = call.kwargs["parameters"]
        assert (parameter.name, parameter.value) == ("source_file", SAMPLE.name)


@pytest.mark.parametrize(
    "totals_row", [["3", "13.875001", "0"], ["4", "13875001", "0"], ["4", "13.875001", "1"]]
)
def test_different_totals_are_an_error(totals_row: list[str]) -> None:
    with pytest.raises(LoadError, match="Totals differ"):
        load_file(fake_client(totals_row), "warehouse", SAMPLE)


def test_file_that_was_uploaded_before_adds_no_rows() -> None:
    client = fake_client(["4", "13.875001", "0"])
    client.files.upload.side_effect = AlreadyExists("exists")

    with pytest.raises(LoadError, match="uploaded before.*--loaded sample_readings.csv"):
        load_file(client, "warehouse", SAMPLE)
    assert not any("INSERT" in statement for statement in sent_statements(client))


def test_failed_statement_stops_before_the_upload() -> None:
    client = Mock()
    client.statement_execution.execute_statement.return_value = StatementResponse(
        status=StatementStatus(state=StatementState.FAILED, error=ServiceError(message="no quota"))
    )

    with pytest.raises(LoadError, match="FAILED: no quota"):
        load_file(client, "warehouse", SAMPLE)
    client.files.upload.assert_not_called()


@pytest.mark.parametrize("name", ["a'b.csv", "../a.csv", "a b.csv", "a.txt", "a.csv\n"])
def test_unsafe_file_names_are_refused(name: str) -> None:
    with pytest.raises(LoadError, match="File name"):
        insert_statement(name)


def test_files_outside_the_repository_are_refused(tmp_path: Path) -> None:
    file = tmp_path / "real_usage.csv"
    file.write_bytes(SAMPLE.read_bytes())
    client = fake_client(["4", "13.875001", "0"])

    with pytest.raises(LoadError, match="inside this repository"):
        load_file(client, "warehouse", file)
    assert client.mock_calls == []
