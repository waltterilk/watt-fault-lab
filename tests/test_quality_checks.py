"""Tests running the quality rules with a fake Databricks client. Nothing here uses the network."""

from decimal import Decimal
from pathlib import Path
from unittest.mock import Mock

import pytest
from databricks.sdk.service.sql import (
    ResultData,
    ServiceError,
    StatementResponse,
    StatementState,
    StatementStatus,
)

from watt_fault_lab import quality_checks
from watt_fault_lab.databricks_load import TOTALS_STATEMENT, LoadError, Totals
from watt_fault_lab.quality_checks import (
    RULE_NAMES,
    RULES_FOLDER,
    CheckError,
    CheckResult,
    check_file,
    main,
    read_rules,
)

GOOD_TOTALS = ["744", "617.574882", "0"]


def answer(row: list[str]) -> StatementResponse:
    return StatementResponse(
        status=StatementStatus(state=StatementState.SUCCEEDED),
        result=ResultData(data_array=[row]),
    )


def fake_client(totals: list[str], counts: list[str]) -> Mock:
    """A client that answers the totals query first and then each rule in order."""
    client = Mock()
    client.statement_execution.execute_statement.side_effect = [
        answer(totals),
        *[answer([count]) for count in counts],
    ]
    return client


def test_every_rule_file_in_the_folder_is_listed() -> None:
    assert RULE_NAMES == sorted(path.stem for path in RULES_FOLDER.glob("rule_*.sql"))


def test_each_name_has_its_own_rule() -> None:
    for name, rule in read_rules().items():
        number = name.split("_")[1]
        assert rule.startswith(f"-- Rule {number}:")


def test_counts_are_kept_under_the_right_rule() -> None:
    client = fake_client(GOOD_TOTALS, ["1", "0", "2", "3"])

    result = check_file(client, "warehouse", "a.csv")

    assert result.totals == Totals(rows=744, kwh=Decimal("617.574882"), unreadable=0)
    assert result.bad_rows == {
        "rule_1_amount_format": 1,
        "rule_2_amount_size": 0,
        "rule_3_duplicate_hours": 2,
        "rule_4_missing_hours": 3,
    }


@pytest.mark.parametrize("source_file", ["a.csv", "b.csv"])
def test_every_query_gets_the_file_name_and_the_whole_rule(source_file: str) -> None:
    client = fake_client(GOOD_TOTALS, ["0", "0", "0", "0"])
    assert check_file(client, "warehouse", source_file).source_file == source_file

    totals_call, *rule_calls = client.statement_execution.execute_statement.call_args_list
    assert totals_call.args[0] == TOTALS_STATEMENT
    for call, rule in zip(rule_calls, read_rules().values(), strict=True):
        assert call.args[0] == f"SELECT count(*) FROM (\n{rule}\n)"
    for call in [totals_call, *rule_calls]:
        [parameter] = call.kwargs["parameters"]
        assert (parameter.name, parameter.value) == ("source_file", source_file)


@pytest.mark.parametrize("source_file", ["", "mistyped.csv"])
def test_file_without_rows_is_an_error_and_not_a_pass(source_file: str) -> None:
    client = fake_client(["0", "0", "0"], ["0", "0", "0", "0"])

    with pytest.raises(CheckError, match="No rows are loaded"):
        check_file(client, "warehouse", source_file)


def test_rule_that_fails_to_run_is_an_error_and_not_a_pass() -> None:
    client = Mock()
    failed = StatementResponse(
        status=StatementStatus(state=StatementState.FAILED, error=ServiceError(message="no quota"))
    )
    client.statement_execution.execute_statement.side_effect = [answer(GOOD_TOTALS), failed]

    with pytest.raises(LoadError, match="FAILED: no quota"):
        check_file(client, "warehouse", "a.csv")


def test_one_missing_rule_is_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in RULE_NAMES[:-1]:
        (tmp_path / f"{name}.sql").write_text("SELECT 1", encoding="utf-8")
    monkeypatch.setattr(quality_checks, "RULES_FOLDER", tmp_path)

    with pytest.raises(CheckError, match="rule_4_missing_hours"):
        check_file(Mock(), "warehouse", "a.csv")


@pytest.mark.parametrize(("counts", "passed"), [((0, 0), True), ((1, 0), False), ((0, 1), False)])
def test_command_says_whether_the_file_passed(
    counts: tuple[int, int],
    passed: bool,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    bad_rows = {"rule_1": counts[0], "rule_2": counts[1]}
    result = CheckResult("a.csv", Totals(744, Decimal("1.5"), 0), bad_rows)
    monkeypatch.setenv("DATABRICKS_WAREHOUSE_ID", "warehouse")
    monkeypatch.setattr(quality_checks, "WorkspaceClient", Mock())
    monkeypatch.setattr(quality_checks, "check_file", Mock(return_value=result))

    if passed:
        main(["a.csv"])
    else:
        with pytest.raises(SystemExit, match="FAILED"):
            main(["a.csv"])
    output = capsys.readouterr().out
    assert f"rule_1: {counts[0]} bad rows" in output
    assert f"rule_2: {counts[1]} bad rows" in output
    assert ("PASSED" in output) is passed
