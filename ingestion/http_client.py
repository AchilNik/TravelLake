"""The one HTTP client all connectors use: polite, patient and loud about errors."""

import logging
import time
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any

import requests
from tenacity import RetryCallState, Retrying, retry_if_exception_type, stop_after_attempt
from tenacity.wait import wait_exponential

logger = logging.getLogger(__name__)

# Tells each API who is calling and where to reach us; OSM and Wikimedia require this
USER_AGENT = "TravelLake/0.1 (https://github.com/AchilNik/TravelLake)"

# Seconds to wait for a connection, then for an answer (Wikidata queries may run for 60)
DEFAULT_TIMEOUT = (10, 90)

# If a server asks us to wait longer than this, stop instead of blocking the pipeline
MAX_RETRY_AFTER = 300

BACKOFF = wait_exponential(multiplier=1, max=60)  # 1, 2, 4, 8... seconds


class HttpError(Exception):
    """A request failed and repeating it now won't help."""


class TransientHttpError(HttpError):
    """A problem that often passes, so the request is worth repeating."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after  # seconds the server asked us to wait, if it did


class RateLimiter:
    """Keeps a minimum time between the starts of two requests."""

    def __init__(
        self,
        min_interval: float,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._min_interval = min_interval
        self._clock = clock
        self._sleep = sleep
        self._next_allowed: float | None = None

    def wait(self) -> None:
        """Sleep until the next request is allowed."""
        if self._next_allowed is not None:
            remaining = self._next_allowed - self._clock()
            if remaining > 0:
                self._sleep(remaining)
        self._next_allowed = self._clock() + self._min_interval


class HttpClient:
    """Makes requests for one source, with that source's own rate limit."""

    def __init__(
        self,
        source: str,
        min_interval: float,
        check_body: Callable[[bytes], str | None] | None = None,
        max_attempts: int = 5,
        session: requests.Session | None = None,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Set up the client.

        `check_body` finds errors hidden behind a 200: it returns the problem, or None if all is
        well. `session`, `clock` and `sleep` are replaced in tests, so they need no network or time.
        """
        self._source = source
        self._check_body = check_body
        self._max_attempts = max_attempts
        self._session = session or requests.Session()
        self._session.headers["User-Agent"] = USER_AGENT
        self._clock = clock
        self._sleep = sleep
        self._limiter = RateLimiter(min_interval, clock, sleep)

    def request(
        self,
        method: str,
        url: str,
        *,
        params: Mapping[str, Any] | None = None,
        data: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> requests.Response:
        """Return a successful response, or raise HttpError.

        Temporary problems are retried, so use this only for requests that are safe to repeat.
        """
        retrying = Retrying(
            retry=retry_if_exception_type(TransientHttpError),
            stop=stop_after_attempt(self._max_attempts),
            wait=_wait_time,
            sleep=self._sleep,
            reraise=True,  # raise our own error at the end, not tenacity's RetryError
        )
        for attempt in retrying:
            with attempt:
                number = attempt.retry_state.attempt_number
                return self._send_once(number, method, url, params, data, headers)
        raise AssertionError("unreachable: Retrying either returns or raises")

    def _send_once(
        self,
        attempt: int,
        method: str,
        url: str,
        params: Mapping[str, Any] | None,
        data: Mapping[str, Any] | None,
        headers: Mapping[str, str] | None,
    ) -> requests.Response:
        """Send one request, log how it went and check the answer."""
        self._limiter.wait()  # retries count towards the rate limit too
        started = self._clock()
        status: int | str = "no answer"
        try:
            response = self._session.request(
                method, url, params=params, data=data, headers=headers, timeout=DEFAULT_TIMEOUT
            )
            status = response.status_code
        except (
            requests.ConnectionError,
            requests.Timeout,
            requests.exceptions.ChunkedEncodingError,  # connection lost halfway through an answer
        ) as error:
            raise TransientHttpError(f"{self._source}: {type(error).__name__} for {url}") from error
        finally:
            # The URL is logged without its parameters, so a key could never end up in the logs
            logger.info(
                "source=%s method=%s url=%s status=%s duration=%.2fs retries=%d",
                self._source,
                method,
                url,
                status,
                self._clock() - started,
                attempt - 1,
            )
        self._check(response, url)
        return response

    def _check(self, response: requests.Response, url: str) -> None:
        """Raise if the answer is an error, even one that claims to be a success."""
        status = response.status_code
        if status == 429 or status >= 500:
            retry_after = _parse_retry_after(response.headers.get("Retry-After"))
            message = f"{self._source}: status {status} for {url}"
            if retry_after is not None and retry_after > MAX_RETRY_AFTER:
                raise HttpError(f"{message}; server asks to wait {retry_after:.0f}s")
            raise TransientHttpError(message, retry_after)
        if not 200 <= status < 300:
            # The start of the answer usually says what was wrong with the request
            raise HttpError(f"{self._source}: status {status} for {url}: {response.text[:200]}")
        problem = self._check_body(response.content) if self._check_body else None
        if problem:
            raise HttpError(f"{self._source}: error inside a {status} answer for {url}: {problem}")


def _wait_time(state: RetryCallState) -> float:
    """Wait longer after each failure, and at least as long as the server asked."""
    error = state.outcome.exception() if state.outcome else None
    return max(BACKOFF(state), getattr(error, "retry_after", None) or 0)


def _parse_retry_after(value: str | None) -> float | None:
    """Read a Retry-After header, which holds either seconds or a date."""
    if value is None:
        return None
    if value.strip().isdigit():
        return float(value)
    try:
        when = parsedate_to_datetime(value)
    except ValueError:
        return None  # unreadable: fall back to our own waiting times
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)  # HTTP dates are always in UTC
    return max(0.0, (when - datetime.now(UTC)).total_seconds())
