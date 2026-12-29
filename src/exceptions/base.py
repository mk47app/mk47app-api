"""The base of the service's own errors."""


class BaseAppException(Exception):
    """Raised by the service's own code. The message never holds a submitted value."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
