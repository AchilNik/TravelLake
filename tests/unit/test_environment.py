"""Sanity checks that the Python environment is set up as the project expects."""

import importlib
import sys

import pytest


def test_python_version_is_3_12() -> None:
    # The project is pinned to Python 3.12 (see .python-version and pyproject.toml).
    assert sys.version_info[:2] == (3, 12)


@pytest.mark.parametrize(
    "module",
    ["requests", "tenacity", "pydantic", "pandas", "pyarrow", "boto3", "dotenv"],
)
def test_core_dependencies_import(module: str) -> None:
    # Each core dependency must be installed; importing it fails loudly if not.
    importlib.import_module(module)
