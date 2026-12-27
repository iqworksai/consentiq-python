from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from typing import Any

from ._http import HttpClient, Transport, _Request
from .generated import (
    SEND_INBOUND_EVENT,
    SIGNATURE_HEADER,
    InboundDsrStatus,
    InboundEventType,
    InboundIdentifier,
    InboundResponse,
)
from .signature import require_secret, sign_webhook_payload
from .types import InboundResult

__all__ = ["InboundWebhook"]


def _iso(value: datetime | str | None) -> str:
    if value is None:
        value = datetime.now(UTC)
    if isinstance(value, datetime):
        return value.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return value


class InboundWebhook:
    """Sends events to a ConsentIQ inbound webhook endpoint.

    Each request is signed afresh on every attempt, and a resend keeps the same event_id, so ConsentIQ
    applies an event once however many times it arrives.

    Args:
        url: The endpoint URL from Settings > Inbound webhooks in ConsentIQ.
        secret: The endpoint's signing secret, shown once when it was created.
        timeout: Seconds each attempt may take, 10 by default. With the default transport it bounds connecting
            and each read, and reading stops once it has passed since the attempt began; a read already
            waiting then can take up to the same time again.
        retries: Retries after the first attempt. Defaults to 3.
        base_delay: First backoff in seconds, doubled each retry. Defaults to 0.5.
        max_delay: Ceiling on any one wait in seconds, including a server's Retry-After. Defaults to 30.
        transport: Sends each HTTP request; defaults to one on ``urllib.request``.

    Raises:
        ValueError: When the url is not http(s) or the secret is empty.
    """

    def __init__(
        self,
        url: str,
        secret: str,
        *,
        timeout: float = 10.0,
        retries: int = 3,
        base_delay: float = 0.5,
        max_delay: float = 30.0,
        transport: Transport | None = None,
    ) -> None:
        if not isinstance(url, str) or not url.startswith(("http://", "https://")):
            raise ValueError("url must be the endpoint URL from ConsentIQ, starting with https://")
        require_secret(secret)
        self._url = url
        self._secret = secret
        self._http = HttpClient(
            timeout=timeout, retries=retries, base_delay=base_delay, max_delay=max_delay, transport=transport
        )

    def __repr__(self) -> str:
        return f"InboundWebhook(url={self._url!r})"

    def _send(self, event_id: str, payload: dict[str, Any]) -> InboundResult:
        body = json.dumps({"event_id": event_id, **payload}, separators=(",", ":"), ensure_ascii=False).encode()
        answer, _ = self._http.send(
            _Request(
                method=SEND_INBOUND_EVENT.method,
                url=self._url,
                body=body,
                headers=lambda: {SIGNATURE_HEADER.lower(): sign_webhook_payload(body, self._secret)},
                model=InboundResponse,
            )
        )
        return InboundResult(
            event_id=event_id,
            id=answer["event_id"],
            status=answer["status"],
            duplicate=answer.get("duplicate") is True,
        )

    def _consent(
        self,
        event_type: InboundEventType,
        identifier: InboundIdentifier,
        decisions: dict[str, bool],
        event_id: str | None,
        occurred_at: datetime | str | None,
    ) -> InboundResult:
        return self._send(
            event_id or str(uuid.uuid4()),
            {
                "type": str(event_type),
                "occurred_at": _iso(occurred_at),
                "identifier": dict(identifier),
                "decisions": decisions,
            },
        )

    def assert_consent(
        self,
        *,
        identifier: InboundIdentifier,
        decisions: dict[str, bool],
        event_id: str | None = None,
        occurred_at: datetime | str | None = None,
    ) -> InboundResult:
        """Records consent the person gave in one of your own systems.

        Args:
            identifier: The person, as ``{"type": "email" | "phone", "value": ...}``.
            decisions: Consent item ID to True (granted) or False (withdrawn), 1 to 200 items.
            event_id: Your own ID for this event; a resend with the same ID is ignored. Generated when omitted.
            occurred_at: When it happened in your system. Defaults to now.
        """
        return self._consent(InboundEventType.CONSENT_ASSERTED, identifier, decisions, event_id, occurred_at)

    def withdraw_consent(
        self,
        *,
        identifier: InboundIdentifier,
        decisions: dict[str, bool],
        event_id: str | None = None,
        occurred_at: datetime | str | None = None,
    ) -> InboundResult:
        """Records a withdrawal the person made in one of your own systems. Takes the same arguments as
        :meth:`assert_consent`."""
        return self._consent(InboundEventType.CONSENT_WITHDRAWN, identifier, decisions, event_id, occurred_at)

    def update_dsr_status(
        self,
        *,
        request_id: str,
        status: InboundDsrStatus | str,
        event_id: str | None = None,
        occurred_at: datetime | str | None = None,
    ) -> InboundResult:
        """Closes a rights request that your own team fulfilled or rejected.

        Args:
            request_id: The ID ConsentIQ shows for the request, such as DSR-0042.
            status: ``Completed`` or ``Rejected``.
            event_id: Your own ID for this event. Generated when omitted.
            occurred_at: When it happened in your system. Defaults to now.
        """
        return self._send(
            event_id or str(uuid.uuid4()),
            {
                "type": str(InboundEventType.DSR_STATUS_UPDATE),
                "occurred_at": _iso(occurred_at),
                "request_id": request_id,
                "status": str(status),
            },
        )
