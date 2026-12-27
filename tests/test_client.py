from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any

import pytest

import consentiq
from conftest import CAPTURED, FakeTransport, answer, consent_point, ok, problem
from consentiq import ConsentIQ, ConsentIQError, InboundWebhook, RecordConsentResult

pytestmark = pytest.mark.usefixtures("no_sleep")


def make(transport: FakeTransport, **options: Any) -> ConsentIQ:
    settings: dict[str, Any] = {"api_key": "iqk_test", "identity_secret": "id-secret", "retries": 1}
    settings.update(options)
    base_url = settings.pop("base_url", "https://consent.example.com/")
    return ConsentIQ(base_url, transport=transport, **settings)


def test_requires_an_http_base_url() -> None:
    for bad in ("", "consent.example.com", None):
        with pytest.raises(ValueError, match="base_url"):
            ConsentIQ(bad)  # type: ignore[arg-type]


def test_refuses_an_api_key_with_a_line_break() -> None:
    for bad in ("iqk_a\r\nx-evil: 1", "iqk_a\n"):
        with pytest.raises(ValueError, match="api_key"):
            ConsentIQ("https://consent.example.com", api_key=bad)


def test_keeps_secrets_out_of_its_repr() -> None:
    client = ConsentIQ("https://consent.example.com", api_key="iqk_secret", identity_secret="id_secret")
    assert "secret" not in repr(client)
    endpoint = client.inbound_webhook("https://consent.example.com/api/public/webhooks/in/x", "whsec_secret")
    assert "secret" not in repr(endpoint)


def test_the_inbound_webhook_uses_the_clients_own_transport() -> None:
    client = ConsentIQ("https://consent.example.com")
    endpoint = client.inbound_webhook("https://consent.example.com/api/public/webhooks/in/x", "s")
    assert endpoint._http.transport is client._http.transport


def test_drops_every_trailing_slash_from_the_base_url() -> None:
    t = FakeTransport(consent_point())
    make(t, base_url="https://consent.example.com//base///").consent_points.get("t")
    assert t.requests[0].url == "https://consent.example.com//base/api/public/consent-point/t"


def test_refuses_an_empty_consent_point_token_before_sending() -> None:
    t = FakeTransport(ok({}))
    with pytest.raises(ValueError, match="token"):
        make(t).consent_points.get("")
    assert t.requests == []


def test_a_consent_point_missing_a_required_field_is_invalid() -> None:
    body = json.loads(consent_point().body)
    del body["languages"]
    t = FakeTransport(answer(200, body))
    with pytest.raises(ConsentIQError) as caught:
        make(t, retries=3).consent_points.get("t")
    assert (caught.value.error_code, caught.value.may_have_succeeded) == ("INVALID_RESPONSE", True)
    assert len(t.requests) == 1


def test_reads_a_consent_point_with_and_without_a_language() -> None:
    t = FakeTransport(consent_point())
    client = make(t)
    assert client.consent_points.get("t/1")["token"] == "t"
    assert t.requests[0].url == "https://consent.example.com/api/public/consent-point/t%2F1"
    assert t.requests[0].method == "GET"
    assert t.requests[0].body is None
    client.consent_points.get("t", lang="hi")
    assert t.requests[1].url == "https://consent.example.com/api/public/consent-point/t?lang=hi"


class TestRecord:
    def test_posts_mode_api_with_the_key_and_a_generated_idempotency_key(self) -> None:
        t = FakeTransport(ok({"consentId": "c1", "proofHash": "p1"}))
        result = make(t).consents.record(token="t", email="a@b.co", items={"i1": True, "i2": False})
        assert result == RecordConsentResult(consent_id="c1", proof_hash="p1", replayed=False, consent=None)
        req = t.requests[0]
        assert req.method == "POST"
        assert req.url == "https://consent.example.com/api/public/collect"
        assert req.headers["authorization"] == "Bearer iqk_test"
        assert req.headers["content-type"] == "application/json"
        assert re.fullmatch(r"[0-9a-f-]{36}", req.headers["idempotency-key"])
        assert t.json() == {
            "token": "t",
            "mode": "api",
            "email": "a@b.co",
            "consentItemConsents": {"i1": True, "i2": False},
        }

    def test_sends_every_optional_field_a_refusal_and_the_callers_key_and_reports_a_replay(self) -> None:
        t = FakeTransport(
            ok({"consentId": "c1", "proofHash": "p1", "consent": CAPTURED}, {"Idempotent-Replayed": "true"})
        )
        result = make(t).consents.record(
            token="t",
            phone="9876543210",
            phone_country="IN",
            refusal=True,
            channel=consentiq.ServerChannel.IVR,
            evidence_ref="call-1",
            lang="hi",
            identity_token="v2.1.a",
            idempotency_key="order-12345",
        )
        assert result.replayed is True
        assert result.consent == CAPTURED
        assert t.requests[0].headers["idempotency-key"] == "order-12345"
        assert t.json() == {
            "token": "t",
            "mode": "api",
            "phone": "9876543210",
            "phoneCountry": "IN",
            "refusal": True,
            "channel": "ivr",
            "evidenceRef": "call-1",
            "lang": "hi",
            "identityToken": "v2.1.a",
        }

    def test_retries_a_lost_answer_with_the_same_idempotency_key(self) -> None:
        t = FakeTransport(ConnectionResetError("reset"), ok({"consentId": "c1", "proofHash": "p1"}))
        make(t).consents.record(token="t", email="a@b.co", items={"i1": True})
        keys = [r.headers["idempotency-key"] for r in t.requests]
        assert len(keys) == 2
        assert keys[0] == keys[1]
        assert t.requests[0].body == t.requests[1].body

    def test_retries_5xx_and_429_with_the_same_key_and_the_callers_key(self) -> None:
        t = FakeTransport(problem(503), problem(429), problem(500), ok({"consentId": "c1", "proofHash": "p1"}))
        make(t, retries=3).consents.record(token="t", email="a@b.co", items={"i1": True}, idempotency_key="order-777")
        assert [r.headers["idempotency-key"] for r in t.requests] == ["order-777"] * 4

    def test_a_timeout_after_send_may_have_succeeded_and_carries_the_generated_key(self) -> None:
        t = FakeTransport(TimeoutError("timed out"))
        with pytest.raises(ConsentIQError) as caught:
            make(t).consents.record(token="t", email="a@b.co", items={"i1": True})
        err = caught.value
        assert err.error_code == "TIMEOUT"
        assert err.status == 0
        assert err.may_have_succeeded is True
        assert err.idempotency_key == t.requests[0].headers["idempotency-key"]
        assert len(t.requests) == 2

    def test_maps_a_problem_body_onto_the_error(self) -> None:
        t = FakeTransport(problem(400, errorCode="VALIDATION_ERROR", field="consentItemConsents"))
        with pytest.raises(ConsentIQError) as caught:
            make(t).consents.record(token="t", email="a@b.co", items={}, idempotency_key="order-12345")
        err = caught.value
        assert (err.status, err.error_code, err.field, str(err)) == (
            400,
            "VALIDATION_ERROR",
            "consentItemConsents",
            "failed 400",
        )
        assert err.may_have_succeeded is False
        assert err.idempotency_key == "order-12345"
        assert err.body is not None and err.body["errorCode"] == "VALIDATION_ERROR"
        assert len(t.requests) == 1

    def test_a_reused_key_conflict_is_not_retried(self) -> None:
        t = FakeTransport(problem(409, errorCode="CONFLICT", code="idempotency_key_reused"))
        with pytest.raises(ConsentIQError) as caught:
            make(t, retries=3).consents.record(
                token="t", email="a@b.co", items={"i1": True}, idempotency_key="order-12345"
            )
        assert caught.value.conflict_code == consentiq.ConflictCode.IDEMPOTENCY_KEY_REUSED
        assert caught.value.error_code == "CONFLICT"
        assert caught.value.may_have_succeeded is False
        assert len(t.requests) == 1

    def test_an_in_progress_conflict_is_retried_with_the_same_key(self) -> None:
        t = FakeTransport(
            problem(409, errorCode="CONFLICT", code="idempotency_in_progress"),
            ok({"consentId": "c1", "proofHash": "p1"}, {"idempotent-replayed": "true"}),
        )
        result = make(t).consents.record(token="t", email="a@b.co", items={"i1": True})
        assert result.replayed is True
        assert t.requests[0].headers["idempotency-key"] == t.requests[1].headers["idempotency-key"]

    def test_an_in_progress_conflict_that_outlasts_the_retries_may_have_succeeded(self) -> None:
        t = FakeTransport(problem(409, errorCode="CONFLICT", code="idempotency_in_progress"))
        with pytest.raises(ConsentIQError) as caught:
            make(t).consents.record(token="t", email="a@b.co", items={"i1": True})
        assert caught.value.status == 409
        assert caught.value.may_have_succeeded is True

    def test_needs_an_api_key(self) -> None:
        with pytest.raises(ValueError, match="api_key"):
            make(FakeTransport(ok({})), api_key=None).consents.record(token="t", email="a@b.co", items={})

    def test_needs_one_identifier_and_one_decision(self) -> None:
        records = make(FakeTransport(ok({}))).consents
        with pytest.raises(ValueError, match="email or phone"):
            records.record(token="t", items={})
        with pytest.raises(ValueError, match="email or phone"):
            records.record(token="t", email="a@b.co", phone="+919876543210", items={})
        with pytest.raises(ValueError, match="items or refusal"):
            records.record(token="t", email="a@b.co")
        with pytest.raises(ValueError, match="items or refusal"):
            records.record(token="t", email="a@b.co", items={}, refusal=True)

    def test_an_answer_without_a_proof_hash_is_invalid_and_not_retried(self) -> None:
        t = FakeTransport(ok({"consentId": "c1"}))
        with pytest.raises(ConsentIQError) as caught:
            make(t, retries=3).consents.record(token="t", email="a@b.co", items={"i1": True})
        assert caught.value.error_code == "INVALID_RESPONSE"
        assert caught.value.may_have_succeeded is True
        assert len(t.requests) == 1

    def test_a_nested_model_missing_a_field_is_invalid_and_not_retried(self) -> None:
        broken = {**CAPTURED, "privacyNotice": {"id": "n1"}}
        t = FakeTransport(ok({"consentId": "c1", "proofHash": "p1", "consent": broken}))
        with pytest.raises(ConsentIQError) as caught:
            make(t, retries=3).consents.record(token="t", email="a@b.co", items={"i1": True})
        assert caught.value.error_code == "INVALID_RESPONSE"
        assert "answer.consent.privacyNotice is missing version" in caught.value.message
        assert len(t.requests) == 1


class TestStatus:
    def test_signs_an_identity_token_with_the_identity_secret(self) -> None:
        t = FakeTransport(ok({"skip": True, "consentId": "c9", "redirectUrl": "https://r"}))
        result = make(t).consents.status(token="t", identifier="A@b.co")
        assert (result.skip, result.consent_id, result.redirect_url) == (True, "c9", "https://r")
        assert t.requests[0].url == "https://consent.example.com/api/public/consent-status"
        assert re.fullmatch(r"v2\.\d+\.[0-9a-f]{128}", t.json()["identityToken"])
        assert t.json()["identifier"] == "A@b.co"
        assert "idempotency-key" not in t.requests[0].headers
        assert "authorization" not in t.requests[0].headers

    def test_asks_for_a_signed_redirect_only_when_given_one(self) -> None:
        t = FakeTransport(ok({"skip": False}))
        client = make(t)
        client.consents.status(token="t", identifier="a@b.co", redirect="https://shop.example.com/next")
        assert t.json()["redirect"] == "https://shop.example.com/next"
        client.consents.status(token="t", identifier="a@b.co")
        assert "redirect" not in t.json(1)

    def test_sends_a_given_token_as_is_and_reads_a_bare_answer(self) -> None:
        t = FakeTransport(ok({"skip": False}))
        result = make(t, identity_secret=None).consents.status(token="t", identifier="a@b.co", identity_token="v2.9.x")
        assert (result.skip, result.consent_id, result.redirect_url) == (False, None, None)
        assert t.json()["identityToken"] == "v2.9.x"

    def test_needs_a_secret_or_a_token(self) -> None:
        with pytest.raises(ValueError, match="identity_secret"):
            make(FakeTransport(ok({})), identity_secret=None).consents.status(token="t", identifier="a@b.co")

    def test_refuses_an_identifier_the_server_would_refuse(self) -> None:
        t = FakeTransport(ok({}))
        with pytest.raises(ValueError, match=r"E\.164"):
            make(t).consents.status(token="t", identifier="09876543210")
        assert t.requests == []


def test_hands_out_an_inbound_webhook_sharing_its_settings() -> None:
    t = FakeTransport(answer(202, {"success": True, "event_id": "srv-1", "status": "accepted"}))
    endpoint = make(t).inbound_webhook("https://consent.example.com/api/public/webhooks/in/x", "s")
    assert isinstance(endpoint, InboundWebhook)
    endpoint.assert_consent(identifier={"type": "email", "value": "a@b.co"}, decisions={"i1": True})
    assert len(t.requests) == 1


def test_reports_the_version_pyproject_publishes() -> None:
    root = Path(__file__).resolve().parent.parent
    project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    assert project["name"] == "consentiq"
    assert consentiq.SDK_VERSION == consentiq.__version__ == "0.1.0"


def test_exports_every_name_it_lists() -> None:
    for name in consentiq.__all__:
        assert hasattr(consentiq, name), name
