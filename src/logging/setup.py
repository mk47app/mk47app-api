"""Logging set-up: loguru for the service, the standard library for third parties.

Tracebacks are written without variable values (diagnose) and without the frames above the one that
caught the fault (backtrace), so that nothing the code held reaches a log line.
"""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Generator
from contextlib import contextmanager
from typing import TYPE_CHECKING

from loguru import logger

from src.configs.settings import AppSettings, LogFormatType

if TYPE_CHECKING:
    # Logger exists only in loguru's type stub; there is nothing to import at run time.
    from loguru import Logger, Message

_TEXT_FORMAT = (
    "{time:YYYY-MM-DDTHH:mm:ss.SSSZ} | {level} | {extra[correlation_id]} | "
    "{name}:{function}:{line} - {message} {extra}"
)


def get_logger() -> Logger:
    return logger


@contextmanager
def LoggingContext(correlation_id: str) -> Generator[None]:
    """Put the correlation id on every log line written inside the block."""
    with logger.contextualize(correlation_id=correlation_id):
        yield


def _write_json(message: Message) -> None:
    record = message.record
    line: dict[str, object] = {
        **record["extra"],
        "timestamp": record["time"].isoformat(),
        "level": record["level"].name,
        "message": record["message"],
    }
    # With the format "{message}", what follows the message is the traceback loguru rendered.
    traceback_text = str(message)[len(record["message"]) :].strip()
    if traceback_text:
        line["exception"] = traceback_text
    sys.stderr.write(json.dumps(line, default=str) + "\n")


def setup_logging(settings: AppSettings) -> None:
    level = settings.app_log_level.value
    logger.remove()
    logger.configure(
        extra={
            "service": settings.service_name,
            "environment": settings.app_environment,
            "correlation_id": "-",
        }
    )
    if settings.log_format is LogFormatType.JSON:
        logger.add(_write_json, level=level, format="{message}", backtrace=False, diagnose=False)
    else:
        logger.add(sys.stderr, level=level, format=_TEXT_FORMAT, backtrace=False, diagnose=False)

    root = logging.getLogger()
    root.setLevel(logger.level(level).no)
    root.handlers.clear()
