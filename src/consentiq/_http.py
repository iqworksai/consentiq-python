from __future__ import annotations

import http.client
import json
import random
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any, Protocol

from ._validate import problem_in
from ._version import __version__
from .errors import ConsentIQError
from .generated import IDEMPOTENCY_HEADER, ConflictCode

__all__ = ["HttpRequest", "HttpResponse", "Transport", "UrllibTransport"]

_RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
_USER_AGENT = f"consentiq-python/{__version__}"
MAX_RESPONSE_BYTES = 10 * 1024 * 1024
"""Answers longer than this are refused rather than read into memory."""
_CHUNK = 64 * 1024
_DELTA_SECONDS = re.compile(r"[0-9]+")


@dataclass(frozen=True)
class HttpRequest:
    """One attempt at a request, as a :class:`Transport` receives it."""

    method: str
    url: str
    # Kept out of repr: the headers carry the API key and the body personal data.
    headers: Mapping[str, str] = field(repr=False)
    body: bytes | None = field(repr=False)
    timeout: float


@dataclass(frozen=True)
class HttpResponse:
    """What a :class:`Transport` returns for any HTTP answer, a refusal included. Header names are lower case."""

    status: int
    body: bytes = field(repr=False)
    headers: Mapping[str, str] = field(default_factory=dict)


class Transport(Protocol):
    """Sends one request. Returns an :class:`HttpResponse` for every HTTP answer, whatever its status.

    A transport must not follow redirects: return the 3xx answer as it is. It may stop reading a body
    after :data:`MAX_RESPONSE_BYTES` plus one byte; the client refuses a longer answer either way.

    Raises ``TimeoutError`` when the request runs out of time, and another ``OSError`` or an
    ``http.client.HTTPException`` when the connection fails.
    """

    def __call__(self, request: HttpRequest) -> HttpResponse: ...


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    # Returning None makes urllib raise the 3xx as an HTTPError, so the API key never goes to another host.
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


class UrllibTransport:
    """The default transport, on the standard library's ``urllib.request``. It never follows a redirect.

    ``request.timeout`` bounds connecting and each network read, and reading stops once that much time
    has passed since the request started; a read already waiting at that moment can take up to the same
    time again.
    """

    def __init__(self) -> None:
        self._opener = urllib.request.build_opener(_NoRedirect())

    def __call__(self, request: HttpRequest) -> HttpResponse:
        deadline = time.monotonic() + request.timeout
        req = urllib.request.Request(  # noqa: S310 - the client only builds http(s) URLs
            request.url, data=request.body, headers=dict(request.headers), method=request.method
        )
        try:
            with self._opener.open(req, timeout=request.timeout) as response:
                return HttpResponse(response.status, _read_capped(response, deadline), _lower(response.headers.items()))
        except urllib.error.HTTPError as error:
            with error:
                return HttpResponse(error.code, _read_capped(error, deadline), _lower(error.headers.items()))
        except urllib.error.URLError as error:
            if isinstance(error.reason, TimeoutError):
                raise TimeoutError(str(error.reason)) from error
            raise


def _read_capped(stream: Any, deadline: float) -> bytes:
    # read1 returns what one network read brings, so the deadline is checked as a slow answer trickles in.
    read = getattr(stream, "read1", stream.read)
    chunks: list[bytes] = []
    size = 0
    while size <= MAX_RESPONSE_BYTES:
        if time.monotonic() > deadline:
            raise TimeoutError("The answer did not arrive in time")
        chunk = read(min(_CHUNK, MAX_RESPONSE_BYTES + 1 - size))
        if not chunk:
            break
        chunks.append(chunk)
        size += len(chunk)
    return b"".join(chunks)


def _lower(items: Any) -> dict[str, str]:
    return {name.lower(): value for name, value in items}


def _read_object(body: bytes) -> dict[str, Any] | None:
    """Every ConsentIQ answer is a JSON object; anything else, such as a proxy's page, reads as None."""
    try:
        value = json.loads(body)
    except (ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _retry_after_seconds(headers: Mapping[str, str]) -> float | None:
    value = headers.get("retry-after")
    if not value:
        return None
    value = value.strip()
    if _DELTA_SECONDS.fullmatch(value):
        return float(value)
    try:
        when = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    return max(0.0, (when - datetime.now(UTC)).total_seconds())


@dataclass
class _Request:
    method: str
    url: str
    body: bytes | None = field(default=None, repr=False)
    headers: Callable[[], Mapping[str, str]] | None = None
    idempotency_key: str | None = None
    #: The generated model a 2xx answer must fit; one that does not is INVALID_RESPONSE, not retried.
    model: type | None = None


class HttpClient:
    """Every request this SDK sends is safe to repeat: reads, a consent save carrying an Idempotency-Key,
    and an inbound event carrying its event_id. So network failures, timeouts and transient statuses are
    all retried with the same request."""

    def __init__(
        self,
        *,
        timeout: float = 10.0,
        retries: int = 3,
        base_delay: float = 0.5,
        max_delay: float = 30.0,
        transport: Transport | None = None,
    ) -> None:
        if retries < 0:
            raise ValueError("retries must be 0 or more")
        self.timeout = timeout
        self.retries = retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.transport: Transport = transport or UrllibTransport()
        self._sleep: Callable[[float], None] = time.sleep

    def _backoff(self, attempt: int, retry_after: float | None) -> float:
        exponential = self.base_delay * 2**attempt
        jittered = exponential / 2 + random.random() * (exponential / 2)  # noqa: S311 - jitter, not security
        return min(retry_after if retry_after is not None else jittered, self.max_delay)

    def send(self, request: _Request) -> tuple[dict[str, Any], HttpResponse]:
        """Sends the request, retrying what is safe to retry, and returns a 2xx answer's JSON object body."""
        last_error: ConsentIQError | None = None
        retry_after: float | None = None
        # Kept across attempts: a refusal that follows a lost answer does not undo what that attempt did.
        may_have_succeeded = False
        key = request.idempotency_key
        for attempt in range(self.retries + 1):
            if attempt > 0:
                self._sleep(self._backoff(attempt - 1, retry_after))
            headers = {"accept": "application/json", "user-agent": _USER_AGENT}
            if request.body is not None:
                headers["content-type"] = "application/json"
            if key is not None:
                headers[IDEMPOTENCY_HEADER.lower()] = key
            if request.headers is not None:
                headers.update(request.headers())
            try:
                response = self.transport(HttpRequest(request.method, request.url, headers, request.body, self.timeout))
            except (OSError, http.client.HTTPException) as cause:
                timed_out = isinstance(cause, TimeoutError)
                may_have_succeeded = True
                last_error = ConsentIQError(
                    "ConsentIQ did not answer in time" if timed_out else "Could not reach ConsentIQ",
                    status=0,
                    error_code="TIMEOUT" if timed_out else "NETWORK_ERROR",
                    may_have_succeeded=True,
                    idempotency_key=key,
                )
                last_error.__cause__ = cause
                retry_after = None
                continue

            ok = 200 <= response.status < 300
            oversized = len(response.body) > MAX_RESPONSE_BYTES
            if ok and oversized:
                raise ConsentIQError(
                    f"ConsentIQ answered with more than {MAX_RESPONSE_BYTES} bytes",
                    status=response.status,
                    error_code="INVALID_RESPONSE",
                    may_have_succeeded=True,
                    idempotency_key=key,
                )
            if 300 <= response.status < 400:
                raise ConsentIQError(
                    f"ConsentIQ answered {response.status} with a redirect, which the SDK never follows",
                    status=response.status,
                    error_code="HTTP_ERROR",
                    may_have_succeeded=may_have_succeeded,
                    idempotency_key=key,
                )
            # An oversized refusal is read as one with no problem body, and handled by its status.
            body = None if oversized else _read_object(response.body)
            if ok:
                problem = "the answer is not a JSON object" if body is None else None
                if body is not None and request.model is not None:
                    problem = problem_in(body, request.model)
                if problem is not None:
                    raise ConsentIQError(
                        f"ConsentIQ answered with something this SDK cannot read: {problem}",
                        status=response.status,
                        error_code="INVALID_RESPONSE",
                        may_have_succeeded=True,
                        idempotency_key=key,
                    )
                assert body is not None
                return body, response

            in_progress = response.status == 409 and (body or {}).get("code") == ConflictCode.IDEMPOTENCY_IN_PROGRESS
            if response.status >= 500 or in_progress:
                may_have_succeeded = True
            error = ConsentIQError.from_response(
                response.status, body, may_have_succeeded=may_have_succeeded, idempotency_key=key
            )
            if not in_progress and response.status not in _RETRY_STATUSES:
                raise error
            last_error = error
            retry_after = _retry_after_seconds(response.headers)
        assert last_error is not None
        raise last_error
