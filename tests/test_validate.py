from __future__ import annotations

from typing import is_typeddict

import pytest

from conftest import CAPTURED
from consentiq._validate import non_null_fields, problem_in, required_fields
from consentiq.generated import CapturedConsent, CollectResponse, models


def test_every_generated_model_has_its_required_fields() -> None:
    for name in models.__all__:
        model = getattr(models, name)
        if is_typeddict(model):
            assert set(required_fields(model)) == set(model.__required_keys__), name


def test_every_generated_model_has_its_non_null_fields_among_the_required() -> None:
    for name in models.__all__:
        model = getattr(models, name)
        if is_typeddict(model):
            assert set(non_null_fields(model)) <= set(required_fields(model)), name


def test_a_full_answer_fits_and_unknown_keys_are_kept() -> None:
    assert problem_in({**CAPTURED, "addedLater": {"x": 1}}, CapturedConsent) is None


@pytest.mark.parametrize(
    ("body", "problem"),
    [
        ({"consentId": "c1", "success": True}, "answer is missing proofHash"),
        ({"consentId": 7, "proofHash": "p", "success": True}, "answer.consentId is not a str"),
        ({"consentId": None, "proofHash": "p", "success": True}, "answer.consentId is null"),
        ({"consentId": "c", "proofHash": "p", "success": 1}, "answer.success is not a bool"),
        ({"consentId": "c", "proofHash": "p", "success": True, "consent": []}, "answer.consent is not an object"),
        (
            {
                "consentId": "c",
                "proofHash": "p",
                "success": True,
                "consent": {**CAPTURED, "decisions": {"purposes": [{}]}},
            },
            "answer.consent.decisions.purposes[0] is missing consentItemId, isRequired, label, status",
        ),
    ],
)
def test_reports_where_an_answer_does_not_fit(body: dict[str, object], problem: str) -> None:
    assert problem_in(body, CollectResponse) == problem


def test_a_required_field_holding_null_is_refused_unless_nullable() -> None:
    assert problem_in({**CAPTURED, "propertyKey": None}, CapturedConsent) == "answer.propertyKey is null"
    nested = {**CAPTURED, "privacyNotice": {"id": None, "version": 1}}
    assert problem_in(nested, CapturedConsent) == "answer.privacyNotice.id is null"


def test_a_nullable_field_may_hold_null() -> None:
    assert problem_in({**CAPTURED, "geoCountry": None}, CapturedConsent) is None


def test_an_optional_field_holding_null_is_refused_unless_nullable() -> None:
    body = {"consentId": "c", "proofHash": "p", "success": True, "redirectUrl": None}
    assert problem_in(body, CollectResponse) == "answer.redirectUrl is null"
