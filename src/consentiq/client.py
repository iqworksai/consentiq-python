from __future__ import annotations

import json
import re
import uuid
from collections.abc import Mapping
from typing import Any, cast
from urllib.parse import urlencode

from ._http import HttpClient, Transport, _Request
from .generated import (
    COLLECT_SERVER_MODE,
    GET_CONSENT_POINT,
    GET_CONSENT_STATUS,
    IDEMPOTENCY_KEY_REGEX,
    IDEMPOTENCY_REPLAYED_HEADER,
    RECORD_CONSENT,
    CapturedConsent,
    CollectResponse,
    ConsentPoint,
    ConsentStatusResponse,
    Operation,
    ServerChannel,
)
from .identity import sign_identity_token
from .inbound import InboundWebhook
from .types import ConsentStatusResult, RecordConsentResult

__all__ = ["ConsentIQ", "ConsentPoints", "Consents"]

_IDEMPOTENCY_KEY = re.compile(IDEMPOTENCY_KEY_REGEX)


def is_valid_idempotency_key(key: str) -> bool:
    return isinstance(key, str) and _IDEMPOTENCY_KEY.match(key) is not None


def _json(payload: Mapping[str, Any]) -> bytes:
    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()


class ConsentPoints:
    """Reads consent points: what a consent page asks the person to agree to."""

    def __init__(self, client: ConsentIQ) -> None:
        self._client = client

    def get(self, token: str, *, lang: str | None = None) -> ConsentPoint:
        """Returns the consent point for a token, with its consent items under ``consentItems``.

        Args:
            token: The consent point token of the consent page.
            lang: Language code to answer in; defaults to the consent page's own.

        Raises:
            ConsentIQError: When ConsentIQ refuses the request or does not answer.
        """
        body, _ = self._client._http.send(
            _Request(
                method=GET_CONSENT_POINT.method,
                url=self._client._url(GET_CONSENT_POINT, {"token": token}, {"lang": lang}),
                model=ConsentPoint,
            )
        )
        return cast(ConsentPoint, body)


class Consents:
    """Records consent and checks it."""

    def __init__(self, client: ConsentIQ) -> None:
        self._client = client

    def record(
        self,
        *,
        token: str,
        email: str | None = None,
        phone: str | None = None,
        items: Mapping[str, bool] | None = None,
        refusal: bool = False,
        phone_country: str | None = None,
        channel: ServerChannel | str | None = None,
        evidence_ref: str | None = None,
        lang: str | None = None,
        identity_token: str | None = None,
        idempotency_key: str | None = None,
    ) -> RecordConsentResult:
        """Records a person's consent decision from your server.

        Pass exactly one of ``email`` or ``phone``, and either ``items`` or ``refusal=True``.

        Args:
            token: The consent point token of the consent page.
            email: The person's email, when the consent page identifies people by email.
            phone: The person's phone number, in E.164 form such as +919876543210.
            items: Consent item ID to True (granted) or False (declined). Every required item must be True.
            refusal: Record an all-declined decision instead of ``items``.
            phone_country: Two-letter country code for a phone number sent without its country code.
            channel: Where the person agreed, shown on the record: ``api``, ``chatbot`` or ``ivr``.
            evidence_ref: A call ID, recording reference or conversation ID that proves the person agreed.
            lang: Language code the notice was shown in.
            identity_token: A v2 identity token, which records the consent as verified by your organization.
            idempotency_key: Makes the save safe to repeat: the same key with the same request returns the
                first record for a day. One is generated per call when omitted; pass your own, built from
                your order, call or message ID, to keep that safety across restarts. 8 to 128 letters,
                digits, ``-`` or ``_``.

        Raises:
            ValueError: When the client has no API key, or the input or idempotency key is malformed.
            ConsentIQError: When ConsentIQ refuses the save or it fails after its retries. Check
                ``may_have_succeeded`` and repeat with ``idempotency_key``.
        """
        client = self._client
        if not client._api_key:
            raise ValueError(
                "api_key is required to record consent: create a server API key under the property's Credentials"
            )
        if (email is None) == (phone is None):
            raise ValueError("Pass exactly one of email or phone")
        if refusal == (items is not None):
            raise ValueError("Pass either items or refusal=True")
        key = idempotency_key if idempotency_key is not None else str(uuid.uuid4())
        if not is_valid_idempotency_key(key):
            raise ValueError("idempotency_key must be 8 to 128 letters, digits, hyphens or underscores")

        payload: dict[str, Any] = {"token": token, "mode": COLLECT_SERVER_MODE}
        if email is not None:
            payload["email"] = email
        else:
            payload["phone"] = phone
        if phone_country:
            payload["phoneCountry"] = phone_country
        if refusal:
            payload["refusal"] = True
        else:
            payload["consentItemConsents"] = dict(items or {})
        if channel:
            payload["channel"] = str(channel)
        if evidence_ref:
            payload["evidenceRef"] = evidence_ref
        if lang:
            payload["lang"] = lang
        if identity_token:
            payload["identityToken"] = identity_token

        api_key = client._api_key
        body, response = client._http.send(
            _Request(
                method=RECORD_CONSENT.method,
                url=client._url(RECORD_CONSENT),
                body=_json(payload),
                headers=lambda: {"authorization": f"Bearer {api_key}"},
                idempotency_key=key,
                model=CollectResponse,
            )
        )
        return RecordConsentResult(
            consent_id=body["consentId"],
            proof_hash=body["proofHash"],
            replayed=response.headers.get(IDEMPOTENCY_REPLAYED_HEADER.lower()) == "true",
            consent=cast("CapturedConsent | None", body.get("consent")),
        )

    def status(
        self,
        *,
        token: str,
        identifier: str,
        identity_token: str | None = None,
        redirect: str | None = None,
    ) -> ConsentStatusResult:
        """Checks whether a person already holds a current consent, so you can skip asking again.

        Args:
            token: The consent point token of the consent page.
            identifier: The person's email or phone number (E.164).
            identity_token: Sent as is. Without it, the client signs one with its ``identity_secret``.
            redirect: A URL to have signed and returned as ``redirect_url`` when the person may skip. Its
                origin must be one of the consent page's redirects.

        Raises:
            ValueError: When there is neither an identity_token nor an identity secret, or the identifier
                would be refused.
            ConsentIQError: When ConsentIQ refuses the request or does not answer.
        """
        client = self._client
        if not identity_token:
            if not client._identity_secret:
                raise ValueError("identity_secret is required to check consent from a server, or pass identity_token")
            identity_token = sign_identity_token(identifier, token, client._identity_secret)
        payload: dict[str, Any] = {"token": token, "identifier": identifier, "identityToken": identity_token}
        if redirect:
            payload["redirect"] = redirect
        body, _ = client._http.send(
            _Request(
                method=GET_CONSENT_STATUS.method,
                url=client._url(GET_CONSENT_STATUS),
                body=_json(payload),
                model=ConsentStatusResponse,
            )
        )
        return ConsentStatusResult(
            skip=body["skip"] is True,
            consent_id=body.get("consentId") or None,
            redirect_url=body.get("redirectUrl") or None,
        )


class ConsentIQ:
    """The ConsentIQ server client.

    Keep the API key and secrets on your server. Never send them to a browser or an app.

    Args:
        base_url: The ConsentIQ host your properties live on, as the integration guide shows it.
        api_key: A server API key (``iqk_...``) from the property's Credentials. Needed to record consent.
        identity_secret: The property's identity secret. Needed for ``consents.status`` unless you pass
            ``identity_token``.
        timeout: Seconds each attempt may take, 10 by default. With the default transport it bounds connecting
            and each read, and reading stops once it has passed since the attempt began; a read already
            waiting then can take up to the same time again.
        retries: Retries after the first attempt. Defaults to 3.
        base_delay: First backoff in seconds, doubled each retry. Defaults to 0.5.
        max_delay: Ceiling on any one wait in seconds, including a server's Retry-After. Defaults to 30.
        transport: Sends each HTTP request; defaults to one on ``urllib.request``.

    Raises:
        ValueError: When base_url is missing or not http(s), or api_key contains a line break.
    """

    consent_points: ConsentPoints
    consents: Consents

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str | None = None,
        identity_secret: str | None = None,
        timeout: float = 10.0,
        retries: int = 3,
        base_delay: float = 0.5,
        max_delay: float = 30.0,
        transport: Transport | None = None,
    ) -> None:
        if not isinstance(base_url, str) or not base_url.startswith(("http://", "https://")):
            raise ValueError(
                "base_url is required: the ConsentIQ host from the integration guide, starting with https://"
            )
        if api_key is not None and ("\r" in api_key or "\n" in api_key):
            raise ValueError("api_key contains a line break: check the environment variable it comes from")
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._identity_secret = identity_secret
        self._http_options: dict[str, Any] = {
            "timeout": timeout,
            "retries": retries,
            "base_delay": base_delay,
            "max_delay": max_delay,
            "transport": transport,
        }
        self._http = HttpClient(**self._http_options)
        # One transport for this client and every inbound webhook made from it.
        self._http_options["transport"] = self._http.transport
        self.consent_points = ConsentPoints(self)
        self.consents = Consents(self)

    def __repr__(self) -> str:
        return f"ConsentIQ(base_url={self._base_url!r})"

    def _url(
        self, operation: Operation, path: Mapping[str, str] | None = None, query: Mapping[str, str | None] | None = None
    ) -> str:
        filled = operation.build_path(**(path or {}))
        search = urlencode({k: v for k, v in (query or {}).items() if v})
        return f"{self._base_url}{filled}{'?' + search if search else ''}"

    def inbound_webhook(self, url: str, secret: str) -> InboundWebhook:
        """An inbound webhook endpoint, sharing this client's retry, timeout and transport settings."""
        return InboundWebhook(url, secret, **self._http_options)
