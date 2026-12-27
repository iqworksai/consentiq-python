from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, TypeAlias, TypeGuard

from .generated import (
    CapturedConsent,
    ConsentCreatedEvent,
    ConsentUpdatedEvent,
    ConsentWebhookEvent,
    ConsentWithdrawnEvent,
    DsrAssignedEvent,
    DsrCreatedEvent,
    DsrOverdueEvent,
    DsrStatusChangedEvent,
    DsrWebhookEvent,
    InboundStatus,
    WebhookEvent,
    WebhookTestEvent,
)

__all__ = [
    "AnyWebhookEvent",
    "ConsentStatusResult",
    "InboundResult",
    "RecordConsentResult",
    "is_consent_event",
    "is_dsr_event",
]


@dataclass(frozen=True)
class RecordConsentResult:
    """The answer to ``consents.record()``."""

    consent_id: str
    proof_hash: str
    #: True when ConsentIQ answered from an earlier save with the same idempotency key.
    replayed: bool
    #: What was recorded. Left out of an answer replayed for an idempotency key.
    consent: CapturedConsent | None = None


@dataclass(frozen=True)
class ConsentStatusResult:
    """The answer to ``consents.status()``."""

    #: True when the person already holds a current consent with every required item granted.
    skip: bool
    consent_id: str | None = None
    #: The redirect you asked for, signed, when skip is true.
    redirect_url: str | None = None


@dataclass(frozen=True)
class InboundResult:
    """The answer to an event sent to an inbound webhook endpoint."""

    #: The event ID sent, yours or the generated one.
    event_id: str
    #: ConsentIQ's own ID for the event.
    id: str
    status: InboundStatus | str
    #: True when ConsentIQ had already received this event ID.
    duplicate: bool


AnyWebhookEvent: TypeAlias = (
    ConsentCreatedEvent
    | ConsentUpdatedEvent
    | ConsentWithdrawnEvent
    | DsrCreatedEvent
    | DsrStatusChangedEvent
    | DsrAssignedEvent
    | DsrOverdueEvent
    | WebhookTestEvent
    | WebhookEvent
)
"""A verified webhook. Comparing ``event["type"]`` narrows it to that event's model; a type added after this
SDK was built reads as the generic :class:`WebhookEvent` envelope."""


def is_consent_event(event: Mapping[str, Any]) -> TypeGuard[ConsentWebhookEvent]:
    """True for a ``consent.*`` event, whose ``data`` is a :class:`ConsentWebhookData`."""
    return str(event.get("type", "")).startswith("consent.")


def is_dsr_event(event: Mapping[str, Any]) -> TypeGuard[DsrWebhookEvent]:
    """True for a ``dsr.*`` event, whose ``data`` is a :class:`DsrWebhookData`."""
    return str(event.get("type", "")).startswith("dsr.")
