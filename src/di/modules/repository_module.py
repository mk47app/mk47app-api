"""Bindings of the repositories."""

from injector import Module, provider, singleton

from src.database.postgres.repository.offer_repository import OfferRepository
from src.infra_services.postgres_service import PostgresService


class RepositoryModule(Module):
    @provider
    @singleton
    def provide_offer_repository(self, postgres_service: PostgresService) -> OfferRepository:
        return OfferRepository(session_factory=postgres_service.get_session_factory())
