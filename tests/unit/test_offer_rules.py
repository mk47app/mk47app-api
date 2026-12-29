"""The request rules and the refusals of an attempt (TSK-W2-02), without HTTP or a store.

The spec's acceptance tests ACT-02, ACT-03, ACT-04 and ACT-11, with the clock set by the test.
Every value here is a test value.
"""

import asyncio
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from pydantic import ValidationError

from src.business_services.offer_service import OfferService
from src.configs.settings import ServiceSettings
from src.database.postgres.repository.offer_repository import OfferRepository
from src.models.auth_models import AuthContext
from src.models.offer_models import OfferAttempt, OfferRecord
from src.models.reply_models import OutcomeReply, OutcomeType
from src.utils.clock import Clock

# 00:30 on 2 March in Asia/Kolkata, while it is still 1 March in UTC.
JUST_AFTER_MIDNIGHT = datetime(2027, 3, 1, 19, 0, 0, tzinfo=UTC)
# 23:30 on 1 March there.
JUST_BEFORE_MIDNIGHT = datetime(2027, 3, 1, 18, 0, 0, tzinfo=UTC)


class FixedClock(Clock):
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


class RecordingRepository(OfferRepository):
    def __init__(self) -> None:
        self.added: list[OfferRecord] = []

    async def add(self, offer: OfferRecord) -> None:
        self.added.append(offer)


@pytest.fixture(autouse=True)
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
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
    values = {
        "SHOP_NAME": " Straße Test Shop ",
        "SHOP_TIME_ZONE": "Asia/Kolkata",
        "JWT_PRIVATE_KEY_PATH": str(private),
        "JWT_PUBLIC_KEY_PATH": str(public),
        # Never connected to: the repository is replaced.
        "DATABASE_URL": "postgresql+asyncpg://127.0.0.1:5432/test",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    for name in ("OPERATOR_USERNAME", "OPERATOR_PASSWORD_HASH"):
        monkeypatch.delenv(name, raising=False)
    ServiceSettings.reset_instance()
    yield
    ServiceSettings.reset_instance()


def _body(**changes: Any) -> dict[str, Any]:
    return {
        "attempt_id": str(uuid.uuid4()),
        "keep_by": "2027-03-01T19:01:00Z",
        "shop": "Straße Test Shop",
        "items": "2 kg rice",
        "price_or_discount": "10% off",
        "conditions": "one per customer",
        "start_date": "2027-03-02",
        "end_date": "2027-03-09",
        "stock_statements": ["while_stock_lasts"],
        "shop_agreement_confirmed": True,
    } | changes


def _attempt(
    body: dict[str, Any], now: datetime = JUST_AFTER_MIDNIGHT
) -> tuple[OutcomeReply, list[OfferRecord]]:
    repository = RecordingRepository()
    service = OfferService(FixedClock(now), repository)
    attempt = OfferAttempt.model_validate(body)
    reply = asyncio.run(service.record(attempt, AuthContext(username="test-operator")))
    return reply, repository.added


def _refusals(body: dict[str, Any], now: datetime = JUST_AFTER_MIDNIGHT) -> list[dict[str, Any]]:
    reply, added = _attempt(body, now)
    assert reply.outcome is OutcomeType.REFUSED
    assert added == []
    return reply.model_dump(mode="json", exclude_none=True)["problems"]


def _missing(part: str) -> dict[str, str]:
    return {"code": "MISSING_PART", "part": part}


def test_act_01_a_complete_attempt_is_written_once_and_recorded() -> None:
    body = _body()

    reply, [offer] = _attempt(body)

    assert reply.wire() == {
        "outcome": "recorded",
        "problems": [],
        "server_time": "2027-03-01T19:00:00Z",
    }
    assert offer.attempt_id == uuid.UUID(body["attempt_id"])
    assert offer.recorded_by == "test-operator"
    assert offer.recorded_at == JUST_AFTER_MIDNIGHT


@pytest.mark.parametrize(
    ("part", "value"),
    [(part, value) for part in ("start_date", "end_date") for value in ("", "2027-02-30")]
    + [("start_date", "0000-01-01"), ("end_date", "2027-13-01")],
)
def test_act_02_a_date_that_is_not_real_is_a_missing_part(part: str, value: str) -> None:
    assert _refusals(_body(**{part: value})) == [_missing(part)]


@pytest.mark.parametrize("statements", [[], ["while_stock_lasts", "held_until_end_date"]])
def test_act_02_neither_or_both_stock_statements_is_a_missing_part(statements: list[str]) -> None:
    assert _refusals(_body(stock_statements=statements)) == [_missing("stock_statements")]


def test_act_02_every_absent_part_is_named() -> None:
    body = {name: _body()[name] for name in ("attempt_id", "keep_by")}
    parts = ("shop", "items", "price_or_discount", "conditions", "start_date", "end_date")

    assert _refusals(body) == [
        *[_missing(part) for part in (*parts, "stock_statements")],
        {"code": "AGREEMENT_NOT_CONFIRMED"},
    ]


def test_act_02_a_tab_or_a_line_break_is_stated_text() -> None:
    reply, [offer] = _attempt(_body(items="\t", conditions="\n"))

    assert reply.outcome is OutcomeType.RECORDED
    assert (offer.items, offer.conditions) == ("\t", "\n")


@pytest.mark.parametrize(
    "part",
    [
        "attempt_id",
        "keep_by",
        "shop",
        "items",
        "price_or_discount",
        "conditions",
        "start_date",
        "end_date",
        "stock_statements",
        "shop_agreement_confirmed",
    ],
)
@pytest.mark.parametrize("value", [None, 1, {}], ids=["null", "number", "object"])
def test_act_02_a_null_or_wrong_type_breaks_the_request_rules(part: str, value: object) -> None:
    with pytest.raises(ValidationError):
        OfferAttempt.model_validate(_body(**{part: value}))


@pytest.mark.parametrize(
    "changes",
    [
        {"attempt_id": "3f2b8c1a9d4e4b7a8c215e6f7a8b9c0d"},
        {"attempt_id": "{3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d}"},
        {"attempt_id": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d\n"},
        {"keep_by": "2027-03-01T19:01:00"},
        {"keep_by": "2027-03-01"},
        {"keep_by": "2027-02-30T19:01:00Z"},
        {"keep_by": "2027-03-01T19:01:00+05:99"},
        {"keep_by": "1803927660"},
        {"keep_by": "２０２７-03-01T19:01:00Z"},
        {"stock_statements": "while_stock_lasts"},
        {"stock_statements": ["while_stock_lasts", "while_stock_lasts"]},
        {"stock_statements": ["until_further_notice"]},
        {"shop_agreement_confirmed": "true"},
    ],
)
def test_act_02_a_value_outside_its_format_breaks_the_request_rules(
    changes: dict[str, Any],
) -> None:
    with pytest.raises(ValidationError):
        OfferAttempt.model_validate(_body(**changes))


@pytest.mark.parametrize("name", ["attempt_id", "keep_by"])
def test_act_02_an_attempt_without_its_id_or_its_keep_by_breaks_the_rules(name: str) -> None:
    body = _body()
    del body[name]

    with pytest.raises(ValidationError):
        OfferAttempt.model_validate(body)


def test_act_02_the_formats_the_contract_allows_are_read() -> None:
    body = _body(
        attempt_id="3F2B8C1A-9d4e-4b7a-8c21-5E6F7A8B9C0D",
        keep_by="2027-03-02t00:31:00.123456789+05:30",
        a_member_the_contract_does_not_name=1,
    )

    reply, [offer] = _attempt(body)

    assert reply.outcome is OutcomeType.RECORDED
    assert offer.attempt_id == uuid.UUID(body["attempt_id"])


@pytest.mark.parametrize("shop", ["Another Shop", "Straße TestShop", "Straße Test Shop\t"])
def test_act_03_another_name_is_an_unknown_shop(shop: str) -> None:
    assert _refusals(_body(shop=shop)) == [{"code": "UNKNOWN_SHOP", "part": "shop"}]


@pytest.mark.parametrize("shop", ["STRASSE TEST SHOP", "  straße test shop  "])
def test_act_03_the_known_name_in_other_case_with_end_spaces_is_accepted(shop: str) -> None:
    reply, [offer] = _attempt(_body(shop=shop))

    assert reply.outcome is OutcomeType.RECORDED
    assert offer.shop == shop


def test_act_04_an_end_date_before_the_start_date() -> None:
    body = _body(start_date="2027-03-09", end_date="2027-03-08")

    assert _refusals(body) == [{"code": "END_BEFORE_START", "part": "end_date"}]


def test_act_04_yesterday_where_the_shop_is_is_past() -> None:
    # 1 March is today in UTC and already yesterday at the shop.
    body = _body(start_date="2027-03-01", end_date="2027-03-01")

    assert _refusals(body) == [{"code": "END_DATE_PAST", "part": "end_date"}]
    reply, _ = _attempt(body, JUST_BEFORE_MIDNIGHT)
    assert reply.outcome is OutcomeType.RECORDED


def test_act_04_today_where_the_shop_is_is_accepted() -> None:
    reply, _ = _attempt(_body(start_date="2027-03-02", end_date="2027-03-02"))

    assert reply.outcome is OutcomeType.RECORDED


def test_act_04_both_date_refusals_come_together() -> None:
    body = _body(start_date="2027-03-05", end_date="2027-02-28")

    assert _refusals(body) == [
        {"code": "END_BEFORE_START", "part": "end_date"},
        {"code": "END_DATE_PAST", "part": "end_date"},
    ]


def test_act_04_a_past_end_date_is_refused_beside_a_start_date_that_is_not_real() -> None:
    body = _body(start_date="soon", end_date="2027-02-28")

    assert _refusals(body) == [
        _missing("start_date"),
        {"code": "END_DATE_PAST", "part": "end_date"},
    ]


@pytest.mark.parametrize("confirmation", [False, None], ids=["false", "absent"])
def test_act_11_without_the_confirmation_nothing_is_written(confirmation: bool | None) -> None:
    body = _body(shop_agreement_confirmed=confirmation)
    if confirmation is None:
        del body["shop_agreement_confirmed"]

    assert _refusals(body) == [{"code": "AGREEMENT_NOT_CONFIRMED"}]
