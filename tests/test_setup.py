"""Checks that the project setup works. Real tests come with the first feature."""

import tomllib
from pathlib import Path

import watt_fault_lab


def test_package_version_matches_pyproject() -> None:
    pyproject = Path(__file__).parents[1] / "pyproject.toml"
    project = tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]

    assert watt_fault_lab.__version__ == project["version"]
