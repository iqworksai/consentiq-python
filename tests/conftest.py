from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

import pytest

from consentiq import HttpRequest, HttpResponse

Step = HttpResponse | BaseException | Callable[[HttpRequest], HttpResponse]


def answer(status: int, body: Any = None, headers: dict[str, str] | None = None) -> HttpResponse:
    raw = b"" if body is None else body.encode() if isinstance(body, str) else json.dumps(body).encode()
    return HttpResponse(status, raw, {k.lower(): v for k, v in (headers or {}).items()})


def ok(body: dict[str, Any], headers: dict[str, str] | None = None) -> HttpResponse:
    return answer(200, {"success": True, **body}, headers)


def problem(status: int, **extra: Any) -> HttpResponse:
    return answer(status, {"status": status, "detail": f"failed {status}", "error": f"failed {status}", **extra})


class FakeTransport:
    """Plays back answers in order, repeating the last one, and records each request."""

    def __init__(self, *steps: Step) -> None:
        self.steps = list(steps)
        self.requests: list[HttpRequest] = []

    def __call__(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        step = self.steps.pop(0) if len(self.steps) > 1 else self.steps[0]
        if isinstance(step, BaseException):
            raise step
        if callable(step):
            return step(request)
        return step

    def json(self, i: int = 0) -> Any:
        body = self.requests[i].body
        return None if body is None else json.loads(body)


@pytest.fixture
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    waits: list[float] = []
    monkeypatch.setattr("consentiq._http.time.sleep", waits.append)
    return waits


CAPTURED = {
    "consentMethod": "api",
    "consentPageId": "p1",
    "consentedAt": "2026-12-01T00:00:00Z",
    "decisions": {"purposes": [{"consentItemId": "i1", "isRequired": True, "label": None, "status": "granted"}]},
    "geoCountry": None,
    "privacyNotice": {"id": "n1", "version": 3},
    "propertyKey": "pk_1",
    "regulationApplied": "DPDP",
}


def consent_point(**extra: Any) -> HttpResponse:
    return ok(
        {
            "token": "t",
            "mode": "api",
            "branding": {},
            "consentItems": [],
            "consentVariant": "adult",
            "content": {
                "consentItems": [],
                "dpo": {},
                "intro": "",
                "personalData": [],
                "purposeText": "",
                "rights": [],
                "statement": None,
                "subtitle": "",
            },
            "defaultLanguage": "en",
            "dir": "ltr",
            "identifierType": "email",
            "isRtl": False,
            "lang": "en",
            "languages": [],
            "recordRefusals": True,
            "requireCaptcha": False,
            "skipIfGranted": True,
            **extra,
        }
    )
