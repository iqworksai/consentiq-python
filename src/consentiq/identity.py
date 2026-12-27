from __future__ import annotations

import hashlib
import hmac
import re
import time

from ._text import JS_WHITESPACE_CLASS as _JS_WHITESPACE
from ._text import js_trim
from .generated import (
    IDENTITY_TOKEN_DEFAULT_TTL_SECONDS,
    IDENTITY_TOKEN_TTL_SECONDS_MAX,
    IDENTITY_TOKEN_TTL_SECONDS_MIN,
    IDENTITY_TOKEN_VERSION,
)
from .signature import require_secret

__all__ = ["normalize_identifier", "sign_identity_token"]

_PHONE_SEPARATORS = re.compile(f"[{_JS_WHITESPACE}().-]")
# Eight digits at least, so a number too short to be valid is refused as the server refuses it. Niue (+683)
# and Tokelau (+690) have valid seven-digit numbers, which this refuses too: send those with identity_token.
_E164 = re.compile(r"\+[1-9][0-9]{7,14}")
_EMAIL = re.compile(f"[^{_JS_WHITESPACE}@]+@[^{_JS_WHITESPACE}@]+\\.[^{_JS_WHITESPACE}@]+")
_EMAIL_MAX_LENGTH = 254


def normalize_identifier(identifier: str) -> str:
    """Normalizes an identifier as ConsentIQ does before it checks a token, and refuses one the server would refuse.

    Trimming and lowercasing follow JavaScript's ``trim`` and ``toLowerCase``, as the server's do. An email
    is trimmed and lowercased, and must be a single address with a dot in its domain. A phone
    number must already carry its country code, because the server's own phone parsing cannot be
    reproduced here and a guess would sign a token the server refuses.

    Raises:
        ValueError: When ConsentIQ would refuse the identifier.
    """
    trimmed = js_trim(identifier)
    if "@" in trimmed:
        # Counted in UTF-16 units, as the server's string length is.
        if len(trimmed.encode("utf-16-le")) // 2 > _EMAIL_MAX_LENGTH or not _EMAIL.fullmatch(trimmed):
            raise ValueError("An email must be a single address such as person@example.com")
        return trimmed.lower()
    phone = _PHONE_SEPARATORS.sub("", trimmed)
    if not _E164.fullmatch(phone):
        raise ValueError("A phone number must be in E.164 form with its country code, for example +919876543210")
    return phone


def sign_identity_token(
    identifier: str,
    consent_point_token: str,
    secret: str,
    *,
    ttl_seconds: int = IDENTITY_TOKEN_DEFAULT_TTL_SECONDS,
    now: int | None = None,
) -> str:
    """Signs a v2 identity token: ``v2.<expiry>.<hex HMAC-SHA512 of "<identifier>:<consent point token>:<expiry>">``.

    Args:
        identifier: The person's email, or phone number in E.164 form such as +919876543210.
        consent_point_token: The consent point token of the consent page.
        secret: The property's identity secret, from the property's Credentials in ConsentIQ.
        ttl_seconds: How long the token stays valid, 1 to 3600 seconds. Defaults to 600.
        now: Unix seconds to count the expiry from; defaults to now.

    Raises:
        ValueError: When the secret is empty, the identifier would be refused, or ttl_seconds is out of range.
    """
    require_secret(secret)
    if (
        isinstance(ttl_seconds, bool)
        or not isinstance(ttl_seconds, int)
        or not IDENTITY_TOKEN_TTL_SECONDS_MIN <= ttl_seconds <= IDENTITY_TOKEN_TTL_SECONDS_MAX
    ):
        low, high = IDENTITY_TOKEN_TTL_SECONDS_MIN, IDENTITY_TOKEN_TTL_SECONDS_MAX
        raise ValueError(f"ttl_seconds must be a whole number from {low} to {high}")
    exp = (int(time.time()) if now is None else now) + ttl_seconds
    normalized = normalize_identifier(identifier)
    message = f"{normalized}:{consent_point_token}:{exp}".encode()
    mac = hmac.new(secret.encode("utf-8"), message, hashlib.sha512).hexdigest()
    return f"{IDENTITY_TOKEN_VERSION}.{exp}.{mac}"
