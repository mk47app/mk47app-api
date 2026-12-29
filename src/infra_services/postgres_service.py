"""The PostgreSQL connection pool and its sessions."""

from injector import inject
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.configs.settings import ServiceSettings
from src.infra_services.base_infra_service import BaseInfraService


class PostgresService(BaseInfraService):
    @inject
    def __init__(self) -> None:
        super().__init__()
        settings = ServiceSettings.get_instance()
        # Connects only when first used. Parameters are hidden so that no error or log line
        # holds a submitted value.
        self._engine = create_async_engine(settings.database_url, hide_parameters=True)
        self._session_factory = async_sessionmaker(self._engine, expire_on_commit=False)

    def get_session_factory(self) -> async_sessionmaker[AsyncSession]:
        return self._session_factory

    async def initialize(self) -> None:
        """Refuse a database that cannot keep every text exactly (spec § data)."""
        try:
            async with self._engine.connect() as connection:
                encoding = await connection.scalar(text("SHOW server_encoding"))
            if encoding != "UTF8":
                raise RuntimeError("The database named by DATABASE_URL is not encoded as UTF8")
        except BaseException:
            await self._engine.dispose()
            raise

    async def close(self) -> None:
        await self._engine.dispose()

    async def health_check(self) -> bool:
        async with self._engine.connect() as connection:
            return await connection.scalar(text("SELECT 1")) == 1
