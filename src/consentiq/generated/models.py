# Code generated from the ConsentIQ OpenAPI spec. DO NOT EDIT.
from typing import Any, Final, Literal, NotRequired, TypedDict

__all__ = ["CapturedConsent", "CAPTURED_CONSENT_REQUIRED_FIELDS", "CAPTURED_CONSENT_NON_NULL_FIELDS", "CapturedConsentDecisions", "CAPTURED_CONSENT_DECISIONS_REQUIRED_FIELDS", "CAPTURED_CONSENT_DECISIONS_NON_NULL_FIELDS", "CapturedConsentPrivacyNotice", "CAPTURED_CONSENT_PRIVACY_NOTICE_REQUIRED_FIELDS", "CAPTURED_CONSENT_PRIVACY_NOTICE_NON_NULL_FIELDS", "CapturedPurposeDecision", "CAPTURED_PURPOSE_DECISION_REQUIRED_FIELDS", "CAPTURED_PURPOSE_DECISION_NON_NULL_FIELDS", "CollectRequest", "COLLECT_REQUEST_REQUIRED_FIELDS", "COLLECT_REQUEST_NON_NULL_FIELDS", "CollectResponse", "COLLECT_RESPONSE_REQUIRED_FIELDS", "COLLECT_RESPONSE_NON_NULL_FIELDS", "ConsentCreatedEvent", "CONSENT_CREATED_EVENT_REQUIRED_FIELDS", "CONSENT_CREATED_EVENT_NON_NULL_FIELDS", "ConsentPoint", "CONSENT_POINT_REQUIRED_FIELDS", "CONSENT_POINT_NON_NULL_FIELDS", "ConsentPointBranding", "CONSENT_POINT_BRANDING_REQUIRED_FIELDS", "CONSENT_POINT_BRANDING_NON_NULL_FIELDS", "ConsentPointContent", "CONSENT_POINT_CONTENT_REQUIRED_FIELDS", "CONSENT_POINT_CONTENT_NON_NULL_FIELDS", "ConsentPointContentDpo", "CONSENT_POINT_CONTENT_DPO_REQUIRED_FIELDS", "CONSENT_POINT_CONTENT_DPO_NON_NULL_FIELDS", "ConsentPointItem", "CONSENT_POINT_ITEM_REQUIRED_FIELDS", "CONSENT_POINT_ITEM_NON_NULL_FIELDS", "ConsentPointLanguage", "CONSENT_POINT_LANGUAGE_REQUIRED_FIELDS", "CONSENT_POINT_LANGUAGE_NON_NULL_FIELDS", "ConsentStatusRequest", "CONSENT_STATUS_REQUEST_REQUIRED_FIELDS", "CONSENT_STATUS_REQUEST_NON_NULL_FIELDS", "ConsentStatusResponse", "CONSENT_STATUS_RESPONSE_REQUIRED_FIELDS", "CONSENT_STATUS_RESPONSE_NON_NULL_FIELDS", "ConsentUpdatedEvent", "CONSENT_UPDATED_EVENT_REQUIRED_FIELDS", "CONSENT_UPDATED_EVENT_NON_NULL_FIELDS", "ConsentWebhookChanges", "CONSENT_WEBHOOK_CHANGES_REQUIRED_FIELDS", "CONSENT_WEBHOOK_CHANGES_NON_NULL_FIELDS", "ConsentWebhookCodeDecision", "CONSENT_WEBHOOK_CODE_DECISION_REQUIRED_FIELDS", "CONSENT_WEBHOOK_CODE_DECISION_NON_NULL_FIELDS", "ConsentWebhookData", "CONSENT_WEBHOOK_DATA_REQUIRED_FIELDS", "CONSENT_WEBHOOK_DATA_NON_NULL_FIELDS", "ConsentWebhookDecisions", "CONSENT_WEBHOOK_DECISIONS_REQUIRED_FIELDS", "CONSENT_WEBHOOK_DECISIONS_NON_NULL_FIELDS", "ConsentWebhookEvent", "CONSENT_WEBHOOK_EVENT_REQUIRED_FIELDS", "CONSENT_WEBHOOK_EVENT_NON_NULL_FIELDS", "ConsentWebhookNotice", "CONSENT_WEBHOOK_NOTICE_REQUIRED_FIELDS", "CONSENT_WEBHOOK_NOTICE_NON_NULL_FIELDS", "ConsentWebhookProof", "CONSENT_WEBHOOK_PROOF_REQUIRED_FIELDS", "CONSENT_WEBHOOK_PROOF_NON_NULL_FIELDS", "ConsentWebhookPurposeDecision", "CONSENT_WEBHOOK_PURPOSE_DECISION_REQUIRED_FIELDS", "CONSENT_WEBHOOK_PURPOSE_DECISION_NON_NULL_FIELDS", "ConsentWithdrawnEvent", "CONSENT_WITHDRAWN_EVENT_REQUIRED_FIELDS", "CONSENT_WITHDRAWN_EVENT_NON_NULL_FIELDS", "DsrAssignedEvent", "DSR_ASSIGNED_EVENT_REQUIRED_FIELDS", "DSR_ASSIGNED_EVENT_NON_NULL_FIELDS", "DsrCreatedEvent", "DSR_CREATED_EVENT_REQUIRED_FIELDS", "DSR_CREATED_EVENT_NON_NULL_FIELDS", "DsrOverdueEvent", "DSR_OVERDUE_EVENT_REQUIRED_FIELDS", "DSR_OVERDUE_EVENT_NON_NULL_FIELDS", "DsrStatusChangedEvent", "DSR_STATUS_CHANGED_EVENT_REQUIRED_FIELDS", "DSR_STATUS_CHANGED_EVENT_NON_NULL_FIELDS", "DsrWebhookData", "DSR_WEBHOOK_DATA_REQUIRED_FIELDS", "DSR_WEBHOOK_DATA_NON_NULL_FIELDS", "DsrWebhookEvent", "DSR_WEBHOOK_EVENT_REQUIRED_FIELDS", "DSR_WEBHOOK_EVENT_NON_NULL_FIELDS", "DsrWebhookRegulation", "DSR_WEBHOOK_REGULATION_REQUIRED_FIELDS", "DSR_WEBHOOK_REGULATION_NON_NULL_FIELDS", "DsrWebhookSubject", "DSR_WEBHOOK_SUBJECT_REQUIRED_FIELDS", "DSR_WEBHOOK_SUBJECT_NON_NULL_FIELDS", "InboundEvent", "INBOUND_EVENT_REQUIRED_FIELDS", "INBOUND_EVENT_NON_NULL_FIELDS", "InboundIdentifier", "INBOUND_IDENTIFIER_REQUIRED_FIELDS", "INBOUND_IDENTIFIER_NON_NULL_FIELDS", "InboundResponse", "INBOUND_RESPONSE_REQUIRED_FIELDS", "INBOUND_RESPONSE_NON_NULL_FIELDS", "Problem", "PROBLEM_REQUIRED_FIELDS", "PROBLEM_NON_NULL_FIELDS", "WebhookDeliveryInfo", "WEBHOOK_DELIVERY_INFO_REQUIRED_FIELDS", "WEBHOOK_DELIVERY_INFO_NON_NULL_FIELDS", "WebhookEvent", "WEBHOOK_EVENT_REQUIRED_FIELDS", "WEBHOOK_EVENT_NON_NULL_FIELDS", "WebhookEventDelivery", "WEBHOOK_EVENT_DELIVERY_REQUIRED_FIELDS", "WEBHOOK_EVENT_DELIVERY_NON_NULL_FIELDS", "WebhookTestData", "WEBHOOK_TEST_DATA_REQUIRED_FIELDS", "WEBHOOK_TEST_DATA_NON_NULL_FIELDS", "WebhookTestEvent", "WEBHOOK_TEST_EVENT_REQUIRED_FIELDS", "WEBHOOK_TEST_EVENT_NON_NULL_FIELDS"]


class CapturedPurposeDecision(TypedDict):
    consentItemId: str
    isRequired: bool
    label: str | None
    status: str


#: CapturedPurposeDecision: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CAPTURED_PURPOSE_DECISION_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("consentItemId", "isRequired", "label", "status")
#: CapturedPurposeDecision: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CAPTURED_PURPOSE_DECISION_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("consentItemId", "isRequired", "status")


class CapturedConsentDecisions(TypedDict):
    purposes: list[CapturedPurposeDecision]


#: CapturedConsentDecisions: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CAPTURED_CONSENT_DECISIONS_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("purposes",)
#: CapturedConsentDecisions: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CAPTURED_CONSENT_DECISIONS_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("purposes",)


class CapturedConsentPrivacyNotice(TypedDict):
    id: str
    version: int | None


#: CapturedConsentPrivacyNotice: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CAPTURED_CONSENT_PRIVACY_NOTICE_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("id", "version")
#: CapturedConsentPrivacyNotice: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CAPTURED_CONSENT_PRIVACY_NOTICE_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("id",)


class CapturedConsent(TypedDict):
    """What was recorded. Sent with a new save; an answer replayed for an Idempotency-Key leaves it out."""
    consentMethod: str
    consentPageId: str
    consentedAt: str
    decisions: CapturedConsentDecisions
    geoCountry: str | None
    privacyNotice: CapturedConsentPrivacyNotice
    propertyKey: str
    regulationApplied: str


#: CapturedConsent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CAPTURED_CONSENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("consentMethod", "consentPageId", "consentedAt", "decisions", "geoCountry", "privacyNotice", "propertyKey", "regulationApplied")
#: CapturedConsent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CAPTURED_CONSENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("consentMethod", "consentPageId", "consentedAt", "decisions", "privacyNotice", "propertyKey", "regulationApplied")


class CollectRequest(TypedDict):
    #: Where the person agreed. Shown on the record. Requires an API key.
    channel: NotRequired[str]
    #: Consent item ID to granted (true) or declined (false). Required unless refusal is true.
    consentItemConsents: NotRequired[dict[str, bool]]
    #: Required when the consent page identifies people by email.
    email: NotRequired[str]
    #: Call ID, recording reference or conversation ID that proves the person agreed. Requires an API key.
    evidenceRef: NotRequired[str]
    #: A v2 identity token for this person and consent page, signed with the property's identity secret: v2.<expiry unix seconds>.<hex HMAC-SHA512 of "<identifier>:<consent point token>:<expiry>">, expiring 1 to 3600 seconds from now. The record then shows the identity as verified by your organization. Required when the property requires a verified identity; a token that does not verify is refused, never ignored.
    identityToken: NotRequired[str]
    #: Language code the notice was presented in.
    lang: NotRequired[str]
    #: Server calls use api.
    mode: Literal["api"]
    #: Caller number in E.164 form, for example +919876543210. Send phone or email, whichever the consent page identifies people by.
    phone: NotRequired[str]
    #: Two-letter country code, for example IN, for a phone number sent without its country code. Without it, your organization's country is used.
    phoneCountry: NotRequired[str]
    #: Record an all-declined decision.
    refusal: NotRequired[bool]
    #: The consent point token of the consent page.
    token: str


#: CollectRequest: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
COLLECT_REQUEST_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("mode", "token")
#: CollectRequest: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
COLLECT_REQUEST_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("mode", "token")


class CollectResponse(TypedDict):
    consent: NotRequired[CapturedConsent]
    consentId: str
    proofHash: str
    #: Sent only for the hosted redirect and popup modes, so never in answer to mode api.
    redirectUrl: NotRequired[str]
    success: bool


#: CollectResponse: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
COLLECT_RESPONSE_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("consentId", "proofHash", "success")
#: CollectResponse: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
COLLECT_RESPONSE_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("consentId", "proofHash", "success")


class ConsentWebhookChanges(TypedDict):
    #: Category codes whose decision changed.
    categories: list[str]
    #: Channel codes whose decision changed.
    channels: list[str]


#: ConsentWebhookChanges: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_CHANGES_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("categories", "channels")
#: ConsentWebhookChanges: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_CHANGES_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("categories", "channels")


class ConsentWebhookCodeDecision(TypedDict):
    code: str
    status: str


#: ConsentWebhookCodeDecision: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_CODE_DECISION_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("code", "status")
#: ConsentWebhookCodeDecision: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_CODE_DECISION_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("code", "status")


class ConsentWebhookPurposeDecision(TypedDict):
    consent_item_id: str
    is_required: bool | None
    label: str | None
    status: str


#: ConsentWebhookPurposeDecision: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_PURPOSE_DECISION_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("consent_item_id", "is_required", "label", "status")
#: ConsentWebhookPurposeDecision: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_PURPOSE_DECISION_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("consent_item_id", "status")


class ConsentWebhookDecisions(TypedDict):
    categories: list[ConsentWebhookCodeDecision]
    channels: list[ConsentWebhookCodeDecision]
    purposes: list[ConsentWebhookPurposeDecision]


#: ConsentWebhookDecisions: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_DECISIONS_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("categories", "channels", "purposes")
#: ConsentWebhookDecisions: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_DECISIONS_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("categories", "channels", "purposes")


class ConsentWebhookNotice(TypedDict):
    id: str
    version: int | None


#: ConsentWebhookNotice: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_NOTICE_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("id", "version")
#: ConsentWebhookNotice: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_NOTICE_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("id",)


class ConsentWebhookProof(TypedDict):
    hash: str
    previous_hash: str | None


#: ConsentWebhookProof: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_PROOF_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("hash", "previous_hash")
#: ConsentWebhookProof: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_PROOF_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("hash",)


class ConsentWebhookData(TypedDict):
    """The data of a consent.* webhook. Data-blind: identifiers arrive only as hashes."""
    audit_log_id: str
    change_source: str | None
    changed: ConsentWebhookChanges
    consent_method: str | None
    consent_page_id: str | None
    consent_record_id: str
    consented_at: str
    #: The cookie notice version the person saw.
    cookie_notice: ConsentWebhookNotice | None
    decisions: ConsentWebhookDecisions
    expires_at: str | None
    first_consented_at: str | None
    geo_country: str | None
    #: The privacy notice version the person saw.
    privacy_notice: ConsentWebhookNotice | None
    proof: ConsentWebhookProof
    property_id: str
    #: The property's public key.
    property_key: str
    regulation_applied: str | None
    subject_email_hash: str | None
    #: The pseudonymous subject key.
    subject_id: str
    subject_phone_hash: str | None
    subject_type: str | None
    #: The record this one replaced, on consent.updated and consent.withdrawn.
    supersedes_record_id: str | None


#: ConsentWebhookData: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_DATA_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("audit_log_id", "change_source", "changed", "consent_method", "consent_page_id", "consent_record_id", "consented_at", "cookie_notice", "decisions", "expires_at", "first_consented_at", "geo_country", "privacy_notice", "proof", "property_id", "property_key", "regulation_applied", "subject_email_hash", "subject_id", "subject_phone_hash", "subject_type", "supersedes_record_id")
#: ConsentWebhookData: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_DATA_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("audit_log_id", "changed", "consent_record_id", "consented_at", "decisions", "proof", "property_id", "property_key", "subject_id")


class WebhookEventDelivery(TypedDict):
    id: str
    subscription_id: str


#: WebhookEventDelivery: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
WEBHOOK_EVENT_DELIVERY_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("id", "subscription_id")
#: WebhookEventDelivery: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
WEBHOOK_EVENT_DELIVERY_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("id", "subscription_id")


class ConsentCreatedEvent(TypedDict):
    """The consent.created webhook."""
    data: ConsentWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["consent.created"]
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: ConsentCreatedEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_CREATED_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: ConsentCreatedEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_CREATED_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class ConsentPointBranding(TypedDict):
    companyName: NotRequired[str]
    logoUrl: NotRequired[str]
    presentation: NotRequired[dict[str, Any]]


#: ConsentPointBranding: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_POINT_BRANDING_REQUIRED_FIELDS: Final[tuple[str, ...]] = ()
#: ConsentPointBranding: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_POINT_BRANDING_NON_NULL_FIELDS: Final[tuple[str, ...]] = ()


class ConsentPointContentDpo(TypedDict):
    email: NotRequired[str | None]
    name: NotRequired[str | None]
    phone: NotRequired[str | None]


#: ConsentPointContentDpo: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_POINT_CONTENT_DPO_REQUIRED_FIELDS: Final[tuple[str, ...]] = ()
#: ConsentPointContentDpo: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_POINT_CONTENT_DPO_NON_NULL_FIELDS: Final[tuple[str, ...]] = ()


class ConsentPointItem(TypedDict):
    #: The key to use in consentItemConsents.
    consent_item_id: str
    data_items: list[str] | None
    description: str
    #: True when the consent cannot be recorded without this item granted. A marketing item is never required.
    is_required: bool
    label: str


#: ConsentPointItem: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_POINT_ITEM_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("consent_item_id", "data_items", "description", "is_required", "label")
#: ConsentPointItem: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_POINT_ITEM_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("consent_item_id", "description", "is_required", "label")


class ConsentPointContent(TypedDict):
    childrenStatement: NotRequired[str | None]
    consentItems: list[ConsentPointItem]
    contact: NotRequired[dict[str, Any] | None]
    customTags: NotRequired[dict[str, Any]]
    dpo: ConsentPointContentDpo
    intro: str
    personalData: list[str]
    purposeText: str
    retentionText: NotRequired[str | None]
    rights: list[str]
    statement: str | None
    subtitle: str
    ui: NotRequired[dict[str, Any]]


#: ConsentPointContent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_POINT_CONTENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("consentItems", "dpo", "intro", "personalData", "purposeText", "rights", "statement", "subtitle")
#: ConsentPointContent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_POINT_CONTENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("consentItems", "dpo", "intro", "personalData", "purposeText", "rights", "subtitle")


class ConsentPointLanguage(TypedDict):
    code: str
    isRtl: bool


#: ConsentPointLanguage: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_POINT_LANGUAGE_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("code", "isRtl")
#: ConsentPointLanguage: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_POINT_LANGUAGE_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("code", "isRtl")


class ConsentPoint(TypedDict):
    """Fields not named here are also sent; a client must ignore what it does not know."""
    branding: ConsentPointBranding
    childrenStatementByLang: NotRequired[dict[str, str]]
    #: The same as content.consentItems.
    consentItems: list[ConsentPointItem]
    consentVariant: str
    content: ConsentPointContent
    #: The caller's country, when it could be worked out.
    defaultCountry: NotRequired[str | None]
    defaultLanguage: str
    dir: str
    disabledStatementByLang: NotRequired[dict[str, str]]
    fiduciaryLabel: NotRequired[str]
    guardianVerificationStrict: NotRequired[bool]
    #: Which identifier collect needs for this page.
    identifierType: str
    identityVerificationEnabled: NotRequired[bool]
    isRtl: bool
    kiosk: NotRequired[bool]
    #: The language this answer is in.
    lang: str
    languages: list[ConsentPointLanguage]
    minKioskVersion: NotRequired[str]
    mode: Literal["api"]
    noticeByLang: NotRequired[dict[str, str]]
    noticeUrl: NotRequired[str]
    preferenceCenterUrl: NotRequired[str]
    #: Older name for consentItems, with purpose_id for consent_item_id. Use consentItems.
    purposes: NotRequired[list[dict[str, Any]]]
    readAloud: NotRequired[bool]
    #: Whether collect accepts refusal: true.
    recordRefusals: bool
    regulationLabel: NotRequired[str | None]
    requireCaptcha: bool
    #: Whether consent-status answers a caller without an identity token.
    skipIfGranted: bool
    statementByLang: NotRequired[dict[str, str]]
    success: Literal[True]
    token: str
    turnstileSiteKey: NotRequired[str | None]


#: ConsentPoint: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_POINT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("branding", "consentItems", "consentVariant", "content", "defaultLanguage", "dir", "identifierType", "isRtl", "lang", "languages", "mode", "recordRefusals", "requireCaptcha", "skipIfGranted", "success", "token")
#: ConsentPoint: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_POINT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("branding", "consentItems", "consentVariant", "content", "defaultLanguage", "dir", "identifierType", "isRtl", "lang", "languages", "mode", "recordRefusals", "requireCaptcha", "skipIfGranted", "success", "token")


class ConsentStatusRequest(TypedDict):
    #: Browser callers without an identityToken, after a 428.
    captchaToken: NotRequired[str]
    #: Accepted in place of identifier on an email page.
    email: NotRequired[str]
    #: The person's email or phone number, whichever the consent page identifies people by. A server sends a phone number in E.164 form.
    identifier: NotRequired[str]
    #: A v2 identity token for this identifier and consent point. Required from a server.
    identityToken: NotRequired[str]
    #: Accepted in place of identifier on a phone page.
    phone: NotRequired[str]
    #: Two-letter country code for a phone number sent without its country code.
    phoneCountry: NotRequired[str]
    #: Which of the consent page's redirects to return as redirectUrl. Used only when the identity token verifies.
    redirect: NotRequired[str]
    #: The consent point token of the consent page.
    token: str


#: ConsentStatusRequest: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_STATUS_REQUEST_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("token",)
#: ConsentStatusRequest: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_STATUS_REQUEST_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("token",)


class ConsentStatusResponse(TypedDict):
    #: Only when skip is true and the identity token verified.
    consentId: NotRequired[str]
    #: Only when skip is true and the identity token verified.
    redirectUrl: NotRequired[str]
    #: True when the person already holds a current consent with every required item granted.
    skip: bool
    success: Literal[True]


#: ConsentStatusResponse: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_STATUS_RESPONSE_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("skip", "success")
#: ConsentStatusResponse: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_STATUS_RESPONSE_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("skip", "success")


class ConsentUpdatedEvent(TypedDict):
    """The consent.updated webhook."""
    data: ConsentWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["consent.updated"]
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: ConsentUpdatedEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_UPDATED_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: ConsentUpdatedEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_UPDATED_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class ConsentWebhookEvent(TypedDict):
    """Any consent.* webhook."""
    data: ConsentWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    #: The event type. Kept a string so a receiver built today still parses an event type added later.
    type: str
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: ConsentWebhookEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WEBHOOK_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: ConsentWebhookEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WEBHOOK_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class ConsentWithdrawnEvent(TypedDict):
    """The consent.withdrawn webhook."""
    data: ConsentWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["consent.withdrawn"]
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: ConsentWithdrawnEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
CONSENT_WITHDRAWN_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: ConsentWithdrawnEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
CONSENT_WITHDRAWN_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class DsrWebhookRegulation(TypedDict):
    code: str
    id: str


#: DsrWebhookRegulation: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_WEBHOOK_REGULATION_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("code", "id")
#: DsrWebhookRegulation: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_WEBHOOK_REGULATION_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("code", "id")


class DsrWebhookSubject(TypedDict):
    email: str
    first_name: str
    last_name: str


#: DsrWebhookSubject: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_WEBHOOK_SUBJECT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("email", "first_name", "last_name")
#: DsrWebhookSubject: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_WEBHOOK_SUBJECT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("email", "first_name", "last_name")


class DsrWebhookData(TypedDict):
    """The data of a dsr.* webhook. subject and details carry personal data only for an endpoint whose Admin turned it on."""
    assignee_id: str | None
    country: str | None
    #: On dsr.overdue.
    days_open: NotRequired[int | None]
    #: The request details as submitted, with personal data on.
    details: NotRequired[str | None]
    dsr_id: str
    #: On dsr.overdue.
    due_days: NotRequired[int]
    #: On dsr.assigned.
    previous_assignee_id: NotRequired[str | None]
    #: On dsr.status_changed.
    previous_status: NotRequired[str | None]
    regulation: DsrWebhookRegulation | None
    #: The reference the person was given.
    request_id: str | None
    request_type: str
    status: str | None
    subject: DsrWebhookSubject | None
    subject_email_hash: str | None
    #: Not sent on dsr.overdue.
    subject_relationship: NotRequired[str | None]
    #: Not sent on dsr.overdue.
    subject_type: NotRequired[str | None]
    submitted_at: str | None
    #: Not sent on dsr.overdue.
    updated_at: NotRequired[str | None]


#: DsrWebhookData: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_WEBHOOK_DATA_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("assignee_id", "country", "dsr_id", "regulation", "request_id", "request_type", "status", "subject", "subject_email_hash", "submitted_at")
#: DsrWebhookData: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_WEBHOOK_DATA_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("dsr_id", "request_type")


class DsrAssignedEvent(TypedDict):
    """The dsr.assigned webhook."""
    data: DsrWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["dsr.assigned"]
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: DsrAssignedEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_ASSIGNED_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: DsrAssignedEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_ASSIGNED_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class DsrCreatedEvent(TypedDict):
    """The dsr.created webhook."""
    data: DsrWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["dsr.created"]
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: DsrCreatedEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_CREATED_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: DsrCreatedEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_CREATED_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class DsrOverdueEvent(TypedDict):
    """The dsr.overdue webhook."""
    data: DsrWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["dsr.overdue"]
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: DsrOverdueEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_OVERDUE_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: DsrOverdueEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_OVERDUE_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class DsrStatusChangedEvent(TypedDict):
    """The dsr.status_changed webhook."""
    data: DsrWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["dsr.status_changed"]
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: DsrStatusChangedEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_STATUS_CHANGED_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: DsrStatusChangedEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_STATUS_CHANGED_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class DsrWebhookEvent(TypedDict):
    """Any dsr.* webhook."""
    data: DsrWebhookData
    delivery: WebhookEventDelivery
    #: The event id; the same on every retry and replay, so a receiver can drop duplicates.
    id: str
    occurred_at: str
    organization_id: str
    #: Where the event was raised: "database" for an event raised when a record changes.
    origin: str
    sent_at: str
    source: Literal["iqworks"]
    #: The event type. Kept a string so a receiver built today still parses an event type added later.
    type: str
    #: The webhook contract version, a date in YYYY-MM-DD form. A new version is announced when the contract changes.
    version: str


#: DsrWebhookEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
DSR_WEBHOOK_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")
#: DsrWebhookEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
DSR_WEBHOOK_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "origin", "sent_at", "source", "type", "version")


class InboundIdentifier(TypedDict):
    type: str
    value: str


#: InboundIdentifier: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
INBOUND_IDENTIFIER_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("type", "value")
#: InboundIdentifier: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
INBOUND_IDENTIFIER_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("type", "value")


class InboundEvent(TypedDict):
    #: Consent events: consent item ID to true (granted) or false (withdrawn).
    decisions: NotRequired[dict[str, bool]]
    #: Your own ID for the event. A resend with the same ID is not applied twice.
    event_id: str
    #: Consent events: the person, by email or phone number.
    identifier: NotRequired[InboundIdentifier]
    #: When it happened in your system. Defaults to now.
    occurred_at: NotRequired[str]
    #: dsr.status_update: the ID ConsentIQ shows for the request, such as DSR-0042.
    request_id: NotRequired[str]
    #: dsr.status_update: the new status.
    status: NotRequired[str]
    #: The endpoint must be set to accept this type.
    type: str


#: InboundEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
INBOUND_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("event_id", "type")
#: InboundEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
INBOUND_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("event_id", "type")


class InboundResponse(TypedDict):
    duplicate: NotRequired[bool]
    #: ConsentIQ's ID for the event.
    event_id: str
    status: str
    success: bool


#: InboundResponse: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
INBOUND_RESPONSE_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("event_id", "status", "success")
#: InboundResponse: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
INBOUND_RESPONSE_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("event_id", "status", "success")


class Problem(TypedDict):
    """An RFC 9457 problem details body. Its HTTP status always matches errorCode."""
    code: NotRequired[str]
    #: What went wrong, in a sentence.
    detail: str
    #: The same text as detail, kept for clients that read it, or an ErrorReason.
    error: str
    #: A stable code to branch on.
    errorCode: str
    #: The request field at fault, when there is one.
    field: NotRequired[str]
    #: The HTTP status code.
    status: int
    success: Literal[False]
    #: The HTTP status phrase, for example Not Found.
    title: str
    type: Literal["about:blank"]


#: Problem: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
PROBLEM_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("detail", "error", "errorCode", "status", "success", "title", "type")
#: Problem: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
PROBLEM_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("detail", "error", "errorCode", "status", "success", "title", "type")


class WebhookDeliveryInfo(TypedDict):
    id: str
    #: Null when the test is sent before the endpoint is saved.
    subscription_id: str | None


#: WebhookDeliveryInfo: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
WEBHOOK_DELIVERY_INFO_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("id", "subscription_id")
#: WebhookDeliveryInfo: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
WEBHOOK_DELIVERY_INFO_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("id",)


class WebhookEvent(TypedDict):
    """Any webhook, read without knowing its type: the fallback for an event type added after this SDK was built."""
    data: dict[str, Any]
    delivery: NotRequired[WebhookDeliveryInfo]
    id: str
    occurred_at: str
    organization_id: str
    origin: NotRequired[str]
    sent_at: NotRequired[str]
    source: str
    type: str
    version: str


#: WebhookEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
WEBHOOK_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "id", "occurred_at", "organization_id", "source", "type", "version")
#: WebhookEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
WEBHOOK_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "id", "occurred_at", "organization_id", "source", "type", "version")


class WebhookTestData(TypedDict):
    consent_method: NotRequired[str]
    consent_record_id: NotRequired[str]
    geo_country: NotRequired[str]
    message: str
    regulation_applied: NotRequired[str]
    subject_email_hash: NotRequired[str]
    subject_id: NotRequired[str]
    test: Literal[True]


#: WebhookTestData: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
WEBHOOK_TEST_DATA_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("message", "test")
#: WebhookTestData: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
WEBHOOK_TEST_DATA_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("message", "test")


class WebhookTestEvent(TypedDict):
    """The webhook.test event, sent on demand to check an endpoint. Nobody subscribes to it."""
    data: WebhookTestData
    delivery: WebhookDeliveryInfo
    id: str
    occurred_at: str
    organization_id: str
    origin: NotRequired[str]
    sent_at: str
    source: Literal["iqworks"]
    type: Literal["webhook.test"]
    version: str


#: WebhookTestEvent: The keys this object always has, by their wire names. A required key may still hold null where the field is nullable.
WEBHOOK_TEST_EVENT_REQUIRED_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "sent_at", "source", "type", "version")
#: WebhookTestEvent: The required keys that are never null, by their wire names: the required fields the spec does not make nullable.
WEBHOOK_TEST_EVENT_NON_NULL_FIELDS: Final[tuple[str, ...]] = ("data", "delivery", "id", "occurred_at", "organization_id", "sent_at", "source", "type", "version")
