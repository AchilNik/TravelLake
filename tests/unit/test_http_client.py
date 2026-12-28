"""Checks the HTTP client with a fake server and a fake clock (no network, no real waiting)."""

import json
import logging
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from typing import Any

import pytest
import requests

from ingestion.http_client import (
    USER_AGENT,
    HttpClient,
    HttpError,
    TransientHttpError,
    _parse_retry_after,
)

URL = "https://example.com/data"


class FakeClock:
    """A clock that only moves when someone sleeps."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class FakeSession(requests.Session):
    """A server that gives prepared answers in order; an exception is raised instead."""

    def __init__(self, *outcomes: requests.Response | Exception) -> None:
        super().__init__()
        self.outcomes = list(outcomes)
        self.calls: list[dict[str, Any]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> requests.Response:
        self.calls.append({"method": method, "url": url, **kwargs})
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def answer(status: int, body: bytes = b"{}", **headers: str) -> requests.Response:
    """Build a response; write header names with _ instead of -."""
    response = requests.Response()
    response.status_code = status
    response._content = body
    response.headers.update({k.replace("_", "-"): v for k, v in headers.items()})
    return response


def make_client(
    *outcomes: requests.Response | Exception, min_interval: float = 0, **options: Any
) -> tuple[HttpClient, FakeSession, FakeClock]:
    session, clock = FakeSession(*outcomes), FakeClock()
    client = HttpClient(
        "dummy", min_interval, session=session, clock=clock, sleep=clock.sleep, **options
    )
    return client, session, clock


def test_success_returns_exact_bytes_and_sends_user_agent_and_timeout() -> None:
    client, session, clock = make_client(answer(200, b'{"temp": 1.50}'))

    assert client.request("GET", URL, params={"a": 1}).content == b'{"temp": 1.50}'
    assert session.headers["User-Agent"] == USER_AGENT
    assert session.calls[0]["timeout"] is not None
    assert session.calls[0]["params"] == {"a": 1}
    assert clock.sleeps == []


@pytest.mark.parametrize(
    "failure",
    [
        answer(429),
        answer(500),
        answer(503),
        requests.ReadTimeout(),
        requests.ConnectionError(),
        requests.exceptions.ChunkedEncodingError(),
    ],
    ids=["429", "500", "503", "timeout", "connection", "cut-off"],
)
def test_temporary_problem_is_retried(failure: requests.Response | Exception) -> None:
    client, session, clock = make_client(failure, answer(200))

    assert client.request("GET", URL).status_code == 200
    assert len(session.calls) == 2
    assert clock.sleeps == [1]


@pytest.mark.parametrize("failure", [answer(500), requests.ReadTimeout()], ids=["500", "timeout"])
def test_gives_up_after_five_attempts_with_growing_waits(
    failure: requests.Response | Exception,
) -> None:
    client, session, clock = make_client(*[failure] * 5)

    with pytest.raises(TransientHttpError, match="dummy"):
        client.request("GET", URL)
    assert len(session.calls) == 5
    assert clock.sleeps == [1, 2, 4, 8]


@pytest.mark.parametrize("status", [304, 400, 404])
def test_other_statuses_fail_at_once(status: int) -> None:
    client, session, _ = make_client(answer(status, b"no such place"))

    with pytest.raises(HttpError, match=f"{status}.*no such place"):
        client.request("GET", URL)
    assert len(session.calls) == 1


def test_waits_as_long_as_the_server_asks() -> None:
    client, _, clock = make_client(answer(429, Retry_After="30"), answer(200))

    client.request("GET", URL)
    assert clock.sleeps == [30]


def test_stops_when_the_server_asks_for_a_very_long_wait() -> None:
    client, session, clock = make_client(answer(429, Retry_After="3600"))

    with pytest.raises(HttpError, match="3600s"):
        client.request("GET", URL)
    assert len(session.calls) == 1
    assert clock.sleeps == []


def test_retry_after_can_be_a_date_or_unreadable() -> None:
    in_a_minute = format_datetime(datetime.now(UTC) + timedelta(seconds=60), usegmt=True)

    assert _parse_retry_after(in_a_minute) == pytest.approx(60, abs=5)
    assert _parse_retry_after("soon") is None


def test_error_hidden_in_a_200_is_found() -> None:
    client, session, _ = make_client(
        answer(200, b'{"remark": "runtime error: timed out"}'),
        check_body=lambda body: json.loads(body).get("remark"),
    )

    with pytest.raises(HttpError, match="timed out"):
        client.request("POST", URL, data={"data": "query"})
    assert len(session.calls) == 1


def test_requests_are_spaced_out() -> None:
    client, _, clock = make_client(answer(200), answer(200), answer(200), min_interval=2)

    client.request("GET", URL)
    client.request("GET", URL)
    clock.now += 0.5  # work done in between counts towards the wait
    client.request("GET", URL)
    assert clock.sleeps == [2, 1.5]


def test_log_has_the_details_but_no_parameters(caplog: pytest.LogCaptureFixture) -> None:
    client, _, _ = make_client(answer(500), answer(200))

    with caplog.at_level(logging.INFO, logger="ingestion.http_client"):
        client.request("GET", URL, params={"key": "secret"})
    assert "status=500" in caplog.messages[0]
    assert "status=200" in caplog.messages[1] and "retries=1" in caplog.messages[1]
    assert URL in caplog.text and "duration=" in caplog.text
    assert "secret" not in caplog.text
