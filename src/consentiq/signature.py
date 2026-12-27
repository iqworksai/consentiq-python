from __future__ import annotations

import hashlib
import hmac
import json
import re
import time
from collections.abc import Iterable, Mapping
from typing import Any, Union

from ._text import js_trim
from .errors import WebhookVerificationError
from .generated import SIGNATURE_HEADER, SIGNATURE_TOLERANCE_SECONDS, WebhookVerificationFailure
from .types import AnyWebhookEvent

__all__ = ["HeaderSource", "RawBody", "sign_webhook_payload", "verify_webhook"]

RawBody = Union[bytes, bytearray, memoryview, str]  # noqa: UP007 - a runtime alias, kept readable in IDEs
"""A request body as received. A ``str`` is read as UTF-8."""

HeaderSource = Union[Mapping[str, Any], Iterable[tuple[str, Any]]]  # noqa: UP007
"""Request headers: a dict, a framework's headers object, or (name, value) pairs. Names match in any case."""

_TIMESTAMP = re.compile(r"[0-9]{1,12}")
_CANDIDATE = re.compile(r"[0-9a-fA-F]{64}")


def require_secret(secret: str) -> None:
    # HMAC signs with an empty key without complaint, and anyone can make that signature.
    if not secret:
        raise ValueError("secret is required: it is empty or missing, so check the environment variable it comes from")


def _to_bytes(body: RawBody) -> bytes:
    return body.encode("utf-8") if isinstance(body, str) else bytes(body)


def _hmac_hex(secret: str, timestamp: int | str, body: bytes) -> str:
    mac = hmac.new(secret.encode("utf-8"), f"{timestamp}.".encode(), hashlib.sha256)
    mac.update(body)
    return mac.hexdigest()


def sign_webhook_payload(raw_body: RawBody, secret: str, timestamp: int | None = None) -> str:
    """Returns the ``X-IQWorks-Signature`` value for a body: ``t=<unix seconds>,v1=<hex HMAC-SHA256 of "<t>.<body>">``.

    Args:
        raw_body: The exact bytes to send.
        secret: The signing secret.
        timestamp: Unix seconds to sign with; defaults to now.

    Raises:
        ValueError: When the secret is empty.
    """
    require_secret(secret)
    ts = int(time.time()) if timestamp is None else timestamp
    return f"t={ts},v1={_hmac_hex(secret, ts, _to_bytes(raw_body))}"


def _malformed(message: str) -> WebhookVerificationError:
    return WebhookVerificationError(WebhookVerificationFailure.MALFORMED_SIGNATURE, message)


def _header_text(value: Any) -> str:
    if isinstance(value, bytes):
        return value.decode("latin-1")
    if isinstance(value, str):
        return value
    raise _malformed(f"The {SIGNATURE_HEADER} header is not text")


def _read_header(headers: HeaderSource, name: str) -> str | None:
    """Every value of the header, in the order received, joined with ", " as fetch's Headers joins them."""
    wanted = name.lower()
    items = headers.items() if isinstance(headers, Mapping) or hasattr(headers, "items") else headers
    values: list[str] = []
    for key, value in items:  # type: ignore[union-attr]
        if isinstance(key, str) and key.lower() == wanted:
            if isinstance(value, (list, tuple)):
                values.extend(_header_text(v) for v in value)
            else:
                values.append(_header_text(value))
    return ", ".join(values) if values else None


def _parse_signature(header: str) -> tuple[str, list[str]] | None:
    """The last ``t`` and every ``v1`` of exactly 64 hex characters.

    The first ``=`` splits each part, and key and value are trimmed as JavaScript trims, so a NEL or
    U+001C left on a ``t`` or ``v1`` makes it malformed, as on the server.
    """
    timestamp: str | None = None
    candidates: list[str] = []
    for piece in header.split(","):
        eq = piece.find("=")
        if eq <= 0:
            continue
        key, value = js_trim(piece[:eq]), js_trim(piece[eq + 1 :])
        if key == "t":
            timestamp = value
        elif key == "v1" and _CANDIDATE.fullmatch(value):
            candidates.append(value.lower())
    if timestamp is None or not _TIMESTAMP.fullmatch(timestamp) or not candidates:
        return None
    return timestamp, candidates


def _reject_constant(name: str) -> None:
    raise ValueError(f"{name} is not JSON")


def verify_webhook(
    raw_body: RawBody,
    headers: HeaderSource,
    secret: str,
    *,
    tolerance_seconds: int | None = None,
    now: int | None = None,
) -> AnyWebhookEvent:
    """Checks a webhook from ConsentIQ against its subscription's signing secret and returns the parsed event.

    Pass the raw request bytes: the signature covers them, so a body parsed and re-serialized first will
    not verify.

    Args:
        raw_body: The request body exactly as received.
        headers: The request headers. The signature header is found in any case, and a header sent more
            than once (a list value, or repeated pairs) is read as its values joined with ", ".
        secret: The subscription's signing secret.
        tolerance_seconds: How far the signature's timestamp may be from now, either way. Defaults to 300.
        now: Unix seconds to check the timestamp against; defaults to now.

    Raises:
        ValueError: When the secret is empty or tolerance_seconds is negative.
        WebhookVerificationError: When the webhook does not verify. Its ``reason`` is one of
            ``missing_signature``, ``malformed_signature``, ``timestamp_out_of_tolerance``,
            ``signature_mismatch`` or ``invalid_payload``.
    """
    require_secret(secret)
    if tolerance_seconds is not None and (
        isinstance(tolerance_seconds, bool) or not isinstance(tolerance_seconds, int) or tolerance_seconds < 0
    ):
        raise ValueError("tolerance_seconds must be a whole number of seconds, 0 or more")
    header = _read_header(headers, SIGNATURE_HEADER)
    if not header:
        raise WebhookVerificationError(
            WebhookVerificationFailure.MISSING_SIGNATURE, f"The {SIGNATURE_HEADER} header is missing"
        )
    parts = _parse_signature(header)
    if parts is None:
        raise _malformed(f"The {SIGNATURE_HEADER} header is not t=<seconds>,v1=<64 hex>")
    timestamp, candidates = parts

    tolerance = SIGNATURE_TOLERANCE_SECONDS if tolerance_seconds is None else tolerance_seconds
    current = int(time.time()) if now is None else now
    if abs(current - int(timestamp)) > tolerance:
        raise WebhookVerificationError(
            WebhookVerificationFailure.TIMESTAMP_OUT_OF_TOLERANCE, "The signature timestamp is too far from now"
        )

    body = _to_bytes(raw_body)
    expected = _hmac_hex(secret, timestamp, body)
    matched = False
    for candidate in candidates:
        # Every candidate is compared, so the time taken does not say which one matched.
        matched |= hmac.compare_digest(candidate, expected)
    if not matched:
        raise WebhookVerificationError(
            WebhookVerificationFailure.SIGNATURE_MISMATCH, "The signature does not match this body and secret"
        )

    try:
        event = json.loads(body.decode("utf-8"), parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        raise WebhookVerificationError(WebhookVerificationFailure.INVALID_PAYLOAD, "The body is not JSON") from None
    if not isinstance(event, dict) or not isinstance(event.get("type"), str):
        raise WebhookVerificationError(WebhookVerificationFailure.INVALID_PAYLOAD, "The body is not a ConsentIQ event")
    return event  # type: ignore[return-value]
