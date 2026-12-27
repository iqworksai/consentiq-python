from __future__ import annotations

import http.client
import threading
import time
import urllib.error
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

from conftest import FakeTransport, answer, problem
from consentiq import ConsentIQError, HttpRequest, UrllibTransport
from consentiq._http import MAX_RESPONSE_BYTES, HttpClient, _Request, _retry_after_seconds
from consentiq.generated import CollectResponse


def client(transport: FakeTransport, retries: int = 3) -> HttpClient:
    return HttpClient(transport=transport, retries=retries, base_delay=0.001, max_delay=0.005)


def fail(c: HttpClient, **request: Any) -> ConsentIQError:
    with pytest.raises(ConsentIQError) as caught:
        c.send(_Request(**{"method": "POST", "url": "https://x", **request}))
    return caught.value


def test_sends_json_with_the_sdk_user_agent_and_the_request_headers(no_sleep: list[float]) -> None:
    t = FakeTransport(answer(200, {"ok": 1}))
    body, response = client(t).send(_Request("POST", "https://x/a", b"{}", lambda: {"x-a": "1"}))
    assert body == {"ok": 1}
    assert response.status == 200
    headers = t.requests[0].headers
    assert headers["content-type"] == "application/json"
    assert headers["x-a"] == "1"
    assert headers["accept"] == "application/json"
    assert headers["user-agent"].startswith("consentiq-python/")


def test_sends_no_content_type_or_idempotency_key_when_the_request_has_none(no_sleep: list[float]) -> None:
    t = FakeTransport(answer(200, {}))
    client(t).send(_Request("GET", "https://x"))
    assert "content-type" not in t.requests[0].headers
    assert "idempotency-key" not in t.requests[0].headers


@pytest.mark.parametrize("body", [None, "<html>proxy</html>", "[1]", "null"])
def test_a_success_that_is_not_a_json_object_is_invalid_and_not_retried(no_sleep: list[float], body: object) -> None:
    t = FakeTransport(answer(200, body))
    err = fail(client(t), idempotency_key="key-12345")
    assert (err.status, err.error_code, err.may_have_succeeded, err.idempotency_key) == (
        200,
        "INVALID_RESPONSE",
        True,
        "key-12345",
    )
    assert len(t.requests) == 1


def test_a_5xx_an_in_progress_409_or_an_earlier_lost_answer_may_have_succeeded(no_sleep: list[float]) -> None:
    assert fail(client(FakeTransport(problem(504)), 0)).may_have_succeeded is True
    assert fail(client(FakeTransport(problem(409, code="idempotency_in_progress")), 0)).may_have_succeeded is True
    assert fail(client(FakeTransport(problem(429)), 0)).may_have_succeeded is False
    err = fail(client(FakeTransport(ConnectionResetError(), problem(403)), 1))
    assert (err.status, err.may_have_succeeded) == (403, True)


def test_rebuilds_headers_for_every_attempt(no_sleep: list[float]) -> None:
    calls: list[int] = []

    def headers() -> dict[str, str]:
        calls.append(1)
        return {}

    client(FakeTransport(problem(503), answer(200, {}))).send(_Request("POST", "https://x", b"{}", headers))
    assert len(calls) == 2


def test_retries_429_5xx_and_an_in_progress_409_honoring_retry_after(no_sleep: list[float]) -> None:
    t = FakeTransport(
        problem(429),
        answer(429, {}, {"Retry-After": "0"}),
        problem(409, code="idempotency_in_progress"),
        problem(500),
        answer(200, {"done": True}),
    )
    assert client(t, 4).send(_Request("GET", "https://x"))[0] == {"done": True}
    assert len(t.requests) == 5
    assert no_sleep[1] == 0


def test_caps_retry_after_and_ignores_an_unusable_one(no_sleep: list[float]) -> None:
    client(FakeTransport(answer(503, {}, {"retry-after": "120"}), answer(200, {}))).send(_Request("GET", "https://x"))
    assert no_sleep == [0.005]
    t = FakeTransport(answer(503, {}, {"retry-after": "soon"}), answer(200, {}))
    client(t).send(_Request("GET", "https://x"))
    assert len(t.requests) == 2


def test_does_not_retry_a_refusal_and_maps_the_problem_body(no_sleep: list[float]) -> None:
    t = FakeTransport(problem(400, errorCode="INVALID_INPUT", field="email", code="invalid_identifier"))
    err = fail(client(t), method="GET")
    assert (err.status, err.error_code, err.field, err.conflict_code, err.message, err.may_have_succeeded) == (
        400,
        "INVALID_INPUT",
        "email",
        "invalid_identifier",
        "failed 400",
        False,
    )
    assert len(t.requests) == 1


def test_does_not_retry_a_409_that_is_not_in_progress(no_sleep: list[float]) -> None:
    t = FakeTransport(problem(409, code="other"))
    assert fail(client(t)).status == 409
    assert len(t.requests) == 1


def test_gives_up_after_the_retries_with_the_last_error(no_sleep: list[float]) -> None:
    t = FakeTransport(problem(503))
    assert fail(client(t, 2)).status == 503
    assert len(t.requests) == 3


def test_retries_network_failures_and_timeouts(no_sleep: list[float]) -> None:
    t = FakeTransport(ConnectionResetError(), http.client.RemoteDisconnected(), TimeoutError())
    err = fail(client(t, 2))
    assert (err.status, err.error_code, err.may_have_succeeded) == (0, "TIMEOUT", True)
    net = fail(client(FakeTransport(urllib.error.URLError("down")), 0))
    assert (net.error_code, net.message) == ("NETWORK_ERROR", "Could not reach ConsentIQ")


def test_does_not_swallow_a_programming_error(no_sleep: list[float]) -> None:
    with pytest.raises(KeyError):
        client(FakeTransport(KeyError("bug"))).send(_Request("GET", "https://x"))


def test_falls_back_to_the_status_when_a_failure_has_no_problem_body(no_sleep: list[float]) -> None:
    err = fail(client(FakeTransport(answer(404)), 0))
    assert (err.status, err.error_code, err.message) == (404, "HTTP_ERROR", "ConsentIQ answered 404")
    via_error = fail(client(FakeTransport(answer(404, {"error": "gone", "code": 7})), 0))
    assert (via_error.message, via_error.conflict_code) == ("gone", None)


def test_backs_off_exponentially_capped_by_max_delay(no_sleep: list[float]) -> None:
    t = FakeTransport(problem(503), problem(503), problem(503), answer(200, {}))
    HttpClient(transport=t, base_delay=1.0, max_delay=1.5).send(_Request("GET", "https://x"))
    assert 0.5 <= no_sleep[0] <= 1.0
    assert 1.0 <= no_sleep[1] <= 1.5
    assert no_sleep[2] == 1.5


def test_refuses_negative_retries() -> None:
    with pytest.raises(ValueError, match="retries"):
        HttpClient(retries=-1)


seen: list[tuple[str, str | None]] = []


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        length = int(self.headers["content-length"])
        received = self.rfile.read(length)
        status = 200 if self.path == "/ok" else 422
        payload = b'{"echo":' + received + b"}" if status == 200 else b'{"errorCode":"INVALID_INPUT"}'
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Idempotent-Replayed", "true")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        seen.append((self.path, self.headers.get("authorization")))
        if self.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", "/target")
            self.end_headers()
            return
        if self.path == "/huge":
            self.send_response(200)
            self.send_header("Content-Length", str(MAX_RESPONSE_BYTES + 100))
            self.end_headers()
            chunk = b"x" * 65536
            try:
                for _ in range(MAX_RESPONSE_BYTES // 65536 + 1):
                    self.wfile.write(chunk)
            except OSError:
                pass
            return
        if self.path == "/trickle":
            self.send_response(200)
            self.send_header("Content-Length", "10")
            self.end_headers()
            try:
                for _ in range(10):
                    self.wfile.write(b"x")
                    self.wfile.flush()
                    time.sleep(0.1)
            except OSError:
                pass
            return
        if self.path == "/target":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b"{}")
            return
        time.sleep(1)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args: Any) -> None:
        pass


@pytest.fixture
def server() -> Any:
    seen.clear()
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


def test_the_urllib_transport_returns_every_status_with_lower_case_headers(server: str) -> None:
    transport = UrllibTransport()
    headers = {"content-type": "application/json"}
    good = transport(HttpRequest("POST", f"{server}/ok", headers, b'{"a":1}', 5))
    assert (good.status, good.body, good.headers["idempotent-replayed"]) == (200, b'{"echo":{"a":1}}', "true")
    bad = transport(HttpRequest("POST", f"{server}/no", headers, b"{}", 5))
    assert (bad.status, bad.body) == (422, b'{"errorCode":"INVALID_INPUT"}')


def test_the_urllib_transport_reports_a_refused_connection_as_a_network_error() -> None:
    with pytest.raises(OSError):
        UrllibTransport()(HttpRequest("GET", "http://127.0.0.1:9/", {}, None, 2))


def test_the_urllib_transport_raises_timeout_error_when_the_answer_is_late(server: str) -> None:
    with pytest.raises(TimeoutError):
        UrllibTransport()(HttpRequest("GET", f"{server}/slow", {}, None, 0.2))


def test_never_follows_a_redirect_or_sends_the_key_elsewhere(server: str) -> None:
    c = HttpClient(retries=3, base_delay=0.001)
    with pytest.raises(ConsentIQError) as caught:
        c.send(_Request("GET", f"{server}/redirect", headers=lambda: {"authorization": "Bearer iqk_test"}))
    assert (caught.value.status, caught.value.error_code) == (302, "HTTP_ERROR")
    assert [path for path, _ in seen] == ["/redirect"]


def test_the_urllib_transport_stops_reading_past_the_size_cap(server: str) -> None:
    response = UrllibTransport()(HttpRequest("GET", f"{server}/huge", {}, None, 10))
    assert len(response.body) == MAX_RESPONSE_BYTES + 1


def test_the_urllib_transport_times_out_a_trickling_answer(server: str) -> None:
    with pytest.raises(TimeoutError):
        UrllibTransport()(HttpRequest("GET", f"{server}/trickle", {}, None, 0.35))


def test_refuses_an_oversized_answer_without_retrying(no_sleep: list[float]) -> None:
    t = FakeTransport(answer(200, "x" * (MAX_RESPONSE_BYTES + 1)))
    err = fail(client(t))
    assert (err.error_code, err.may_have_succeeded) == ("INVALID_RESPONSE", True)
    assert len(t.requests) == 1


def test_an_oversized_refusal_is_an_http_error_handled_by_its_status(no_sleep: list[float]) -> None:
    huge = "x" * (MAX_RESPONSE_BYTES + 1)
    t = FakeTransport(answer(503, huge), answer(200, {"ok": 1}))
    assert client(t).send(_Request("GET", "https://x"))[0] == {"ok": 1}
    assert len(t.requests) == 2
    t = FakeTransport(answer(400, huge))
    err = fail(client(t))
    assert (err.status, err.error_code, err.may_have_succeeded) == (400, "HTTP_ERROR", False)
    assert len(t.requests) == 1


def test_a_2xx_missing_a_required_field_is_invalid_and_not_retried(no_sleep: list[float]) -> None:
    t = FakeTransport(answer(200, {"success": True, "consentId": "c1"}))
    err = fail(client(t), model=CollectResponse)
    assert (err.status, err.error_code, err.may_have_succeeded) == (200, "INVALID_RESPONSE", True)
    assert "proofHash" in err.message
    assert len(t.requests) == 1


def test_zero_retries_means_one_attempt(no_sleep: list[float]) -> None:
    t = FakeTransport(problem(503))
    fail(client(t, 0))
    assert len(t.requests) == 1
    assert no_sleep == []


def test_reads_retry_after_as_seconds_or_an_http_date() -> None:
    assert _retry_after_seconds({"retry-after": "7"}) == 7
    for lenient in ("-1", "1.5", "1e3", "+7", "\u0667", "inf", "nan"):
        assert _retry_after_seconds({"retry-after": lenient}) is None, lenient
    future = format_datetime(datetime.now(UTC) + timedelta(seconds=120), usegmt=True)
    assert 110 <= (_retry_after_seconds({"retry-after": future}) or 0) <= 120
    past = format_datetime(datetime.now(UTC) - timedelta(seconds=120), usegmt=True)
    assert _retry_after_seconds({"retry-after": past}) == 0
    assert _retry_after_seconds({"retry-after": "Not a date"}) is None


def test_an_http_date_retry_after_is_capped_by_max_delay(no_sleep: list[float]) -> None:
    future = format_datetime(datetime.now(UTC) + timedelta(hours=1), usegmt=True)
    client(FakeTransport(answer(503, {}, {"retry-after": future}), answer(200, {}))).send(_Request("GET", "https://x"))
    assert no_sleep == [0.005]


def test_keeps_the_key_and_the_body_out_of_a_request_repr() -> None:
    text = repr(HttpRequest("POST", "https://x", {"authorization": "Bearer iqk_secret"}, b'{"email":"a@b.co"}', 1))
    assert "iqk_secret" not in text
    assert "a@b.co" not in text
