"""Application settings, read once from the environment."""

import os
import zoneinfo
from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self

from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import make_url
from sqlalchemy.exc import ArgumentError

from src.common.auth.password_hash import parse_password_hash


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


def _key_bytes(path: str) -> bytes:
    """Read a key file. No message here holds the path or the content."""
    try:
        return Path(path).read_bytes()
    except (OSError, ValueError):
        raise ValueError("names no file that can be read") from None


def _private_key(path: str) -> rsa.RSAPrivateKey:
    content = _key_bytes(path)
    try:
        key = serialization.load_pem_private_key(content, password=None)
    except (ValueError, TypeError, UnsupportedAlgorithm):
        raise ValueError("does not hold an unencrypted PEM private key") from None
    if not isinstance(key, rsa.RSAPrivateKey):
        raise ValueError("does not hold an RSA private key")
    return key


def _public_key(path: str) -> rsa.RSAPublicKey:
    content = _key_bytes(path)
    try:
        key = serialization.load_pem_public_key(content)
    except (ValueError, UnsupportedAlgorithm):
        raise ValueError("does not hold a PEM public key") from None
    if not isinstance(key, rsa.RSAPublicKey):
        raise ValueError("does not hold an RSA public key")
    return key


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


class ServiceSettings(BaseModel):
    """The test shop, the test operator, the token keys and the database. None has a value in code.

    A refusal names the setting and never its value.
    """

    model_config = ConfigDict(
        frozen=True,
        extra="ignore",
        hide_input_in_errors=True,
        validate_by_name=True,
        validate_by_alias=True,
    )

    shop_name: str = Field(validation_alias="SHOP_NAME")
    shop_time_zone: str = Field(validation_alias="SHOP_TIME_ZONE")
    jwt_private_key_path: str = Field(validation_alias="JWT_PRIVATE_KEY_PATH")
    jwt_public_key_path: str = Field(validation_alias="JWT_PUBLIC_KEY_PATH")
    # Holds the database password.
    database_url: str = Field(validation_alias="DATABASE_URL", repr=False)
    # Both absent or blank means that no operator is set up yet (SDC-09).
    operator_username: str | None = Field(default=None, validation_alias="OPERATOR_USERNAME")
    operator_password_hash: str | None = Field(
        default=None, validation_alias="OPERATOR_PASSWORD_HASH", repr=False
    )

    _instance: ClassVar[Self | None] = None

    @property
    def operator_is_set_up(self) -> bool:
        return self.operator_username is not None and self.operator_password_hash is not None

    @field_validator("shop_name", "jwt_private_key_path", "jwt_public_key_path")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("is blank")
        return value

    @field_validator("database_url")
    @classmethod
    def _asyncpg_url(cls, value: str) -> str:
        try:
            driver = make_url(value).drivername
        except (ArgumentError, ValueError):
            driver = None
        if driver != "postgresql+asyncpg":
            raise ValueError("is not a postgresql+asyncpg URL")
        return value

    @field_validator("shop_time_zone")
    @classmethod
    def _iana_name(cls, value: str) -> str:
        # "localtime" is the host's own zone, which some systems list beside the IANA names.
        if value == "localtime" or value not in zoneinfo.available_timezones():
            raise ValueError("is not an IANA time zone name")
        return value

    @field_validator("jwt_private_key_path")
    @classmethod
    def _usable_private_key(cls, value: str) -> str:
        _private_key(value)
        return value

    @field_validator("jwt_public_key_path")
    @classmethod
    def _usable_public_key(cls, value: str) -> str:
        _public_key(value)
        return value

    @field_validator("operator_username", "operator_password_hash")
    @classmethod
    def _blank_is_absent(cls, value: str | None) -> str | None:
        return value if value and value.strip() else None

    @field_validator("operator_password_hash")
    @classmethod
    def _readable_hash(cls, value: str | None) -> str | None:
        if value is not None:
            parse_password_hash(value)
        return value

    @model_validator(mode="after")
    def _keys_match_and_operator_is_whole(self) -> Self:
        private = _private_key(self.jwt_private_key_path)
        public = _public_key(self.jwt_public_key_path)
        if private.public_key().public_numbers() != public.public_numbers():
            raise ValueError("JWT_PUBLIC_KEY_PATH does not match JWT_PRIVATE_KEY_PATH")
        if self.operator_username is None and self.operator_password_hash is not None:
            raise ValueError("OPERATOR_USERNAME is not set while OPERATOR_PASSWORD_HASH is")
        if self.operator_password_hash is None and self.operator_username is not None:
            raise ValueError("OPERATOR_PASSWORD_HASH is not set while OPERATOR_USERNAME is")
        return self

    @classmethod
    def get_instance(cls) -> Self:
        if cls._instance is None:
            cls._instance = cls.model_validate(dict(os.environ))
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        cls._instance = None
