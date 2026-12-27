# Code generated from the ConsentIQ OpenAPI spec. DO NOT EDIT.
from dataclasses import dataclass
from typing import Final, Literal
from urllib.parse import quote

__all__ = ["OPERATIONS", "Operation", "GET_CONSENT_POINT", "GET_CONSENT_STATUS", "RECORD_CONSENT", "SEND_INBOUND_EVENT"]


@dataclass(frozen=True)
class Operation:
    operation_id: str
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    #: With {name} placeholders for its path parameters.
    path: str
    path_params: tuple[str, ...]
    query_params: tuple[str, ...]
    #: True when the operation takes an Idempotency-Key header.
    idempotent: bool
    #: bearer: a property API key; signature: the body signed with the endpoint's secret.
    auth: Literal["bearer", "signature"] | None
    request_body: str | None
    response: str | None
    success_statuses: tuple[int, ...]
    error_codes: tuple[str, ...]

    def build_path(self, **params: str) -> str:
        """The path with each parameter percent-encoded as one path segment. Raises ValueError when one is missing, empty, blank, '.' or '..'."""
        path = self.path
        for name in self.path_params:
            if params.get(name) is None or not str(params[name]).strip() or str(params[name]) in (".", ".."):
                raise ValueError(f"{self.operation_id} needs the path parameter {name}")
            path = path.replace("{" + name + "}", quote(str(params[name]), safe=""))
        return path


GET_CONSENT_POINT: Final = Operation(
    operation_id="getConsentPoint",
    method="GET",
    path="/api/public/consent-point/{token}",
    path_params=("token",),
    query_params=("lang", "ui"),
    idempotent=False,
    auth=None,
    request_body=None,
    response="ConsentPoint",
    success_statuses=(200,),
    error_codes=("NOT_FOUND", "RATE_LIMITED", "SERVICE_UNAVAILABLE"),
)

GET_CONSENT_STATUS: Final = Operation(
    operation_id="getConsentStatus",
    method="POST",
    path="/api/public/consent-status",
    path_params=(),
    query_params=(),
    idempotent=False,
    auth=None,
    request_body="ConsentStatusRequest",
    response="ConsentStatusResponse",
    success_statuses=(200,),
    error_codes=("CAPTCHA_REQUIRED", "INTERNAL_ERROR", "MISSING_REQUIRED_FIELD", "NOT_FOUND", "ORIGIN_NOT_ALLOWED", "RATE_LIMITED", "SERVICE_UNAVAILABLE"),
)

RECORD_CONSENT: Final = Operation(
    operation_id="recordConsent",
    method="POST",
    path="/api/public/collect",
    path_params=(),
    query_params=(),
    idempotent=True,
    auth="bearer",
    request_body="CollectRequest",
    response="CollectResponse",
    success_statuses=(200,),
    error_codes=("CAPTCHA_FAILED", "CAPTCHA_REQUIRED", "CONFLICT", "FORBIDDEN", "IDENTITY_NOT_VERIFIED", "INTERNAL_ERROR", "INVALID_INPUT", "MISSING_REQUIRED_FIELD", "NOT_FOUND", "ORIGIN_NOT_ALLOWED", "RATE_LIMITED", "SERVICE_UNAVAILABLE", "UNAUTHORIZED", "VALIDATION_ERROR"),
)

SEND_INBOUND_EVENT: Final = Operation(
    operation_id="sendInboundEvent",
    method="POST",
    path="/api/public/webhooks/in/{endpointId}",
    path_params=("endpointId",),
    query_params=(),
    idempotent=False,
    auth="signature",
    request_body="InboundEvent",
    response="InboundResponse",
    success_statuses=(200, 202),
    error_codes=("CONFLICT", "INTERNAL_ERROR", "INVALID_INPUT", "MISSING_REQUIRED_FIELD", "NOT_FOUND", "PAYLOAD_TOO_LARGE", "RATE_LIMITED", "SERVICE_UNAVAILABLE", "UNAUTHORIZED", "VALIDATION_ERROR"),
)

OPERATIONS: Final[dict[str, Operation]] = {
    "getConsentPoint": GET_CONSENT_POINT,
    "getConsentStatus": GET_CONSENT_STATUS,
    "recordConsent": RECORD_CONSENT,
    "sendInboundEvent": SEND_INBOUND_EVENT,
}
