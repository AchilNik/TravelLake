"""The common shape that every data source follows.

A connector only fetches. It does not clean data (silver does) or save it (the raw writer does).
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)  # frozen: fields can't be reassigned, so raw data stays as received
class RawResponse:
    """One API answer, unchanged, with the details of the request that produced it."""

    source: str  # connector name, e.g. "open_meteo"
    entity: str  # kind of data, e.g. "weather"
    endpoint: str  # URL without parameters
    request_params: Mapping[str, Any]  # never put API keys here: this gets stored
    fetched_at: datetime
    http_status: int
    body: bytes  # exact bytes, so a hash of them always matches what the API sent
    api_version: str | None = None  # not every API has one

    def __post_init__(self) -> None:
        # A time without a timezone is ambiguous, so refuse it here instead of guessing later
        if self.fetched_at.utcoffset() is None:
            raise ValueError("fetched_at must include a timezone")


class Connector(ABC):
    """Base class for all sources. Python refuses to create one without `name` and `fetch`."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Short, unique source name, e.g. "open_meteo". Subclasses can set it as `name = "..."`."""

    @abstractmethod
    def fetch(self, params: Mapping[str, Any]) -> Iterator[RawResponse]:
        """Yield raw answers one at a time, so they never all have to fit in memory."""

    def partition_key(self, response: RawResponse) -> str:
        """Return the bronze folder for a response; the raw writer adds the date and file name."""
        # Shared by all sources, so every one gets the same folder layout
        return f"source={self.name}/entity={response.entity}"
