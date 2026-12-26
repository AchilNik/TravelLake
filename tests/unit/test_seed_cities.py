"""Checks on seeds/cities.csv: a typo here would spread through the whole pipeline."""

import re
from pathlib import Path

import pandas as pd
import pytest

SEED_FILE = Path(__file__).parents[2] / "seeds" / "cities.csv"


@pytest.fixture(scope="module")
def cities() -> pd.DataFrame:
    # keep_default_na=False: otherwise pandas reads the code "NA" (Namibia) as a missing value
    return pd.read_csv(SEED_FILE, keep_default_na=False)


def test_columns(cities: pd.DataFrame) -> None:
    assert list(cities.columns) == ["city", "country_iso2", "lat", "lon", "wikidata_qid"]


def test_scope_is_ten_countries_with_five_cities_each(cities: pd.DataFrame) -> None:
    counts = cities["country_iso2"].value_counts()
    assert len(counts) == 10
    assert (counts == 5).all()


def test_ids_are_well_formed_and_unique(cities: pd.DataFrame) -> None:
    assert cities["country_iso2"].map(lambda code: bool(re.fullmatch(r"[A-Z]{2}", code))).all()
    assert cities["wikidata_qid"].map(lambda qid: bool(re.fullmatch(r"Q[1-9]\d*", qid))).all()
    assert cities["wikidata_qid"].is_unique


def test_coordinates_are_in_europe(cities: pd.DataFrame) -> None:
    # Rough box around Europe; also catches swapped or missing coordinates
    assert cities["lat"].between(34, 72).all()
    assert cities["lon"].between(-25, 45).all()
