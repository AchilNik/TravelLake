"""Checks the connector interface with a dummy source (no network)."""

from collections.abc import Iterator, Mapping
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from typing import Any

import pytest

from ingestion.base import Connector, RawResponse

# Odd spacing and "1.50" on purpose: parsing and re-saving the JSON would change them
BODY = b'{"city":  "Athens", "temp": 1.50}'


def make_response(**changes: Any) -> RawResponse:
    """Build a valid response; pass fields to change them."""
    fields = {
        "source": "dummy",
        "entity": "weather",
        "endpoint": "https://example.com/weather",
        "request_params": {"city": "Athens"},
        "fetched_at": datetime(2026, 12, 28, tzinfo=UTC),
        "http_status": 200,
        "body": BODY,
    }
    return RawResponse(**(fields | changes))


class DummyConnector(Connector):
    """A complete connector with made-up data."""

    name = "dummy"

    def fetch(self, params: Mapping[str, Any]) -> Iterator[RawResponse]:
        for city in params["cities"]:
            yield make_response(request_params={"city": city})


def test_dummy_connector_passes_through_the_interface() -> None:
    # Typed as Connector: the caller doesn't need to know which source it is
    connector: Connector = DummyConnector()
    responses = list(connector.fetch({"cities": ["Athens", "Rhodes"]}))

    assert [r.request_params["city"] for r in responses] == ["Athens", "Rhodes"]
    assert all(r.source == connector.name for r in responses)
    assert all(r.body == BODY for r in responses)
    assert connector.partition_key(responses[0]) == "source=dummy/entity=weather"


def test_connector_without_fetch_is_refused() -> None:
    class NoFetch(Connector):
        name = "no_fetch"

    with pytest.raises(TypeError, match="fetch"):
        NoFetch()


def test_connector_without_name_is_refused() -> None:
    class NoName(Connector):
        def fetch(self, params: Mapping[str, Any]) -> Iterator[RawResponse]:
            yield make_response()

    with pytest.raises(TypeError, match="name"):
        NoName()


def test_response_cannot_be_changed() -> None:
    with pytest.raises(FrozenInstanceError):
        make_response().body = b"changed"


def test_time_without_timezone_is_refused() -> None:
    with pytest.raises(ValueError, match="timezone"):
        make_response(fetched_at=datetime(2026, 12, 28))
