"""The record route, its request rules and its refusals (TSK-W2-02).

Every request goes over HTTP to the service on a loopback port, and rows are read with plain SQL
from a real PostgreSQL 16. Every value here is a test value. Keys and
passwords are made at run time.
"""

import asyncio
import http.client
import json
import logging
import threading
import time
import uuid
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pytest
import uvicorn
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.routing import iter_route_contexts
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from src.app import create_app
from src.common.auth.password_hash import hash_password
from src.configs.settings import AppSettings, ServiceSettings
from src.di import dependency_container
from src.logging.setup import get_logger
from src.utils.clock import Clock
from tests._helpers.database import throwaway_database

LOGIN = "/api/v1/auth/login"
OFFERS = "/api/v1/offers"
USERNAME = "test-operator"
SHOP = "Test Shop"
ZONE = "Asia/Kolkata"
JSON_TYPE = {"Content-Type": "application/json"}
FRAMEWORK_PATHS = ("/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc")
TEXT_PARTS = ("shop", "items", "price_or_discount", "conditions")
ABSENT = object()


class Reply:
    def __init__(self, status: int, body: bytes) -> None:
        self.status = status
        self.body = body

    def json(self) -> dict[str, Any]:
        return json.loads(self.body)


class Service:
    """The running application and the store behind it."""

    def __init__(self, port: int, database: str, password: str) -> None:
        self._port = port
        self._database = database
        self.password = password
        self.token = ""

    def request(
        self,
        method: str,
        path: str,
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> Reply:
        connection = http.client.HTTPConnection("127.0.0.1", self._port, timeout=60)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return Reply(response.status, response.read())
        finally:
            connection.close()

    def sign_in(self, username: str = USERNAME, password: str | None = None) -> Reply:
        given = self.password if password is None else password
        body = json.dumps({"username": username, "password": given}).encode()
        return self.request("POST", LOGIN, body, JSON_TYPE)

    def send(self, body: bytes | None, token: str | None = "") -> Reply:
        """Send to recordOffer, with the signed-in token unless another or None is given."""
        headers = dict(JSON_TYPE)
        if token is not None:
            headers["Authorization"] = f"Bearer {token or self.token}"
        return self.request("POST", OFFERS, body, headers)

    def record(self, offer: dict[str, Any], token: str | None = "") -> Reply:
        return self.send(json.dumps(offer).encode(), token)

    def rows(self) -> list[dict[str, Any]]:
        async def read() -> list[dict[str, Any]]:
            engine = create_async_engine(self._database, poolclass=NullPool)
            try:
                async with engine.connect() as connection:
                    result = await connection.execute(text("SELECT * FROM offers"))
                    return [dict(row) for row in result.mappings()]
            finally:
                await engine.dispose()

        return asyncio.run(read())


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


@contextmanager
def _running(tmp_path: Path, shop: str = SHOP, **environment: str) -> Generator[Service]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private, public = tmp_path / "private.pem", tmp_path / "public.pem"
    private.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    public.write_bytes(
        key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )
    password = f"test password {uuid.uuid4().hex}"
    with throwaway_database() as database, pytest.MonkeyPatch.context() as patch:
        values = {
            "SHOP_NAME": shop,
            "SHOP_TIME_ZONE": ZONE,
            "JWT_PRIVATE_KEY_PATH": str(private),
            "JWT_PUBLIC_KEY_PATH": str(public),
            "OPERATOR_USERNAME": USERNAME,
            "OPERATOR_PASSWORD_HASH": hash_password(password),
            "DATABASE_URL": database,
        } | environment
        for name, value in values.items():
            patch.setenv(name, value)
        config = uvicorn.Config(create_app(), host="127.0.0.1", port=0, http="h11")
        server = uvicorn.Server(config)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        deadline = time.monotonic() + 10
        while not server.started:
            assert thread.is_alive() and time.monotonic() < deadline, "the service did not start"
            time.sleep(0.01)
        try:
            port = server.servers[0].sockets[0].getsockname()[1]
            yield Service(port, database, password)
        finally:
            server.should_exit = True
            thread.join(timeout=10)


def _signed_in(service: Service) -> Service:
    service.token = service.sign_in().json()["token"]
    return service


@pytest.fixture
def service(tmp_path: Path) -> Iterator[Service]:
    with _running(tmp_path) as running:
        yield _signed_in(running)


def _today() -> date:
    return datetime.now(ZoneInfo(ZONE)).date()


def _keep_by(server_time: str | None = None) -> str:
    base = datetime.now(UTC) if server_time is None else datetime.fromisoformat(server_time)
    return (base + timedelta(seconds=60)).isoformat(timespec="seconds")


def _offer(**changes: Any) -> dict[str, Any]:
    """The complete offer O of the test cases; a member set to ABSENT is left out."""
    offer = {
        "attempt_id": str(uuid.uuid4()),
        "keep_by": _keep_by(),
        "shop": SHOP,
        "items": "2 kg rice",
        "price_or_discount": "10% off",
        "conditions": "one per customer",
        "start_date": _today().isoformat(),
        "end_date": (_today() + timedelta(days=7)).isoformat(),
        "stock_statements": ["while_stock_lasts"],
        "shop_agreement_confirmed": True,
    } | changes
    return {name: value for name, value in offer.items() if value is not ABSENT}


def _assert_server_time(value: str, now: datetime | None = None) -> None:
    assert value.endswith("Z")
    expected = datetime.now(UTC) if now is None else now
    assert abs((datetime.fromisoformat(value) - expected).total_seconds()) < 60


def _assert_recorded(reply: Reply, now: datetime | None = None) -> None:
    assert reply.status == 200, reply.body
    content = reply.json()
    assert set(content) == {"outcome", "problems", "server_time"}
    assert content["outcome"] == "recorded"
    assert content["problems"] == []
    _assert_server_time(content["server_time"], now)


def _problems(reply: Reply, status: int = 422, now: datetime | None = None) -> list[Any]:
    assert reply.status == status, reply.body
    content = reply.json()
    assert set(content) == {"outcome", "problems", "server_time"}
    assert content["outcome"] == "refused"
    _assert_server_time(content["server_time"], now)
    return content["problems"]


def _missing(part: str) -> dict[str, str]:
    return {"code": "MISSING_PART", "part": part}


def test_tcs_001_the_operator_signs_in_and_records_a_complete_offer(tmp_path: Path) -> None:
    """TCS-001: one row with each part as sent and the confirmation true."""
    with _running(tmp_path) as service:
        signed_in = service.sign_in()
        assert signed_in.status == 200
        content = signed_in.json()
        assert set(content) == {"token", "server_time"}
        service.token = content["token"]
        offer = _offer(keep_by=_keep_by(content["server_time"]))

        _assert_recorded(service.record(offer))

        [row] = service.rows()
        assert str(row["attempt_id"]) == offer["attempt_id"]
        for part in TEXT_PARTS:
            assert row[part] == offer[part]
        assert row["start_date"].isoformat() == offer["start_date"]
        assert row["end_date"].isoformat() == offer["end_date"]
        assert [row["stock_statement"]] == offer["stock_statements"]
        assert row["shop_agreement_confirmed"] is True


def test_tcs_002_every_part_is_kept_code_point_for_code_point(service: Service) -> None:
    """TCS-002: no trimming, case change, normalisation or cut."""
    awkward = "  MiXed Case \t दुकान 米 \U0001f35a\r\ne\u0301 \n  "
    offer = _offer(
        shop=f"  {SHOP.upper()}  ",
        items=awkward + "é" * (1_000_000 - len(awkward)),
        price_or_discount=f"  ₹10 छूट {awkward}",
        conditions=awkward,
        stock_statements=["held_until_end_date"],
    )
    assert len(offer["items"]) == 1_000_000

    _assert_recorded(service.record(offer))

    [row] = service.rows()
    for part in TEXT_PARTS:
        assert row[part] == offer[part]
    assert row["start_date"].isoformat() == offer["start_date"]
    assert row["end_date"].isoformat() == offer["end_date"]
    assert row["stock_statement"] == "held_until_end_date"


def test_tcs_005_each_text_part_left_out_or_blank_is_one_missing_part(service: Service) -> None:
    """TCS-005: absent, empty, one space and several spaces, for each of the four text parts."""
    for part in TEXT_PARTS:
        for value in (ABSENT, "", " ", "     "):
            reply = service.record(_offer(**{part: value}))

            assert _problems(reply) == [_missing(part)], (part, value)

    assert service.rows() == []


def test_tcs_015_the_shop_is_known_whatever_its_case_and_end_spaces(tmp_path: Path) -> None:
    """TCS-015: a shop name with non-English letters, in another case and with spaces."""
    with _running(tmp_path, shop="Épicerie Åsa Ñandú") as running:
        service = _signed_in(running)
        sent = "   éPICERIE åSA ñANDÚ  "

        _assert_recorded(service.record(_offer(shop=sent)))

        [row] = service.rows()
        assert row["shop"] == sent


@pytest.mark.parametrize(
    "body",
    [
        b'{"items": ',
        b"\xff\xfe\x00",
        b"[" * 100_000 + b"]" * 100_000,
        b'["a-sent-value"]',
        b'"a-sent-value"',
        b"918273645",
        b"null",
        b"",
    ],
    ids=["broken", "not UTF-8", "deeply nested", "array", "string", "number", "null", "empty"],
)
def test_tcs_026_an_unreadable_body_is_invalid_request_alone(body: bytes, service: Service) -> None:
    """TCS-026: the contract's shape, never 500 or the framework's own, and nothing echoed."""
    reply = service.send(body)

    assert _problems(reply) == [{"code": "INVALID_REQUEST"}]
    assert b"a-sent-value" not in reply.body
    assert b"918273645" not in reply.body
    assert service.rows() == []


@pytest.mark.parametrize("content_type", ["text/plain", None], ids=["wrong", "missing"])
def test_act_05_a_body_not_declared_as_json_is_invalid_request(
    content_type: str | None, service: Service
) -> None:
    """Spec § interfaces: a whole offer without the JSON Content-Type is not a JSON object."""
    headers = {"Authorization": f"Bearer {service.token}"}
    if content_type is not None:
        headers["Content-Type"] = content_type

    reply = service.request("POST", OFFERS, json.dumps(_offer()).encode(), headers)

    assert _problems(reply) == [{"code": "INVALID_REQUEST"}]
    assert service.rows() == []


@pytest.mark.parametrize(
    "body",
    [
        b'{"items": ',
        json.dumps(
            {"attempt_id": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d", "keep_by": _keep_by()}
        ).encode(),
    ],
    ids=["broken body", "every part missing"],
)
def test_tcs_058_the_token_is_judged_before_the_body(body: bytes, service: Service) -> None:
    """TCS-058: 401 with a refused token; 422 for the same body with a good one."""
    refused = service.send(body, token="not.a.token")
    judged = service.send(body)

    assert _problems(refused, status=401) == [{"code": "UNAUTHORIZED"}]
    expected = [{"code": "INVALID_REQUEST"}]
    if body.endswith(b"}"):
        parts = (*TEXT_PARTS, "start_date", "end_date", "stock_statements")
        expected = [_missing(part) for part in parts] + [{"code": "AGREEMENT_NOT_CONFIRMED"}]
    assert _problems(judged) == expected
    assert service.rows() == []


def test_tcs_062_the_row_names_the_operator_and_the_time_of_writing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-062: recorded_by is the configured username; recorded_at is the service's clock."""
    now = datetime(2027, 3, 1, 6, 0, 0, 123456, tzinfo=UTC)

    def controlled(_: Clock) -> datetime:
        return now

    monkeypatch.setattr(Clock, "now", controlled)
    with _running(tmp_path) as running:
        service = _signed_in(running)
        signed_in_at = now
        now = signed_in_at + timedelta(minutes=5)

        reply = service.record(
            _offer(
                keep_by=(now + timedelta(seconds=60)).isoformat(),
                start_date="2027-03-01",
                end_date="2027-03-08",
            )
        )

        _assert_recorded(reply, now)
        [row] = service.rows()
        assert row["recorded_by"] == USERNAME
        assert row["recorded_at"] == now
        assert row["recorded_at"].utcoffset() is not None


def test_tcs_064_only_sign_in_and_record_exist_and_nothing_is_given_back(tmp_path: Path) -> None:
    """TCS-064: the routes, the description, and every try at a read or a list."""
    with _running(tmp_path) as running:
        service = _signed_in(running)
        offer = _offer(items=f"kept-{uuid.uuid4().hex}")
        _assert_recorded(service.record(offer))
        app = create_app()

        schema = app.openapi()
        operations = {(path, method) for path, item in schema["paths"].items() for method in item}
        assert operations == {(LOGIN, "post"), (OFFERS, "post")}
        described = json.dumps(schema)
        assert "HTTPValidationError" not in described
        record_offer = schema["paths"][OFFERS]["post"]
        assert record_offer["operationId"] == "recordOffer"
        assert "OutcomeReply" in json.dumps(record_offer["responses"]["422"])
        # The routes served, a route left out of the description included. `app.routes` alone
        # does not list the routes of an included router.
        served = [
            (route.path, sorted(route.methods or ()))
            for route in iter_route_contexts(app.routes)
            if route.path not in FRAMEWORK_PATHS
        ]
        assert sorted(served) == [(LOGIN, ["POST"]), (OFFERS, ["POST"])]

        attempt_id = offer["attempt_id"]
        paths = [
            OFFERS,
            f"{OFFERS}/",
            f"{OFFERS}/{attempt_id}",
            f"{OFFERS}?attempt_id={attempt_id}",
            "/api/v1/shops",
            f"/api/v1/shops/{uuid.uuid4().hex}",
            "/offers",
            "/shops",
            "/openapi.json",
            "/docs",
            "/",
        ]
        for path in paths:
            for token in (service.token, None):
                headers = {} if token is None else {"Authorization": f"Bearer {token}"}
                reply = service.request("GET", path, headers=headers)
                # The framework's own description is the one reply that is not a refusal.
                if path in ("/openapi.json", "/docs") and token is not None:
                    assert reply.status == 200
                else:
                    assert reply.status in (401, 404, 405, 307), (path, reply.status)
                for given in (offer["items"], offer["conditions"], SHOP, USERNAME):
                    assert given.encode() not in reply.body, (path, given)


class _Collected(logging.Handler):
    def __init__(self) -> None:
        super().__init__(level=1)
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(self.format(record))


def test_tcs_065_no_reply_and_no_log_line_holds_what_was_sent(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """TCS-065: at the most detailed level, over sign-in, a record, each refusal and bad bodies.

    Also two sendings the store itself refuses: its error names what was sent.
    """
    mark = f"distinct-{uuid.uuid4().hex}"
    # Short: the driver cuts a long value in its message, which would hide a leak from the check.
    cut_proof = uuid.uuid4().hex[:12]
    collected = _Collected()
    replies: list[Reply] = []
    with _running(tmp_path, APP_LOG_LEVEL="TRACE") as service:
        logging.getLogger().addHandler(collected)
        try:
            signed_in = service.sign_in()
            token = signed_in.json()["token"]
            service.token = token
            replies.append(service.sign_in(f"user-{mark}", f"password-{mark}"))
            replies.append(service.sign_in(USERNAME, f"password-{mark}"))
            marked = {
                "items": f"items-{mark}",
                "price_or_discount": f"price-{mark}",
                "conditions": f"conditions-{mark}",
            }
            offers = [
                _offer(**marked),
                _offer(**marked, end_date=ABSENT),
                _offer(**marked, shop=f"shop-{mark}"),
                _offer(**marked, start_date="2031-05-06", end_date="2031-05-05"),
                _offer(**marked, start_date="2001-02-03", end_date="2001-02-04"),
                _offer(**marked, shop_agreement_confirmed=False),
                _offer(**marked, attempt_id=f"attempt-{mark}"),
                _offer(**marked, keep_by=f"keep-{mark}"),
                _offer(**marked, stock_statements=[f"stock-{mark}"]),
                _offer(**marked, shop_agreement_confirmed=f"agreed-{mark}"),
            ]
            replies.extend(service.record(offer) for offer in offers)
            replies.append(service.send(f'{{"items": "items-{mark}"'.encode()))
            replies.append(service.record(_offer(**marked), token="refused.token.value"))
            assert [reply.status for reply in replies] == [401, 401, 200] + [422] * 10 + [401]
            kept_id = offers[0]["attempt_id"]
            store_refused = [
                service.record(_offer(**marked, attempt_id=kept_id)),
                service.record(_offer(**marked | {"items": f"{cut_proof} 5 kg rice \ud800"})),
            ]
            # How these are answered is not this case's; only that neither is taken as recorded.
            assert all(reply.status != 200 for reply in store_refused)
            replies.extend(store_refused)
            rows = service.rows()
            password = service.password
        finally:
            logging.getLogger().removeHandler(collected)

    captured = capsys.readouterr()
    logs = "\n".join([captured.out, captured.err, *collected.lines])
    # The service logs its start at DEBUG: an empty capture fails.
    assert "Business service initialized" in logs
    password_hash_prefix = "scrypt"
    private_key = (tmp_path / "private.pem").read_text().splitlines()[1]
    secrets = [mark, password, token, USERNAME, private_key, "2031-05-0", "2001-02-0"]
    secrets += [kept_id, cut_proof]
    assert len(rows) == 1
    assert [given for given in secrets if given in logs] == []
    for given in secrets:
        for reply in replies:
            assert given.encode() not in reply.body
    assert password_hash_prefix not in logs
    assert SHOP not in logs
    assert signed_in.status == 200
    assert set(signed_in.json()) == {"token", "server_time"}
    for given in (password, USERNAME, private_key):
        assert given.encode() not in signed_in.body


DATE_FORMS = [
    "20270310",
    "2027-W10-3",
    "2027W103",
    "2027-069",
    "2027/03/10",
    "2027.03.10",
    "10/03/2027",
    "March 10 2027",
    "27-03-10",
    "+2027-03-10",
    "2027-3-10",
    "2027-03-10T00:00:00Z",
    "2027-03-10Z",
    "2027-03-10+05:30",
    "2027-03-10 ",
    "2027-03-10\n",
    "２０２７-０３-１０",
    "٢٠٢٧-٠٣-١٠",
]


def test_tcs_072_only_yyyy_mm_dd_is_read_as_a_date(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-072: every other way of writing 10 March 2027 is a missing part."""
    now = datetime(2027, 3, 1, 6, 0, 0, tzinfo=UTC)

    def fixed(_: Clock) -> datetime:
        return now

    monkeypatch.setattr(Clock, "now", fixed)

    def attempt(**changes: Any) -> dict[str, Any]:
        base = {
            "keep_by": "2027-03-01T06:01:00Z",
            "start_date": "2027-03-01",
            "end_date": "2027-03-20",
        }
        return _offer(**(base | changes))

    with _running(tmp_path) as running:
        service = _signed_in(running)
        for part in ("start_date", "end_date"):
            for value in DATE_FORMS:
                reply = service.record(attempt(**{part: value}))

                assert _problems(reply, now=now) == [_missing(part)], (part, value)
        assert service.rows() == []

        for part in ("start_date", "end_date"):
            _assert_recorded(service.record(attempt(**{part: "2027-03-10"})), now)
        assert len(service.rows()) == 2


def test_tcs_083_part_is_present_only_where_the_contract_names_one(service: Service) -> None:
    """TCS-083: the member is absent, neither null nor empty, on every other problem."""
    for confirmation in (False, ABSENT):
        reply = service.record(_offer(shop_agreement_confirmed=confirmation))
        assert _problems(reply) == [{"code": "AGREEMENT_NOT_CONFIRMED"}]

    for body in (
        json.dumps(_offer(attempt_id="3f2b8c1a-9d4e-4b7a-8c21")).encode(),
        json.dumps(_offer(items=None)).encode(),
        b'{"items": ',
    ):
        assert _problems(service.send(body)) == [{"code": "INVALID_REQUEST"}]

    reply = service.record(_offer(), token=None)
    assert _problems(reply, status=401) == [{"code": "UNAUTHORIZED"}]

    reply = service.record(_offer(shop="Another Shop", items="", shop_agreement_confirmed=False))
    assert _problems(reply) == [
        _missing("items"),
        {"code": "UNKNOWN_SHOP", "part": "shop"},
        {"code": "AGREEMENT_NOT_CONFIRMED"},
    ]
    assert service.rows() == []
