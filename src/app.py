"""The composition root: the FastAPI application with its logging and container."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from src.api.v1 import auth_routes, offer_routes
from src.api.v1.error_handlers import register_error_handlers, remove_default_422
from src.common.auth.auth_middleware import AuthMiddleware
from src.configs.settings import AppSettings, ServiceSettings
from src.di.dependency_container import (
    close_all_services,
    configure_container,
    initialize_all_services,
)
from src.logging.setup import get_logger, setup_logging
from src.utils.clock import Clock


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncGenerator[None]:
    configure_container()
    await initialize_all_services()
    try:
        yield
    finally:
        await close_all_services()


def _read_public_key(settings: ServiceSettings) -> bytes:
    return Path(settings.jwt_public_key_path).read_bytes()


def create_app() -> FastAPI:
    settings = AppSettings.get_instance()
    setup_logging(settings)
    # Refuses to start on an unusable setting.
    service_settings = ServiceSettings.get_instance()
    if not service_settings.operator_is_set_up:
        get_logger().warning(
            "No test operator is set up: OPERATOR_USERNAME and OPERATOR_PASSWORD_HASH are not set"
        )
    app = FastAPI(title=settings.service_name, lifespan=_lifespan)
    clock = Clock()
    app.add_middleware(
        AuthMiddleware,
        public_paths=frozenset({auth_routes.LOGIN_PATH}),
        public_key=_read_public_key(service_settings),
        # Set only when the hash is too; with neither, every token is refused (SDC-09).
        operator_username=service_settings.operator_username,
        clock=clock,
    )
    register_error_handlers(app, clock)
    app.include_router(auth_routes.router)
    app.include_router(offer_routes.router)
    remove_default_422(app)
    return app
