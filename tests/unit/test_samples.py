"""Check that the saved API responses are usable as offline test data."""

import json
from pathlib import Path

import pytest

SAMPLES_DIR = Path(__file__).parents[2] / "samples"
SAMPLE_FILES = sorted(SAMPLES_DIR.glob("*.json"))

# Every source we store must have at least one saved response
EXPECTED_PREFIXES = [
    "nominatim",
    "open_holidays",
    "open_meteo",
    "osm",
    "pageviews",
    "wikidata",
    "wikipedia",
    "wikivoyage",
]


@pytest.mark.parametrize("prefix", EXPECTED_PREFIXES)
def test_source_has_sample(prefix: str) -> None:
    assert any(path.name.startswith(f"{prefix}_") for path in SAMPLE_FILES)


@pytest.mark.parametrize("path", SAMPLE_FILES, ids=lambda path: path.stem)
def test_sample_is_non_empty_json(path: Path) -> None:
    assert json.loads(path.read_text(encoding="utf-8"))


def test_no_rest_countries_samples() -> None:
    # Its terms do not allow keeping responses for more than three days
    assert not list(SAMPLES_DIR.glob("rest_countries*"))
