"""Base class of the infrastructure services."""

from abc import ABC, abstractmethod

from src.logging.setup import get_logger


class BaseInfraService(ABC):
    """Owns a long-lived resource, such as a connection pool."""

    def __init__(self) -> None:
        self.logger = get_logger()

    @abstractmethod
    async def initialize(self) -> None:
        """Open the resource."""

    @abstractmethod
    async def close(self) -> None:
        """Release the resource."""

    @abstractmethod
    async def health_check(self) -> bool:
        """Probe what the resource depends on."""
