"""The injector container: the one composition root for services."""

from injector import Injector

from src.business_services.auth_service import AuthService
from src.business_services.base_business_service import BaseBusinessService
from src.business_services.offer_service import OfferService
from src.di.modules.business_services_module import BusinessServicesModule
from src.di.modules.infra_module import InfraModule
from src.di.modules.repository_module import RepositoryModule
from src.infra_services.base_infra_service import BaseInfraService
from src.infra_services.postgres_service import PostgresService

# Kept in step with the modules under src/di/modules.
_INFRA_SERVICE_TYPES: tuple[type[BaseInfraService], ...] = (PostgresService,)
_BUSINESS_SERVICE_TYPES: tuple[type[BaseBusinessService], ...] = (AuthService, OfferService)

_container: Injector | None = None


def configure_container() -> Injector:
    global _container
    _container = Injector([InfraModule(), RepositoryModule(), BusinessServicesModule()])
    return _container


def get_container() -> Injector:
    if _container is None:
        raise RuntimeError("The container is not configured")
    return _container


def reset_container() -> None:
    global _container
    _container = None


def provide_service[T](service_type: type[T]) -> T:
    return get_container().get(service_type)


async def initialize_all_services() -> None:
    """Infrastructure first, then business services."""
    for infra_type in _INFRA_SERVICE_TYPES:
        await provide_service(infra_type).initialize()
    for business_type in _BUSINESS_SERVICE_TYPES:
        await provide_service(business_type).initialize()


async def close_all_services() -> None:
    """Business services first, then infrastructure in reverse order."""
    for business_type in _BUSINESS_SERVICE_TYPES:
        await provide_service(business_type).close()
    for infra_type in reversed(_INFRA_SERVICE_TYPES):
        await provide_service(infra_type).close()
