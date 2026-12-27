from __future__ import annotations

from typing import Any

from .generated import WebhookVerificationFailure

__all__ = ["SDK_ERROR_CODES", "ConsentIQError", "WebhookVerificationError"]

SDK_ERROR_CODES = ("TIMEOUT", "NETWORK_ERROR", "INVALID_RESPONSE", "HTTP_ERROR")
"""The error codes the SDK sets itself, beside the API's own :class:`ErrorCode` values."""


class ConsentIQError(Exception):
    """A request ConsentIQ refused, or one that got no usable answer after its retries.

    Attributes:
        status: The HTTP status, or 0 when no answer arrived.
        error_code: An :class:`ErrorCode` value from the API, or one of ``TIMEOUT``, ``NETWORK_ERROR``,
            ``INVALID_RESPONSE`` or ``HTTP_ERROR`` set by the SDK.
        conflict_code: The :class:`ConflictCode` a 409 carries, such as ``idempotency_key_reused``.
        field: The request field at fault, when there is one.
        body: The problem body as sent, when it was JSON.
        may_have_succeeded: True when this request, or an earlier attempt at it, may have been recorded
            before it failed.
        idempotency_key: The key ``consents.record()`` sent. Call it again with this key and the same input
            to avoid a second record.
    """

    status: int
    error_code: str
    conflict_code: str | None
    field: str | None
    body: dict[str, Any] | None
    may_have_succeeded: bool
    idempotency_key: str | None

    def __init__(
        self,
        message: str,
        *,
        status: int,
        error_code: str,
        may_have_succeeded: bool,
        conflict_code: str | None = None,
        field: str | None = None,
        body: dict[str, Any] | None = None,
        idempotency_key: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.error_code = error_code
        self.conflict_code = conflict_code
        self.field = field
        self.body = body
        self.may_have_succeeded = may_have_succeeded
        self.idempotency_key = idempotency_key

    @classmethod
    def from_response(
        cls,
        status: int,
        body: dict[str, Any] | None,
        *,
        may_have_succeeded: bool,
        idempotency_key: str | None,
    ) -> ConsentIQError:
        """Builds the error for a refused request from its problem body, which a proxy may have left out."""
        problem = body or {}
        detail = problem.get("detail")
        error = problem.get("error")
        if isinstance(detail, str):
            message = detail
        elif isinstance(error, str):
            message = error
        else:
            message = f"ConsentIQ answered {status}"
        error_code = problem.get("errorCode")
        code = problem.get("code")
        field = problem.get("field")
        return cls(
            message,
            status=status,
            error_code=error_code if isinstance(error_code, str) else "HTTP_ERROR",
            conflict_code=code if isinstance(code, str) else None,
            field=field if isinstance(field, str) else None,
            body=body,
            may_have_succeeded=may_have_succeeded,
            idempotency_key=idempotency_key,
        )

    def __repr__(self) -> str:
        return (
            f"ConsentIQError(status={self.status}, error_code={self.error_code!r}, "
            f"conflict_code={self.conflict_code!r}, field={self.field!r}, "
            f"may_have_succeeded={self.may_have_succeeded}, message={self.message!r})"
        )


class WebhookVerificationError(Exception):
    """A webhook that did not verify. ``reason`` says why, in the order the checks run."""

    reason: WebhookVerificationFailure

    def __init__(self, reason: WebhookVerificationFailure, message: str) -> None:
        super().__init__(message)
        self.reason = reason
