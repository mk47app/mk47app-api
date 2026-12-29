"""Process entry: settings, logging, then Uvicorn."""

import uvicorn

from src.configs.settings import AppSettings, LogLevelType
from src.logging.setup import setup_logging

# Uvicorn's trace level writes request headers, which can hold a token, so it is never used.
_SERVER_LOG_LEVELS: dict[LogLevelType, str] = {
    LogLevelType.TRACE: "debug",
    LogLevelType.DEBUG: "debug",
    LogLevelType.INFO: "info",
    LogLevelType.SUCCESS: "info",
    LogLevelType.WARNING: "warning",
    LogLevelType.ERROR: "error",
    LogLevelType.CRITICAL: "critical",
}


def main() -> None:
    settings = AppSettings.get_instance()
    setup_logging(settings)
    uvicorn.run(
        "src.app:create_app",
        factory=True,
        host=settings.app_host,
        port=settings.app_port,
        http="h11",
        log_level=_SERVER_LOG_LEVELS[settings.app_log_level],
    )


if __name__ == "__main__":
    main()
