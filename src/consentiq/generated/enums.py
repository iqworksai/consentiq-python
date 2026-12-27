# Code generated from the ConsentIQ OpenAPI spec. DO NOT EDIT.
from enum import StrEnum

__all__ = ["ConflictCode", "ConsentVariant", "DecisionStatus", "ErrorCode", "ErrorReason", "IdentifierType", "InboundDsrStatus", "InboundEventType", "InboundStatus", "ServerChannel", "TextDirection", "WebhookDecisionStatus", "WebhookVerificationFailure"]


class ConflictCode(StrEnum):
    """Sent as code on a 409 from collect with an Idempotency-Key. idempotency_in_progress: try again shortly. idempotency_key_reused: the key was used for a different request."""

    IDEMPOTENCY_IN_PROGRESS = "idempotency_in_progress"
    IDEMPOTENCY_KEY_REUSED = "idempotency_key_reused"


class ConsentVariant(StrEnum):
    ADULT = "adult"
    CHILD = "child"


class DecisionStatus(StrEnum):
    DENIED = "denied"
    GRANTED = "granted"


class ErrorCode(StrEnum):
    """Every errorCode the endpoints here send. Each operation lists its own under x-error-codes."""

    CAPTCHA_FAILED = "CAPTCHA_FAILED"
    CAPTCHA_REQUIRED = "CAPTCHA_REQUIRED"
    CONFLICT = "CONFLICT"
    FORBIDDEN = "FORBIDDEN"
    IDENTITY_NOT_VERIFIED = "IDENTITY_NOT_VERIFIED"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    INVALID_INPUT = "INVALID_INPUT"
    MISSING_REQUIRED_FIELD = "MISSING_REQUIRED_FIELD"
    NOT_FOUND = "NOT_FOUND"
    ORIGIN_NOT_ALLOWED = "ORIGIN_NOT_ALLOWED"
    PAYLOAD_TOO_LARGE = "PAYLOAD_TOO_LARGE"
    RATE_LIMITED = "RATE_LIMITED"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    UNAUTHORIZED = "UNAUTHORIZED"
    VALIDATION_ERROR = "VALIDATION_ERROR"


class ErrorReason(StrEnum):
    """A machine-readable error value some answers carry in place of prose. captcha_required: show a captcha and send the same request again with captchaToken."""

    CAPTCHA_REQUIRED = "captcha_required"


class IdentifierType(StrEnum):
    EMAIL = "email"
    PHONE = "phone"


class InboundDsrStatus(StrEnum):
    COMPLETED = "Completed"
    REJECTED = "Rejected"


class InboundEventType(StrEnum):
    CONSENT_ASSERTED = "consent.asserted"
    CONSENT_WITHDRAWN = "consent.withdrawn"
    DSR_STATUS_UPDATE = "dsr.status_update"


class InboundStatus(StrEnum):
    ACCEPTED = "accepted"
    APPLIED = "applied"
    IGNORED = "ignored"


class ServerChannel(StrEnum):
    API = "api"
    CHATBOT = "chatbot"
    IVR = "ivr"


class TextDirection(StrEnum):
    LTR = "ltr"
    RTL = "rtl"


class WebhookDecisionStatus(StrEnum):
    """The state of one purpose, category or channel decision: granted, denied, or withdrawn after it was granted."""

    DENIED = "denied"
    GRANTED = "granted"
    WITHDRAWN = "withdrawn"


class WebhookVerificationFailure(StrEnum):
    """Why a receiver refuses a webhook. The SDK test vectors use these as their expected outcomes."""

    INVALID_PAYLOAD = "invalid_payload"
    MALFORMED_SIGNATURE = "malformed_signature"
    MISSING_SIGNATURE = "missing_signature"
    SIGNATURE_MISMATCH = "signature_mismatch"
    TIMESTAMP_OUT_OF_TOLERANCE = "timestamp_out_of_tolerance"
