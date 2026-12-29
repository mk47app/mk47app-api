"""Bindings of the infrastructure services."""

from injector import Binder, Module, singleton

from src.infra_services.postgres_service import PostgresService


class InfraModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(PostgresService, scope=singleton)
