from __future__ import annotations

import re
from datetime import UTC, datetime

import pytest

from conftest import FakeTransport, answer
from consentiq import InboundResult, InboundWebhook, verify_webhook

URL = "https://consent.example.com/api/public/webhooks/in/0b8f0e8e-0000-4000-8000-000000000001"
SECRET = "endpoint-secret"
UUID = r"[0-9a-f-]{36}"


def accepted() -> object:
    return answer(202, {"success": True, "event_id": "srv-1", "status": "accepted"})


def make(*steps: object) -> tuple[InboundWebhook, FakeTransport]:
    t = FakeTransport(*(steps or (accepted(),)))  # type: ignore[arg-type]
    return InboundWebhook(URL, SECRET, transport=t, retries=2, base_delay=0.001), t


def test_refuses_a_bad_url_or_a_missing_secret() -> None:
    with pytest.raises(ValueError, match="url"):
        InboundWebhook("ftp://x", SECRET)
    with pytest.raises(ValueError, match="secret"):
        InboundWebhook(URL, "")


def test_sends_a_signed_consent_asserted_that_the_receiver_can_verify() -> None:
    endpoint, t = make()
    at = datetime(2026, 12, 17, 10, 0, tzinfo=UTC)
    result = endpoint.assert_consent(
        identifier={"type": "email", "value": "a@b.co"}, decisions={"i1": True}, event_id="crm-1", occurred_at=at
    )
    assert result == InboundResult(event_id="crm-1", id="srv-1", status="accepted", duplicate=False)
    req = t.requests[0]
    assert (req.method, req.url) == ("POST", URL)
    assert t.json() == {
        "event_id": "crm-1",
        "type": "consent.asserted",
        "occurred_at": "2026-12-17T10:00:00.000Z",
        "identifier": {"type": "email", "value": "a@b.co"},
        "decisions": {"i1": True},
    }
    assert req.body is not None
    event = verify_webhook(req.body, req.headers, SECRET)
    assert event["type"] == "consent.asserted"


def test_generates_an_event_id_and_timestamp_and_passes_a_string_time_through() -> None:
    endpoint, t = make()
    first = endpoint.withdraw_consent(identifier={"type": "phone", "value": "+919876543210"}, decisions={"i1": False})
    assert re.fullmatch(UUID, first.event_id)
    assert t.json()["type"] == "consent.withdrawn"
    assert t.json()["event_id"] == first.event_id
    assert datetime.fromisoformat(t.json()["occurred_at"])
    endpoint.withdraw_consent(
        identifier={"type": "email", "value": "a@b.co"}, decisions={"i1": False}, occurred_at="2026-12-01T00:00:00Z"
    )
    assert t.json(1)["occurred_at"] == "2026-12-01T00:00:00Z"


def test_resends_the_same_event_id_after_a_lost_answer(no_sleep: list[float]) -> None:
    endpoint, t = make(ConnectionResetError("reset"), accepted())
    endpoint.assert_consent(identifier={"type": "email", "value": "a@b.co"}, decisions={"i1": True})
    assert t.requests[0].body == t.requests[1].body
    assert t.json(0)["event_id"] == t.json(1)["event_id"]


def test_updates_a_dsr_status_and_reports_a_duplicate() -> None:
    applied = answer(200, {"success": True, "event_id": "srv-2", "status": "applied", "duplicate": True})
    endpoint, t = make(applied)
    result = endpoint.update_dsr_status(request_id="DSR-0042", status="Completed", event_id="ticket-9")
    assert result == InboundResult(event_id="ticket-9", id="srv-2", status="applied", duplicate=True)
    assert t.json()["type"] == "dsr.status_update"
    assert (t.json()["request_id"], t.json()["status"]) == ("DSR-0042", "Completed")
    generated, _ = make()
    assert re.fullmatch(UUID, generated.update_dsr_status(request_id="DSR-1", status="Rejected").event_id)
