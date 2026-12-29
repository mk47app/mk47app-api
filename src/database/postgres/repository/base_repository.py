"""Base class of the PostgreSQL repositories."""

from contextlib import AbstractAsyncContextManager
from typing import Protocol

from sqlalchemy.ext.asyncio import AsyncSession


class PostgresSessionFactory(Protocol):
    def __call__(self) -> AbstractAsyncContextManager[AsyncSession]: ...


class BasePostgresRepository:
    def __init__(self, session_factory: PostgresSessionFactory) -> None:
        self._session_factory = session_factory
