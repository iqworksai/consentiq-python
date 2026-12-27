"""Every case in the shared ConsentIQ conformance vectors. A missing vectors file fails the run, never skips it."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

from consentiq import (
    ConsentIQ,
    HttpResponse,
    WebhookVerificationError,
    normalize_identifier,
    sign_identity_token,
    sign_webhook_payload,
    verify_webhook,
)
from consentiq.client import is_valid_idempotency_key
from consentiq.generated import (
    IDEMPOTENCY_HEADER,
    IDEMPOTENCY_KEY_PATTERN_ECMA,
    IDENTITY_TOKEN_TTL_SECONDS_MAX,
    SIGNATURE_HEADER,
    SIGNATURE_TOLERANCE_SECONDS,
    WEBHOOK_VERIFICATION_FAILURES,
)

_DEFAULT = Path(__file__).resolve().parent.parent / "consentiq-sdk-tests" / "vectors" / "vectors.json"
VECTORS_PATH = Path(os.environ.get("CONSENTIQ_SDK_VECTORS", _DEFAULT))

if not VECTORS_PATH.is_file():
    raise FileNotFoundError(
        f"Conformance vectors not found at {VECTORS_PATH}. Check out iqworksai/consentiq-sdk-tests into "
        "./consentiq-sdk-tests or set CONSENTIQ_SDK_VECTORS to its vectors/vectors.json."
    )

VECTORS: dict[str, Any] = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))


def _cases(group: list[dict[str, Any]]) -> Any:
    return pytest.mark.parametrize("case", group, ids=[c.get("id", c.get("key")) for c in group])


def test_protocol_constants_match_the_vectors() -> None:
    assert VECTORS["identityToken"]["maxTtlSeconds"] == IDENTITY_TOKEN_TTL_SECONDS_MAX
    assert VECTORS["webhookSignature"]["header"] == SIGNATURE_HEADER.lower()
    assert VECTORS["webhookSignature"]["toleranceSeconds"] == SIGNATURE_TOLERANCE_SECONDS
    assert VECTORS["idempotencyKey"]["header"] == IDEMPOTENCY_HEADER
    assert VECTORS["idempotencyKey"]["pattern"] == IDEMPOTENCY_KEY_PATTERN_ECMA
    outcomes = {case["expected"] for case in VECTORS["webhookSignature"]["verify"]}
    assert outcomes - {"ok"} <= set(WEBHOOK_VERIFICATION_FAILURES)


def test_every_group_has_the_pinned_number_of_cases() -> None:
    counts = {
        "identityToken.normalization": len(VECTORS["identityToken"]["normalization"]),
        "identityToken.sign": len(VECTORS["identityToken"]["sign"]),
        "webhookSignature.sign": len(VECTORS["webhookSignature"]["sign"]),
        "webhookSignature.verify": len(VECTORS["webhookSignature"]["verify"]),
        "idempotencyKey.cases": len(VECTORS["idempotencyKey"]["cases"]),
    }
    assert counts == {
        "identityToken.normalization": 32,
        "identityToken.sign": 4,
        "webhookSignature.sign": 3,
        "webhookSignature.verify": 56,
        "idempotencyKey.cases": 19,
    }


@_cases(VECTORS["identityToken"]["normalization"])
def test_identifier_normalization(case: dict[str, Any]) -> None:
    expected = case["expected"]
    try:
        result = normalize_identifier(case["input"])
    except ValueError:
        assert expected is None or case.get("sdkMayRefuse") is True, (
            f"refused an identifier the SDK must accept: {case}"
        )
        return
    assert expected is not None, f"accepted an identifier the SDK must refuse: {case}"
    assert result == expected


@_cases(VECTORS["identityToken"]["sign"])
def test_identity_token_signing(case: dict[str, Any]) -> None:
    token = sign_identity_token(
        case["identifier"],
        case["consentPointToken"],
        case["secret"],
        ttl_seconds=case["ttlSeconds"],
        now=case["now"],
    )
    assert token == case["expected"]


@_cases(VECTORS["webhookSignature"]["sign"])
def test_webhook_signing(case: dict[str, Any]) -> None:
    assert sign_webhook_payload(case["body"], case["secret"], case["timestamp"]) == case["expected"]


@_cases(VECTORS["webhookSignature"]["verify"])
def test_webhook_verification(case: dict[str, Any]) -> None:
    try:
        event = verify_webhook(case["body"], case["headers"], case["secret"], now=case["now"])
    except WebhookVerificationError as error:
        outcome = error.reason
    else:
        assert isinstance(event["type"], str)
        outcome = "ok"
    assert outcome == case["expected"]


@_cases(VECTORS["idempotencyKey"]["cases"])
def test_idempotency_key_validity(case: dict[str, Any]) -> None:
    assert is_valid_idempotency_key(case["key"]) is case["valid"]


@_cases(VECTORS["idempotencyKey"]["cases"])
def test_record_refuses_an_invalid_key_before_sending(case: dict[str, Any]) -> None:
    sent: list[Any] = []

    def transport(request: Any) -> Any:
        sent.append(request)
        return HttpResponse(200, b'{"success":true,"consentId":"c1","proofHash":"p1"}')

    client = ConsentIQ("https://consent.example.com", api_key="iqk_test", transport=transport)
    record = lambda: client.consents.record(  # noqa: E731
        token="t", email="a@example.com", items={"i1": True}, idempotency_key=case["key"]
    )
    if case["valid"]:
        record()
        assert sent[0].headers[IDEMPOTENCY_HEADER.lower()] == case["key"]
    else:
        with pytest.raises(ValueError, match="idempotency_key"):
            record()
        assert sent == []
