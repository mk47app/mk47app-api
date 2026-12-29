"""The composition root: the FastAPI application with its logging and container."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.configs.settings import AppSettings
from src.di.dependency_container import (
    close_all_services,
    configure_container,
    initialize_all_services,
)
from src.logging.setup import setup_logging


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncGenerator[None]:
    configure_container()
    await initialize_all_services()
    try:
        yield
    finally:
        await close_all_services()


def create_app() -> FastAPI:
    settings = AppSettings.get_instance()
    setup_logging(settings)
    return FastAPI(title=settings.service_name, lifespan=_lifespan)
