"""Reads and writes of the offers; the only code that handles their ORM rows."""

from uuid import UUID

from src.database.postgres.repository.base_repository import BasePostgresRepository
from src.database.postgres.schema.offer_schema import OfferSchema
from src.models.offer_models import OfferRecord


class OfferRepository(BasePostgresRepository):
    async def add(self, offer: OfferRecord) -> None:
        """Write the offer as one row, in one transaction."""
        async with self._session_factory() as session, session.begin():
            session.add(OfferSchema(**offer.model_dump()))

    async def find(self, attempt_id: UUID) -> OfferRecord | None:
        async with self._session_factory() as session:
            row = await session.get(OfferSchema, attempt_id)
            return None if row is None else OfferRecord.model_validate(row)
