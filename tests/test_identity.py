from __future__ import annotations

import hashlib
import hmac
import re
import time

import pytest

from consentiq import normalize_identifier, sign_identity_token


def test_signs_the_normalized_identifier() -> None:
    token = sign_identity_token(" Person@Example.com ", "cp_1", "s3cret", ttl_seconds=60, now=1_000)
    mac = hmac.new(b"s3cret", b"person@example.com:cp_1:1060", hashlib.sha512).hexdigest()
    assert token == f"v2.1060.{mac}"


def test_counts_the_expiry_from_now_by_default() -> None:
    before = int(time.time())
    exp = int(sign_identity_token("+919876543210", "cp", "s").split(".")[1])
    assert before + 600 <= exp <= int(time.time()) + 600


@pytest.mark.parametrize("ttl", [0, 3601, 1.5, True, -1])
def test_refuses_a_ttl_out_of_range(ttl: object) -> None:
    with pytest.raises(ValueError, match="ttl_seconds"):
        sign_identity_token("a@b.co", "cp", "s", ttl_seconds=ttl)  # type: ignore[arg-type]


def test_accepts_the_ttl_bounds() -> None:
    assert re.fullmatch(r"v2\.3601\.[0-9a-f]{128}", sign_identity_token("a@b.co", "cp", "s", ttl_seconds=3600, now=1))
    assert sign_identity_token("a@b.co", "cp", "s", ttl_seconds=1, now=1).startswith("v2.2.")


@pytest.mark.parametrize("secret", ["", None])
def test_refuses_an_empty_secret(secret: str | None) -> None:
    with pytest.raises(ValueError, match="secret"):
        sign_identity_token("a@b.co", "cp", secret)  # type: ignore[arg-type]


def test_refuses_identifiers_the_server_refuses() -> None:
    for bad in ["a@b", "a@@b.co", "x" * 250 + "@b.co", "+12345", "+91 98765 4321O", ""]:
        with pytest.raises(ValueError):
            normalize_identifier(bad)


def test_strips_a_trailing_newline_and_refuses_non_ascii_digits() -> None:
    assert normalize_identifier("+919876543210\n") == "+919876543210"
    with pytest.raises(ValueError):
        normalize_identifier("+9198765432\u0661\u0662")
