# consentiq

Server-side Python SDK for ConsentIQ. Record consent from your backend, check whether a person
already consented, send events from your own systems through an inbound webhook, and verify the
webhooks ConsentIQ sends you.

Python 3.11 or later. No runtime dependencies.

```bash
pip install consentiq
```

## Set up

```python
import os
from consentiq import ConsentIQ

client = ConsentIQ(
    "https://<your ConsentIQ host>",  # as the integration guide shows it
    api_key=os.environ["CONSENTIQ_KEY"],  # server API key from the property's Credentials
    identity_secret=os.environ["CONSENTIQ_IDENTITY_SECRET"],  # optional, for consents.status
)
```

Keep the API key and secrets on your server. Never send them to a browser or an app.

## Record consent

```python
point = client.consent_points.get("<consent point token>")
# point["consentItems"]: [{"consent_item_id", "label", "description", "data_items", "is_required"}]

result = client.consents.record(
    token="<consent point token>",
    email="person@example.com",  # or phone="+919876543210"
    items={"<consent_item_id>": True},  # every required item must be True
    channel="api",  # optional: api, chatbot or ivr
    evidence_ref="order-1234",  # optional: what proves the person agreed
    idempotency_key="order-1234",  # recommended: your own ID for this one decision
)
result.consent_id, result.proof_hash
```

Each save carries an idempotency key, and a failed or timed-out request is retried with the same
key, so a retry returns the first record instead of creating a second one. Pass your own
`idempotency_key`, built from the order, call or message ID, so a repeat that starts on your side is
covered too, such as a redelivered message or a restarted process. A key is remembered for a day.

- It takes 8 to 128 letters, digits, `-` or `_`. Hash an ID that has other characters, such as a
  WhatsApp message ID: `hashlib.sha256(message_id.encode()).hexdigest()`.
- Use a new key for each new decision. The same key with different input is refused with the
  `conflict_code` `idempotency_key_reused`.

`result.replayed` is `True` when ConsentIQ answered from an earlier save with the same key.

If `record()` still fails after its retries, the error carries the key it used. Call it again with
that key and the same input:

```python
from consentiq import ConsentIQError

try:
    client.consents.record(**params)
except ConsentIQError as error:
    if not error.may_have_succeeded:
        raise
    save_for_later({**params, "idempotency_key": error.idempotency_key})
```

## Check existing consent

```python
status = client.consents.status(
    token="<consent point token>",
    identifier="person@example.com",
)
status.skip, status.consent_id
```

The client signs an identity token with `identity_secret`. To sign one yourself, for example to
hand it to a web page, use `sign_identity_token(identifier, consent_point_token, secret)`. Phone
numbers must be in E.164 form with their country code. An identifier ConsentIQ would refuse, such as
an email without a dot in its domain or a phone number too short to be valid, raises a `ValueError`
instead of signing a token the server cannot match.

Pass `redirect` with a URL on one of the consent page's redirect origins to get it back signed as
`redirect_url` when `skip` is true.

## Send events from your systems

Create an endpoint under **Settings > Inbound webhooks** in ConsentIQ and keep its URL and signing
secret.

```python
endpoint = client.inbound_webhook(
    os.environ["CONSENTIQ_INBOUND_URL"],
    os.environ["CONSENTIQ_INBOUND_SECRET"],
)

endpoint.assert_consent(
    identifier={"type": "email", "value": "person@example.com"},
    decisions={"<consent_item_id>": True},
    event_id="crm-event-123",  # optional; a resend with the same id is ignored
)
endpoint.withdraw_consent(
    identifier={"type": "email", "value": "person@example.com"},
    decisions={"<consent_item_id>": False},
)
endpoint.update_dsr_status(request_id="DSR-0042", status="Completed")
```

`InboundWebhook(url, secret)` can also be created on its own, without an API key.

## Verify ConsentIQ's webhooks

```python
import os

from flask import Flask, request
from consentiq import is_consent_event, verify_webhook

app = Flask(__name__)


@app.post("/hooks/consentiq")
def consentiq_hook():
    event = verify_webhook(request.get_data(), request.headers, os.environ["CONSENTIQ_WEBHOOK_SECRET"])
    if is_consent_event(event):
        ...  # event["data"]["decisions"]["purposes"]
    return "", 200
```

Pass the raw body: the signature covers the exact bytes. In Django that is `request.body`, and in
FastAPI `await request.body()`. `verify_webhook` raises a `WebhookVerificationError` with a `reason`
when the signature is missing, malformed, too old or wrong, or the body is not an event, and a
`ValueError` when the secret is empty. A header carrying several `v1` signatures verifies when any one
matches, so a webhook signed with both the old and the new secret during a rotation passes.

## Errors and retries

A refused request raises `ConsentIQError` with `status`, `error_code`, `field` and, on a `409`,
`conflict_code`. Network failures, timeouts, `429` and `5xx` answers are retried up to three times
with backoff, honoring `Retry-After` given as whole seconds or as an HTTP date, capped by `max_delay`.
`retries=0` sends each request once. `may_have_succeeded` is true when the request may have been
recorded even though no answer arrived, and `idempotency_key` is the key `consents.record` sent.

A redirect is never followed: a `3xx` answer raises `ConsentIQError`, so the API key never goes to
another host. A success that is not JSON, does not fit the API's model, lacks a field the API always
sends or holds null where the API never does (in nested objects too), or is over 10 MiB, raises
`ConsentIQError` with `INVALID_RESPONSE` and `may_have_succeeded` set, and is not retried.

Tune it with `retries`, `base_delay`, `max_delay` and `timeout` (seconds), or pass your own
`transport`, a callable that takes an `HttpRequest` and returns an `HttpResponse`. A transport you
pass must not follow redirects: return the `3xx` answer as it is.

## Development

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e . --group dev
git clone https://github.com/iqworksai/consentiq-sdk-tests
pytest
ruff check . && ruff format --check .
```

The tests run every case in the shared conformance vectors from
[consentiq-sdk-tests](https://github.com/iqworksai/consentiq-sdk-tests), read from
`./consentiq-sdk-tests` or the path in `CONSENTIQ_SDK_VECTORS`. A missing vectors file fails the run.

`src/consentiq/generated/` is generated from the ConsentIQ OpenAPI spec, API version 1.0.0 and webhook
contract 2026-09-10 (`API_VERSION` and `WEBHOOK_CONTRACT_VERSION`). Do not edit it by hand.

## License

MIT
