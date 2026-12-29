"""Base class of the business services."""

from src.logging.setup import get_logger


class BaseBusinessService:
    """A use case. It opens no resource; initialize and close only record the service's state."""

    def __init__(self) -> None:
        self.logger = get_logger()
        self._initialized = False

    async def initialize(self) -> None:
        self._initialized = True
        self.logger.debug("Business service initialized", component=type(self).__name__)

    async def close(self) -> None:
        self._initialized = False

    async def health_check(self) -> bool:
        return self._initialized
