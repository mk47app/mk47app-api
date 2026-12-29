"""Throwaway PostgreSQL databases for the tests (spec § decisions, SDC-08).

`TEST_DATABASE_URL` names a PostgreSQL 16 whose user may create and drop databases. Without it a
test that needs a database fails; it is never skipped.
"""

import asyncio
import os
import uuid
from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import URL, make_url, text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from src.database.postgres.schema.offer_schema import postgres_metadata

VARIABLE = "TEST_DATABASE_URL"


def server_url() -> str:
    value = os.environ.get(VARIABLE, "").strip()
    if not value:
        raise RuntimeError(f"{VARIABLE} is not set: the tests need a real PostgreSQL 16")
    return value


def _render(url: URL) -> str:
    return url.render_as_string(hide_password=False)


async def _on_server(statement: str) -> None:
    engine = create_async_engine(server_url(), isolation_level="AUTOCOMMIT", poolclass=NullPool)
    try:
        async with engine.connect() as connection:
            await connection.execute(text(statement))
    finally:
        await engine.dispose()


async def _build_schema(url: str) -> None:
    engine = create_async_engine(url, poolclass=NullPool)
    try:
        async with engine.begin() as connection:
            await connection.run_sync(postgres_metadata.create_all)
    finally:
        await engine.dispose()


@contextmanager
def throwaway_database(encoding: str = "UTF8", *, schema: bool = True) -> Generator[str]:
    """A new database, with the store's schema from the ORM metadata, dropped afterwards."""
    name = f"mk47app_test_{uuid.uuid4().hex}"
    # The C locale goes with every encoding, and template0 lets the encoding differ.
    asyncio.run(
        _on_server(
            f"CREATE DATABASE {name} TEMPLATE template0 ENCODING '{encoding}' "
            "LC_COLLATE 'C' LC_CTYPE 'C'"
        )
    )
    try:
        url = _render(make_url(server_url()).set(database=name))
        if schema:
            asyncio.run(_build_schema(url))
        yield url
    finally:
        asyncio.run(_on_server(f"DROP DATABASE {name} WITH (FORCE)"))
