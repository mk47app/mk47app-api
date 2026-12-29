"""Bindings of the business services and what they are built from."""

from injector import Binder, Module, singleton

from src.business_services.auth_service import AuthService
from src.business_services.offer_service import OfferService
from src.utils.clock import Clock


class BusinessServicesModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(Clock, scope=singleton)
        binder.bind(AuthService, scope=singleton)
        binder.bind(OfferService, scope=singleton)
