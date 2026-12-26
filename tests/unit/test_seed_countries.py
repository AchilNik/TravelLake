"""Check the country seed file and that it matches the city seed file."""

import csv
import re
from pathlib import Path

SEEDS_DIR = Path(__file__).parents[2] / "seeds"


def read_seed(name: str) -> list[dict[str, str]]:
    """Read one seed file as a list of rows."""
    with (SEEDS_DIR / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_codes_have_the_right_format() -> None:
    for row in read_seed("countries.csv"):
        assert re.fullmatch(r"[A-Z]{2}", row["country_iso2"])
        assert re.fullmatch(r"[A-Z]{3}", row["country_iso3"])
        assert re.fullmatch(r"Q\d+", row["wikidata_qid"])
        assert row["name"]


def test_codes_and_ids_are_unique() -> None:
    rows = read_seed("countries.csv")
    for column in ("country_iso2", "country_iso3", "wikidata_qid"):
        assert len({row[column] for row in rows}) == len(rows)


def test_countries_match_the_cities() -> None:
    # Every city needs its country, and no country should be unused
    countries = {row["country_iso2"] for row in read_seed("countries.csv")}
    cities = {row["country_iso2"] for row in read_seed("cities.csv")}
    assert countries == cities
