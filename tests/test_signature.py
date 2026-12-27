from __future__ import annotations

import json

import pytest

from consentiq import (
    WebhookVerificationError,
    WebhookVerificationFailure,
    is_consent_event,
    is_dsr_event,
    sign_webhook_payload,
    verify_webhook,
)

SECRET = "whsec_test"
NOW = 1_800_000_000
EVENT = {"id": "evt_1", "type": "consent.created", "data": {"consent_record_id": "r1"}}
BODY = json.dumps(EVENT, separators=(",", ":"))


def signed(body: str | bytes = BODY, timestamp: int = NOW) -> dict[str, str]:
    return {"X-IQWorks-Signature": sign_webhook_payload(body, SECRET, timestamp)}


def reason(body: str | bytes, headers: object, **options: int) -> str:
    with pytest.raises(WebhookVerificationError) as caught:
        verify_webhook(body, headers, SECRET, now=NOW, **options)  # type: ignore[arg-type]
    return caught.value.reason


def test_round_trips_a_signed_body_as_str_or_bytes() -> None:
    event = verify_webhook(BODY, signed(), SECRET, now=NOW)
    assert event["type"] == "consent.created"
    assert is_consent_event(event) and not is_dsr_event(event)
    assert verify_webhook(BODY.encode(), signed(BODY.encode()), SECRET, now=NOW) == event
    assert verify_webhook(bytearray(BODY.encode()), signed(), SECRET, now=NOW) == event


def test_finds_the_header_in_any_case_shape() -> None:
    value = signed()["X-IQWorks-Signature"]
    assert verify_webhook(BODY, {"x-iqworks-signature": value}, SECRET, now=NOW)
    assert verify_webhook(BODY, {"X-IQWORKS-SIGNATURE": [value]}, SECRET, now=NOW)
    assert verify_webhook(BODY, [("Content-Type", "application/json"), ("x-iqworks-signature", value)], SECRET, now=NOW)


def test_signs_with_the_current_time_by_default() -> None:
    header = sign_webhook_payload(BODY, SECRET)
    assert verify_webhook(BODY, {"x-iqworks-signature": header}, SECRET)


def test_honours_a_custom_tolerance() -> None:
    assert reason(BODY, signed(timestamp=NOW - 61), tolerance_seconds=60) == "timestamp_out_of_tolerance"
    assert verify_webhook(BODY, signed(timestamp=NOW - 60), SECRET, now=NOW, tolerance_seconds=60)


def test_reports_the_reason_as_the_generated_failure_enum() -> None:
    assert reason(BODY, {}) is WebhookVerificationFailure.MISSING_SIGNATURE


def test_reports_each_failure_reason() -> None:
    assert reason(BODY, {}) == "missing_signature"
    assert reason(BODY, {"x-iqworks-signature": []}) == "missing_signature"
    assert reason(BODY, {"x-iqworks-signature": "t=,v1=ab"}) == "malformed_signature"
    assert reason(BODY.replace("created", "updated"), signed()) == "signature_mismatch"
    not_utf8 = b"\xff\xfe"
    assert reason(not_utf8, signed(not_utf8)) == "invalid_payload"


@pytest.mark.parametrize("secret", ["", None])
def test_refuses_an_empty_secret_everywhere(secret: str | None) -> None:
    with pytest.raises(ValueError, match="secret"):
        sign_webhook_payload(BODY, secret)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="secret"):
        verify_webhook(BODY, signed(), secret)  # type: ignore[arg-type]


@pytest.mark.parametrize("body", ['{"type":"consent.created","n":NaN}', '{"type":"x","n":Infinity}', "[" * 100_000])
def test_refuses_non_standard_or_runaway_json(body: str) -> None:
    assert reason(body, signed(body)) == "invalid_payload"


def test_a_header_that_is_not_text_is_malformed() -> None:
    assert reason(BODY, {"x-iqworks-signature": 12345}) == "malformed_signature"


def test_joins_a_header_sent_more_than_once() -> None:
    t, v1 = signed()["X-IQWorks-Signature"].split(",")
    assert verify_webhook(BODY, {"x-iqworks-signature": [t, v1]}, SECRET, now=NOW)
    assert verify_webhook(BODY, [("X-IQWorks-Signature", t), ("x-iqworks-signature", v1)], SECRET, now=NOW)


def test_accepts_either_secret_during_a_rotation() -> None:
    old = sign_webhook_payload(BODY, "whsec_old", NOW).split("v1=")[1]
    header = f"{signed()['X-IQWorks-Signature']},v1={old}"
    assert verify_webhook(BODY, {"x-iqworks-signature": header}, SECRET, now=NOW)
    assert verify_webhook(BODY, {"x-iqworks-signature": header}, "whsec_old", now=NOW)


def test_refuses_a_negative_tolerance() -> None:
    with pytest.raises(ValueError, match="tolerance_seconds"):
        verify_webhook(BODY, signed(), SECRET, tolerance_seconds=-1)
