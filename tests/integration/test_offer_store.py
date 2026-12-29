"""The offer store against a real PostgreSQL 16 (TSK-W2-01).

Rows are written and read with plain SQL, so the store is judged apart from the code that maps it.
Every value here is a test value. Keys and passwords are made at run time.
"""

import asyncio
import os
import re
import socket
import subprocess
import sys
import uuid
from collections.abc import Awaitable, Callable, Iterator
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from sqlalchemy import RowMapping, make_url, text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine
from sqlalchemy.pool import NullPool

from src.configs.settings import ServiceSettings
from src.database.postgres.repository.offer_repository import OfferRepository
from src.di import dependency_container
from src.models.offer_models import OfferRecord, StockStatementType
from tests._helpers.database import throwaway_database

REPO_ROOT = Path(__file__).resolve().parents[2]
COLUMNS = (
    "attempt_id",
    "shop",
    "items",
    "price_or_discount",
    "conditions",
    "start_date",
    "end_date",
    "stock_statement",
    "shop_agreement_confirmed",
    "recorded_by",
    "recorded_at",
)
TEXT_COLUMNS = ("shop", "items", "price_or_discount", "conditions", "recorded_by")
INSERT = text(
    f"INSERT INTO offers ({', '.join(COLUMNS)}) "
    f"VALUES ({', '.join(f':{column}' for column in COLUMNS)})"
)
SELECT_ALL = text("SELECT * FROM offers")
SET_LIMIT = text(
    "SELECT set_config('offers.keep_by_limit', "
    "(clock_timestamp() + make_interval(secs => :seconds))::text, true)"
)


def _row(**changes: Any) -> dict[str, Any]:
    return {
        "attempt_id": uuid.uuid4(),
        "shop": "Test Shop",
        "items": "2 kg rice",
        "price_or_discount": "10% off",
        "conditions": "one per customer",
        "start_date": date(2027, 1, 5),
        "end_date": date(2027, 1, 12),
        "stock_statement": "while_stock_lasts",
        "shop_agreement_confirmed": True,
        "recorded_by": "test-operator",
        "recorded_at": datetime(2027, 1, 4, 10, 0, 38, 123456, tzinfo=UTC),
    } | changes


@pytest.fixture
def database() -> Iterator[str]:
    with throwaway_database() as url:
        yield url


def _run[T](url: str, work: Callable[[AsyncEngine], Awaitable[T]]) -> T:
    async def run() -> T:
        engine = create_async_engine(url, poolclass=NullPool)
        try:
            return await work(engine)
        finally:
            await engine.dispose()

    return asyncio.run(run())


async def _insert(engine: AsyncEngine, row: dict[str, Any]) -> None:
    async with engine.begin() as connection:
        await connection.execute(INSERT, row)


async def _rows(engine: AsyncEngine) -> list[RowMapping]:
    async with engine.connect() as connection:
        return list((await connection.execute(SELECT_ALL)).mappings())


async def _query(connection: AsyncConnection, statement: str) -> list[tuple[Any, ...]]:
    return [tuple(row) for row in (await connection.execute(text(statement))).all()]


def test_tcs_075_a_row_is_kept_exactly_in_the_table_the_spec_describes(database: str) -> None:
    """TCS-075: non-English, spaced, multi-line and very long parts, and the store's definition."""
    long = "é" * 500_000 + "米" * 500_000
    row = _row(
        shop="  दुकान Test Shop  ",
        items=f"\n米 2 kg \U0001f35a\r\n\tbasmati {long}\n",
        price_or_discount=f"  ₹10 छूट  {long}",
        conditions=f"una por cliente\n\n{long}  ",
        recorded_by=" test-operator ",
    )

    async def work(engine: AsyncEngine) -> None:
        await _insert(engine, row)
        assert [dict(kept) for kept in await _rows(engine)] == [row]
        async with engine.connect() as connection:
            columns = await _query(
                connection,
                "SELECT column_name, data_type, is_nullable, character_maximum_length "
                "FROM information_schema.columns WHERE table_name = 'offers'",
            )
            indexes = await _query(
                connection,
                "SELECT i.indisprimary, a.attname FROM pg_index i JOIN pg_attribute a "
                "ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) "
                "WHERE i.indrelid = 'offers'::regclass",
            )
            checks = await _query(
                connection,
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conrelid = 'offers'::regclass AND contype = 'c'",
            )
            triggers = await _query(
                connection,
                "SELECT tgname, tgdeferrable, tginitdeferred FROM pg_trigger "
                "WHERE tgrelid = 'offers'::regclass AND NOT tgisinternal",
            )
        types = dict.fromkeys(TEXT_COLUMNS, "text") | {
            "attempt_id": "uuid",
            "start_date": "date",
            "end_date": "date",
            "stock_statement": "character varying",
            "shop_agreement_confirmed": "boolean",
            "recorded_at": "timestamp with time zone",
        }
        assert {name: kind for name, kind, _, _ in columns} == types
        assert {nullable for _, _, nullable, _ in columns} == {"NO"}
        assert {length for _, _, _, length in columns} == {None}
        assert indexes == [(True, "attempt_id")]
        assert len(checks) == 2
        words = {word for (check,) in checks for word in re.findall(r"\w+", check)}
        assert not words & set(TEXT_COLUMNS)
        assert triggers == [("offers_keep_by", True, True)]

    _run(database, work)


def test_tcs_076_the_store_refuses_every_row_it_must_not_hold(database: str) -> None:
    """TCS-076: each column null, no confirmation, another statement, a repeated attempt_id."""
    kept = _row()
    refused = [_row(**{column: None}) for column in COLUMNS]
    refused += [
        _row(shop_agreement_confirmed=False),
        _row(stock_statement="until_further_notice"),
        _row(stock_statement=""),
        _row(attempt_id=kept["attempt_id"], items="another"),
    ]

    async def work(engine: AsyncEngine) -> None:
        await _insert(engine, kept)
        for row in refused:
            with pytest.raises(IntegrityError):
                await _insert(engine, row)
        assert [dict(row) for row in await _rows(engine)] == [kept]
        # The other contract statement is one the store holds.
        await _insert(engine, _row(stock_statement="held_until_end_date"))

    _run(database, work)


def test_tcs_077_a_commit_past_its_keep_by_limit_keeps_nothing(database: str) -> None:
    """TCS-077: the trigger judges at commit, not at the insert."""
    late, in_time = _row(), _row()

    async def work(engine: AsyncEngine) -> None:
        async with engine.connect() as connection:
            await connection.execute(SET_LIMIT, {"seconds": -1.0})
            await connection.execute(INSERT, late)
            with pytest.raises(DBAPIError) as caught:
                await connection.commit()
        assert getattr(caught.value.orig, "sqlstate", None) == "MK001"
        assert await _rows(engine) == []

        async with engine.connect() as connection:
            await connection.execute(SET_LIMIT, {"seconds": 60.0})
            await connection.execute(INSERT, in_time)
            await connection.commit()
            # The limit is for its own transaction only: the next one on the connection has none.
            await connection.execute(INSERT, late)
            await connection.commit()
        assert {row["attempt_id"] for row in await _rows(engine)} == {
            in_time["attempt_id"],
            late["attempt_id"],
        }

    _run(database, work)


def test_tcs_077_the_limit_is_judged_when_the_commit_happens(database: str) -> None:
    """TCS-077: a limit ahead at the insert and passed by the commit keeps nothing."""

    async def work(engine: AsyncEngine) -> None:
        async with engine.connect() as connection:
            await connection.execute(SET_LIMIT, {"seconds": 0.5})
            await connection.execute(INSERT, _row())
            await asyncio.sleep(0.7)
            with pytest.raises(DBAPIError) as caught:
                await connection.commit()
        assert getattr(caught.value.orig, "sqlstate", None) == "MK001"
        assert await _rows(engine) == []

    _run(database, work)


def _key_files(directory: Path) -> dict[str, str]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private, public = directory / "private.pem", directory / "public.pem"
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
    return {"JWT_PRIVATE_KEY_PATH": str(private), "JWT_PUBLIC_KEY_PATH": str(public)}


def _free_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


@pytest.mark.parametrize("encoding", ["SQL_ASCII", "LATIN1"])
def test_tcs_043_the_service_refuses_to_start_on_a_database_that_is_not_utf8(
    encoding: str, tmp_path: Path
) -> None:
    """TCS-043: the process stops with an error, and the store stays empty."""
    with throwaway_database(encoding) as url:
        environment = (
            {name: value for name, value in os.environ.items() if not name.startswith("APP_")}
            | {"SHOP_NAME": "Test Shop", "SHOP_TIME_ZONE": "Asia/Kolkata", "DATABASE_URL": url}
            | {"APP_PORT": str(_free_port()), "OPERATOR_USERNAME": "", "LOG_FORMAT": "text"}
            | {"OPERATOR_PASSWORD_HASH": ""}
            | _key_files(tmp_path)
        )
        # A service that starts keeps running, and this times out.
        result = subprocess.run(
            [sys.executable, "-m", "src.main"],
            cwd=REPO_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

        assert result.returncode != 0
        assert "UTF8" in result.stderr
        password = make_url(url).password
        assert password
        for output in (result.stdout, result.stderr):
            assert url not in output
            assert str(password) not in output
        assert _run(url, _rows) == []


@pytest.fixture
def service_environment(
    database: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[str]:
    values = {"SHOP_NAME": "Test Shop", "SHOP_TIME_ZONE": "Asia/Kolkata", "DATABASE_URL": database}
    for name, value in (values | _key_files(tmp_path)).items():
        monkeypatch.setenv(name, value)
    for name in ("OPERATOR_USERNAME", "OPERATOR_PASSWORD_HASH"):
        monkeypatch.delenv(name, raising=False)
    ServiceSettings.reset_instance()
    dependency_container.reset_container()
    yield database
    ServiceSettings.reset_instance()
    dependency_container.reset_container()


def _record() -> OfferRecord:
    return OfferRecord(
        attempt_id=uuid.uuid4(),
        shop="  Test Shop ",
        items="2 kg rice\nand dal",
        price_or_discount="10% off",
        conditions="one per customer",
        start_date=date(2027, 1, 5),
        end_date=date(2027, 1, 12),
        stock_statement=StockStatementType.HELD_UNTIL_END_DATE,
        shop_agreement_confirmed=True,
        recorded_by="test-operator",
        recorded_at=datetime(2027, 1, 4, 10, 0, 38, 123456, tzinfo=UTC),
    )


def test_the_repository_from_the_container_writes_one_row_and_reads_it_back(
    service_environment: str,
) -> None:
    """Spec § data: the offer the service keeps is the offer it reads back."""
    offer = _record()

    async def run() -> tuple[OfferRecord | None, OfferRecord | None]:
        dependency_container.configure_container()
        await dependency_container.initialize_all_services()
        try:
            repository = dependency_container.provide_service(OfferRepository)
            assert await repository.find(offer.attempt_id) is None
            await repository.add(offer)
            return await repository.find(offer.attempt_id), await repository.find(uuid.uuid4())
        finally:
            await dependency_container.close_all_services()

    assert asyncio.run(run()) == (offer, None)
    [row] = _run(service_environment, _rows)
    assert row["stock_statement"] == "held_until_end_date"


def test_a_refused_write_shows_no_submitted_value(service_environment: str) -> None:
    """Spec § behaviour BEH-11: an error of the store carries none of the offer's parts."""
    offer = _record().model_copy(update={"items": f"secret-{uuid.uuid4().hex}"})

    async def run() -> str:
        dependency_container.configure_container()
        await dependency_container.initialize_all_services()
        try:
            repository = dependency_container.provide_service(OfferRepository)
            await repository.add(offer)
            with pytest.raises(IntegrityError) as caught:
                await repository.add(offer)
            return str(caught.value)
        finally:
            await dependency_container.close_all_services()

    message = asyncio.run(run())

    assert "offers_pkey" in message
    assert "parameters hidden" in message
    assert "INSERT INTO offers" in message
    assert offer.items not in message
