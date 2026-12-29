"""Sign-in, token and token check (TSK-W1-03).

Every request goes over HTTP to the service on a loopback port. Every value here is a test value.
Keys and passwords are made at run time.
"""

import base64
import hashlib
import hmac
import http.client
import json
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Callable, Generator, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import jwt
import pytest
import uvicorn
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from pydantic import BaseModel

from src.app import create_app
from src.common.auth.password_hash import hash_password
from src.configs.settings import AppSettings, ServiceSettings
from src.di import dependency_container
from src.logging.setup import get_logger
from src.utils.clock import Clock
from tests._helpers.database import server_url

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "make_password_hash.py"
LOGIN = "/api/v1/auth/login"
OFFERS = "/api/v1/offers"
USERNAME = "test-operator"
TWELVE_HOURS = 12 * 60 * 60
JSON_TYPE = {"Content-Type": "application/json"}
HS256_HEADER = b'{"alg":"HS256","typ":"JWT"}'
UNSIGNED_HEADER = b'{"alg":"none"}'

OFFER: dict[str, Any] = {
    "attempt_id": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d",
    "keep_by": "2027-01-04T10:00:38Z",
    "shop": "Test Shop",
    "items": "Basmati rice, 5 kg bag",
    "price_or_discount": "10% off",
    "conditions": "No other conditions",
    "start_date": "2027-01-05",
    "end_date": "2027-01-12",
    "stock_statements": ["while_stock_lasts"],
    "shop_agreement_confirmed": True,
}


class Reply:
    def __init__(self, status: int, body: bytes) -> None:
        self.status = status
        self.body = body

    def json(self) -> dict[str, Any]:
        return json.loads(self.body)


class Service:
    def __init__(self, port: int) -> None:
        self._port = port

    def request(
        self,
        method: str,
        path: str,
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> Reply:
        connection = http.client.HTTPConnection("127.0.0.1", self._port, timeout=10)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return Reply(response.status, response.read())
        finally:
            connection.close()

    def sign_in(self, username: str, password: str) -> Reply:
        body = json.dumps({"username": username, "password": password}).encode()
        return self.request("POST", LOGIN, body, JSON_TYPE)

    def record(self, authorization: str | None, body: bytes | None = None) -> Reply:
        headers = dict(JSON_TYPE)
        if authorization is not None:
            headers["Authorization"] = authorization
        return self.request("POST", OFFERS, body or json.dumps(OFFER).encode(), headers)


@contextmanager
def _running() -> Generator[Service]:
    """Start the application as a new process would read its settings, and serve it."""
    AppSettings.reset_instance()
    ServiceSettings.reset_instance()
    with _serving(create_app()) as service:
        yield service


@contextmanager
def _serving(app: FastAPI) -> Generator[Service]:
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=0, http="h11"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not server.started:
        assert thread.is_alive() and time.monotonic() < deadline, "the service did not start"
        time.sleep(0.01)
    try:
        yield Service(server.servers[0].sockets[0].getsockname()[1])
    finally:
        server.should_exit = True
        thread.join(timeout=10)


class Keys:
    def __init__(self) -> None:
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.private = key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
        self.public = key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
        )


class Configured:
    def __init__(self, keys: Keys, password: str) -> None:
        self.keys = keys
        self.password = password


@pytest.fixture(autouse=True)
def clean_state(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in ("APP_ENVIRONMENT", "APP_LOG_LEVEL", "LOG_FORMAT", "APP_HOST", "APP_PORT"):
        monkeypatch.delenv(name, raising=False)
    AppSettings.reset_instance()
    ServiceSettings.reset_instance()
    dependency_container.reset_container()
    yield
    get_logger().remove()
    AppSettings.reset_instance()
    ServiceSettings.reset_instance()
    dependency_container.reset_container()


@pytest.fixture
def configured(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Configured:
    keys = Keys()
    password = f"test password {uuid.uuid4().hex}"
    (tmp_path / "private.pem").write_bytes(keys.private)
    (tmp_path / "public.pem").write_bytes(keys.public)
    values = {
        "SHOP_NAME": "Test Shop",
        "SHOP_TIME_ZONE": "Asia/Kolkata",
        "JWT_PRIVATE_KEY_PATH": str(tmp_path / "private.pem"),
        "JWT_PUBLIC_KEY_PATH": str(tmp_path / "public.pem"),
        "OPERATOR_USERNAME": USERNAME,
        "OPERATOR_PASSWORD_HASH": hash_password(password),
        # The service checks the database as it starts; sign-in writes nothing to it.
        "DATABASE_URL": server_url(),
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    return Configured(keys, password)


@pytest.fixture
def service(configured: Configured) -> Iterator[Service]:
    with _running() as running:
        yield running


def _token(private: bytes, username: str = USERNAME, expires_in: int = 3600) -> str:
    now = int(time.time())
    claims = {"sub": username, "iat": now - 7200, "exp": now + expires_in}
    return jwt.encode(claims, private, algorithm="RS256")


def _segment(content: bytes) -> str:
    return base64.urlsafe_b64encode(content).rstrip(b"=").decode("ascii")


def _claims_segment(username: str) -> str:
    claims = {"sub": username, "exp": int(time.time()) + 3600}
    return _segment(json.dumps(claims).encode())


def _assert_server_time(value: str) -> None:
    assert value.endswith("Z")
    assert abs(datetime.fromisoformat(value).timestamp() - time.time()) < 60


def _assert_unauthorized(reply: Reply) -> None:
    assert reply.status == 401
    content = reply.json()
    assert set(content) == {"outcome", "problems", "server_time"}
    assert content["outcome"] == "refused"
    assert content["problems"] == [{"code": "UNAUTHORIZED"}]
    _assert_server_time(content["server_time"])


def test_tcs_053_sign_in_gives_a_token_that_recording_accepts(
    configured: Configured, service: Service
) -> None:
    """TCS-053: the configured operator signs in and uses the token."""
    before = int(time.time())

    reply = service.sign_in(USERNAME, configured.password)

    assert reply.status == 200
    content = reply.json()
    assert set(content) == {"token", "server_time"}
    _assert_server_time(content["server_time"])
    token = content["token"]
    assert jwt.get_unverified_header(token)["alg"] == "RS256"
    claims = jwt.decode(token, configured.keys.public, algorithms=["RS256"])
    assert claims["sub"] == USERNAME
    assert claims["exp"] - claims["iat"] == TWELVE_HOURS
    assert before <= claims["iat"] <= int(time.time())
    assert service.record(f"Bearer {token}").status != 401


@pytest.mark.parametrize(
    ("username", "password"),
    [
        (USERNAME, "{password}-wrong"),
        ("someone-else", "{password}"),
        ("someone-else", "wrong-password"),
        (USERNAME.upper(), "{password}"),
        (USERNAME, "{password} "),
        (USERNAME, " {password}"),
        ("", ""),
        (USERNAME, ""),
        ("", "{password}"),
    ],
)
def test_tcs_054_wrong_sign_in_values_are_one_same_refusal(
    username: str, password: str, configured: Configured, service: Service
) -> None:
    """TCS-054: each wrong or empty value is refused and the reply does not say which."""
    reply = service.sign_in(username, password.format(password=configured.password))

    _assert_unauthorized(reply)


@pytest.mark.parametrize(
    "refused",
    [
        "no token",
        "no scheme",
        "another scheme",
        "empty",
        "garbled",
        "not ascii",
        "deeply nested header",
        "another key",
        "unsigned",
        "HS256 with the public key",
        "altered content",
        "another operator",
        "no expiry",
    ],
)
def test_tcs_056_a_refused_token_records_nothing(
    refused: str, configured: Configured, service: Service
) -> None:
    """TCS-056: every token that was not issued to the configured operator is 401."""
    good = _token(configured.keys.private)
    header, _, signature = good.split(".")
    hs256 = f"{_segment(HS256_HEADER)}.{_claims_segment(USERNAME)}"
    mac = hmac.new(configured.keys.public, hs256.encode(), hashlib.sha256).digest()
    authorization = {
        "no token": None,
        "no scheme": good,
        "another scheme": f"Basic {good}",
        "empty": "Bearer ",
        "garbled": "Bearer not.a.token",
        "not ascii": "Bearer é.é.é",
        "deeply nested header": f"Bearer {_segment(b'[' * 9000)}.e30.AA",
        "another key": f"Bearer {_token(Keys().private)}",
        "unsigned": f"Bearer {_segment(UNSIGNED_HEADER)}.{_claims_segment(USERNAME)}.",
        "HS256 with the public key": f"Bearer {hs256}.{_segment(mac)}",
        "altered content": f"Bearer {header}.{_claims_segment(USERNAME)}.{signature}",
        "another operator": f"Bearer {_token(configured.keys.private, 'another-operator')}",
        "no expiry": "Bearer "
        + jwt.encode({"sub": USERNAME}, configured.keys.private, algorithm="RS256"),
    }[refused]

    _assert_unauthorized(service.record(authorization))
    assert service.record(f"Bearer {good}").status != 401


@pytest.mark.parametrize("blank", [None, "   "])
def test_tcs_060_with_no_operator_every_sign_in_and_token_is_refused(
    blank: str | None,
    configured: Configured,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """TCS-060: both operator values absent or blank, and a token issued earlier."""
    with _running() as earlier:
        token = earlier.sign_in(USERNAME, configured.password).json()["token"]
    for name in ("OPERATOR_USERNAME", "OPERATOR_PASSWORD_HASH"):
        if blank is None:
            monkeypatch.delenv(name)
        else:
            monkeypatch.setenv(name, blank)
    dependency_container.reset_container()
    capsys.readouterr()

    with _running() as service:
        _assert_unauthorized(service.sign_in(USERNAME, configured.password))
        _assert_unauthorized(service.sign_in("", ""))
        _assert_unauthorized(service.record(f"Bearer {token}"))

    warnings = [line for line in capsys.readouterr().err.splitlines() if "| WARNING |" in line]
    assert len(warnings) == 1
    assert "OPERATOR_USERNAME" in warnings[0]
    assert "OPERATOR_PASSWORD_HASH" in warnings[0]
    assert USERNAME not in warnings[0]
    assert configured.password not in warnings[0]


# The first two faults are before a token exists; the third is after one is issued, so that a
# token written to the log would be seen.
@pytest.mark.parametrize("failing", ["verify_password", "issue_token", "Clock.server_time"])
def test_tcs_061_a_fault_during_sign_in_shows_no_detail(
    failing: str,
    configured: Configured,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """TCS-061: a forced unexpected fault is a bare 500."""
    detail = f"forced-fault-{uuid.uuid4().hex}"

    def fault(*_: object) -> str:
        raise RuntimeError(detail)

    monkeypatch.setattr(f"src.business_services.auth_service.{failing}", fault)

    # Started here, not by a fixture, so that the log sinks write to the captured streams.
    with _running() as service:
        reply = service.sign_in(USERNAME, configured.password)

    assert reply.status == 500
    assert reply.body == b"Internal Server Error"
    # Read after the service has stopped: the server logs the traceback after it sends the reply.
    output = capsys.readouterr()
    # The logged fault shows that the logs were captured; an empty capture fails.
    assert detail in output.err
    for text in (output.out, output.err):
        assert configured.password not in text
        assert "eyJ" not in text


def test_tcs_069_a_hash_of_another_password_refuses_the_intended_one(
    configured: Configured, monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-069: the service starts, and the intended password is 401."""
    monkeypatch.setenv("OPERATOR_PASSWORD_HASH", hash_password(uuid.uuid4().hex))

    with _running() as service:
        _assert_unauthorized(service.sign_in(USERNAME, configured.password))


def test_tcs_070_each_hash_from_the_script_signs_the_operator_in(
    configured: Configured, monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-070: two salted hashes of one password, each configured in turn."""
    password = f"test password {uuid.uuid4().hex} é"
    hashes = [
        subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=f"{password}\n",
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        ).stdout.removesuffix("\n")
        for _ in range(2)
    ]

    assert hashes[0] != hashes[1]
    for password_hash in hashes:
        assert password not in password_hash
        monkeypatch.setenv("OPERATOR_PASSWORD_HASH", password_hash)
        dependency_container.reset_container()
        with _running() as service:
            assert service.sign_in(USERNAME, password).status == 200


@pytest.mark.parametrize(
    "body",
    [b'{"items": ', json.dumps({"attempt_id": OFFER["attempt_id"]}).encode()],
    ids=["broken body", "every part missing"],
)
@pytest.mark.parametrize("refused", ["another key", "expired", "another operator"])
def test_tcs_078_a_refused_token_is_401_before_the_body_is_judged(
    refused: str, body: bytes, configured: Configured, service: Service
) -> None:
    """TCS-078: the token is checked first; a good token with the same body is not 401."""
    private = configured.keys.private
    token = {
        "another key": _token(Keys().private),
        "expired": _token(private, expires_in=-5),
        "another operator": _token(private, "another-operator"),
    }[refused]

    _assert_unauthorized(service.record(f"Bearer {token}", body))
    assert service.record(f"Bearer {_token(private)}", body).status != 401


@pytest.mark.parametrize(
    ("body", "content_type"),
    [
        (None, "application/json"),
        (b"", "application/json"),
        (b'{"username": ', "application/json"),
        (b"\xff\xfe\x00", "application/json"),
        (b"[" * 100_000, "application/json"),
        (b'["test-operator"]', "application/json"),
        (b'"test-operator"', "application/json"),
        (b"null", "application/json"),
        (b"{}", "application/json"),
        (b'{"username": "test-operator"}', "application/json"),
        (b'{"username": 1, "password": 2}', "application/json"),
        (b'{"username": null, "password": null}', "application/json"),
        (b'{"username": "\\udcff", "password": "x"}', "application/json"),
        (b'{"username": "test-operator", "password": "\\udcff"}', "application/json"),
        (b"PASSWORD_BODY", "text/plain"),
        (b"PASSWORD_BODY", None),
    ],
    ids=[
        "no body",
        "empty",
        "malformed",
        "not UTF-8",
        "deeply nested",
        "an array",
        "a string",
        "null",
        "no members",
        "no password",
        "numbers",
        "null values",
        "surrogate username",
        "surrogate password",
        "wrong Content-Type",
        "no Content-Type",
    ],
)
def test_tcs_084_an_unreadable_sign_in_is_401_with_no_part(
    body: bytes | None, content_type: str | None, configured: Configured, service: Service
) -> None:
    """TCS-084: no `part` member at all, and nothing sent is echoed."""
    if body == b"PASSWORD_BODY":
        body = json.dumps({"username": USERNAME, "password": configured.password}).encode()
    headers = {} if content_type is None else {"Content-Type": content_type}

    for reply in (
        service.request("POST", LOGIN, body, headers),
        service.sign_in(USERNAME, "wrong-password"),
    ):
        _assert_unauthorized(reply)
        assert "part" not in reply.json()["problems"][0]


def test_the_token_times_are_judged_by_the_service_clock(
    configured: Configured, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Spec § decisions SDC-02: 12 hours by the clock that issued the token, not another one."""
    ahead = timedelta(days=60)

    def shifted_now(_: Clock) -> datetime:
        return datetime.now(UTC) + ahead

    monkeypatch.setattr(Clock, "now", shifted_now)

    with _running() as service:
        token = service.sign_in(USERNAME, configured.password).json()["token"]
        assert service.record(f"Bearer {token}").status != 401

        ahead += timedelta(hours=12)
        assert service.record(f"Bearer {token}").status == 401

        ahead = timedelta()
        assert service.record(f"Bearer {token}").status == 401


@pytest.mark.parametrize(
    "path",
    ["/docs", "/docs/oauth2-redirect", "/redoc", "/openapi.json", "/", OFFERS, f"{LOGIN}/"],
)
def test_sign_in_is_the_only_public_path(path: str, service: Service) -> None:
    """Spec § interfaces: `/api/v1/auth/login` is the only public path."""
    _assert_unauthorized(service.request("GET", path))


def test_the_api_description_has_no_framework_422(configured: Configured) -> None:
    """Spec § interfaces: the framework's default 422 is not in the generated description."""
    schema = create_app().openapi()

    assert set(schema["paths"]) == {LOGIN, OFFERS}
    assert "422" not in schema["paths"][LOGIN]["post"]["responses"]
    assert not {"HTTPValidationError", "ValidationError"} & set(schema["components"]["schemas"])


class ProbeBody(BaseModel):
    word: str


def _probe_route(body: ProbeBody) -> None:
    return None


@pytest.fixture
def probe(configured: Configured) -> Iterator[Callable[[bytes], Reply]]:
    """A route with a body beside sign-in, standing for any protected route that takes one."""
    app = create_app()
    app.add_api_route("/api/v1/probe", _probe_route, methods=["POST"])
    with _serving(app) as service:
        headers = {**JSON_TYPE, "Authorization": f"Bearer {_token(configured.keys.private)}"}
        yield lambda body: service.request("POST", "/api/v1/probe", body, headers)


@pytest.mark.parametrize(
    "body", [b'{"word": ', b'{"word": 1}', b"\xff\xfe\x00"], ids=["malformed", "type", "not UTF-8"]
)
def test_a_rejected_body_outside_sign_in_is_invalid_request(
    body: bytes, configured: Configured, probe: Callable[[bytes], Reply]
) -> None:
    """Spec § interfaces: a body the framework rejects is INVALID_REQUEST, echoing nothing."""
    reply = probe(body)

    assert reply.status == 422
    content = reply.json()
    assert content["outcome"] == "refused"
    assert content["problems"] == [{"code": "INVALID_REQUEST"}]
    _assert_server_time(content["server_time"])
    assert set(content) == {"outcome", "problems", "server_time"}
