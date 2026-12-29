"""Application settings, read once from the environment."""

import os
from enum import StrEnum
from typing import ClassVar, Self

from pydantic import BaseModel, ConfigDict, Field


class LogLevelType(StrEnum):
    TRACE = "TRACE"
    DEBUG = "DEBUG"
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogFormatType(StrEnum):
    TEXT = "text"
    JSON = "json"


class AppSettings(BaseModel):
    """Settings of the running service. No value here is a secret."""

    model_config = ConfigDict(
        frozen=True,
        extra="ignore",
        hide_input_in_errors=True,
        validate_by_name=True,
        validate_by_alias=True,
    )

    service_name: str = "mk47app-api"
    app_environment: str = Field(default="local", validation_alias="APP_ENVIRONMENT", min_length=1)
    app_log_level: LogLevelType = Field(default=LogLevelType.INFO, validation_alias="APP_LOG_LEVEL")
    log_format: LogFormatType = Field(default=LogFormatType.TEXT, validation_alias="LOG_FORMAT")
    app_host: str = Field(default="127.0.0.1", validation_alias="APP_HOST", min_length=1)
    app_port: int = Field(default=8000, validation_alias="APP_PORT", ge=1, le=65535)

    _instance: ClassVar[Self | None] = None

    @classmethod
    def get_instance(cls) -> Self:
        if cls._instance is None:
            cls._instance = cls.model_validate(dict(os.environ))
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        cls._instance = None
