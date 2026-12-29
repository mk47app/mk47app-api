"""Service set-up (TSK-W1-01): settings, logging, container, application and ignored files."""

import asyncio
import json
import logging
import subprocess
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import uvicorn
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from injector import singleton
from pydantic import ValidationError

from src import main as main_module
from src.app import create_app
from src.business_services.base_business_service import BaseBusinessService
from src.configs.settings import AppSettings, LogFormatType, LogLevelType, ServiceSettings
from src.di import dependency_container
from src.exceptions.base import BaseAppException
from src.infra_services.base_infra_service import BaseInfraService
from src.logging.setup import LoggingContext, get_logger, setup_logging

REPO_ROOT = Path(__file__).resolve().parents[2]
SETTING_NAMES = ("APP_ENVIRONMENT", "APP_LOG_LEVEL", "LOG_FORMAT", "APP_HOST", "APP_PORT")


@pytest.fixture(autouse=True)
def clean_state(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in SETTING_NAMES:
        monkeypatch.delenv(name, raising=False)
    AppSettings.reset_instance()
    dependency_container.reset_container()
    yield
    get_logger().remove()
    AppSettings.reset_instance()
    dependency_container.reset_container()


def _raise_fault() -> None:
    raise RuntimeError("unexpected fault")


def _fail_while_holding(shop_value: str, secret_value: str) -> None:
    held = {"shop": shop_value, "secret": secret_value}
    _raise_fault() if held else print(shop_value, secret_value, held)


def _log_the_fault(shop_value: str, secret_value: str) -> None:
    try:
        _fail_while_holding(shop_value, secret_value)
    except RuntimeError:
        get_logger().exception("Unexpected fault")


@pytest.mark.parametrize("log_format", list(LogFormatType))
def test_tcs_081_logged_traceback_holds_no_values_of_the_failing_code(
    log_format: LogFormatType, capsys: pytest.CaptureFixture[str]
) -> None:
    """TCS-081: at the most detailed level, a logged traceback shows no value the code held."""
    setup_logging(AppSettings(app_log_level=LogLevelType.TRACE, log_format=log_format))
    # Built at run time, so that no source line in the traceback can spell them out.
    shop_value = uuid.uuid4().hex
    secret_value = uuid.uuid4().hex

    _log_the_fault(shop_value, secret_value)

    output = capsys.readouterr().err
    assert "Traceback" in output
    assert "unexpected fault" in output
    assert shop_value not in output
    assert secret_value not in output


def test_traceback_is_not_extended_beyond_the_catching_frame(
    capsys: pytest.CaptureFixture[str],
) -> None:
    setup_logging(AppSettings())

    _log_the_fault("a", "b")

    output = capsys.readouterr().err
    assert "in _log_the_fault" in output
    assert "test_traceback_is_not_extended" not in output


def test_json_log_line_has_the_required_fields(capsys: pytest.CaptureFixture[str]) -> None:
    setup_logging(AppSettings(app_environment="ci", log_format=LogFormatType.JSON))

    with LoggingContext("request-1"):
        get_logger().info("Thing happened", thing_id="t-1")
    get_logger().debug("Below the level")

    lines = capsys.readouterr().err.splitlines()
    assert len(lines) == 1
    record: dict[str, Any] = json.loads(lines[0])
    assert record["service"] == "mk47app-api"
    assert record["environment"] == "ci"
    assert record["correlation_id"] == "request-1"
    assert record["level"] == "INFO"
    assert record["message"] == "Thing happened"
    assert record["thing_id"] == "t-1"
    assert record["timestamp"]


def test_stdlib_root_takes_the_app_level_and_keeps_no_handler() -> None:
    logging.getLogger().addHandler(logging.StreamHandler())

    setup_logging(AppSettings(app_log_level=LogLevelType.WARNING))

    assert logging.getLogger().level == logging.WARNING
    assert logging.getLogger().handlers == []


def test_settings_come_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("LOG_FORMAT", "json")
    monkeypatch.setenv("APP_PORT", "9001")

    settings = AppSettings.get_instance()

    assert settings.app_log_level is LogLevelType.DEBUG
    assert settings.log_format is LogFormatType.JSON
    assert settings.app_port == 9001
    assert settings.app_host == "127.0.0.1"
    assert AppSettings.get_instance() is settings


def test_an_unusable_setting_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_FORMAT", "yaml")

    with pytest.raises(ValidationError):
        AppSettings.get_instance()


def test_the_container_is_refused_before_it_is_configured() -> None:
    with pytest.raises(RuntimeError):
        dependency_container.get_container()


@pytest.fixture
def service_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Valid test values for the settings the application needs to start (TSK-W1-02)."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_path = tmp_path / "private.pem"
    private_path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    public_path = tmp_path / "public.pem"
    public_path.write_bytes(
        key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )
    monkeypatch.setenv("SHOP_NAME", "Test Shop")
    monkeypatch.setenv("SHOP_TIME_ZONE", "Europe/London")
    monkeypatch.setenv("JWT_PRIVATE_KEY_PATH", str(private_path))
    monkeypatch.setenv("JWT_PUBLIC_KEY_PATH", str(public_path))
    # Never connected to: the lifespan test replaces the infrastructure services.
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://127.0.0.1:5432/test")
    ServiceSettings.reset_instance()
    yield
    ServiceSettings.reset_instance()


@pytest.mark.usefixtures("service_settings")
def test_the_application_starts_and_stops_its_services_in_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[str] = []

    class RecordingInfraService(BaseInfraService):
        async def initialize(self) -> None:
            events.append("infra initialize")

        async def close(self) -> None:
            events.append("infra close")

        async def health_check(self) -> bool:
            return True

    class RecordingBusinessService(BaseBusinessService):
        async def initialize(self) -> None:
            events.append("business initialize")

        async def close(self) -> None:
            events.append("business close")

    singleton(RecordingInfraService)
    singleton(RecordingBusinessService)
    monkeypatch.setattr(dependency_container, "_INFRA_SERVICE_TYPES", (RecordingInfraService,))
    monkeypatch.setattr(
        dependency_container, "_BUSINESS_SERVICE_TYPES", (RecordingBusinessService,)
    )
    app = create_app()

    async def run_lifespan() -> None:
        async with app.router.lifespan_context(app):
            events.append("serving")

    asyncio.run(run_lifespan())

    assert events == [
        "infra initialize",
        "business initialize",
        "serving",
        "business close",
        "infra close",
    ]


def test_a_business_service_is_healthy_only_between_initialize_and_close() -> None:
    service = BaseBusinessService()

    async def run() -> list[bool]:
        before = await service.health_check()
        await service.initialize()
        during = await service.health_check()
        await service.close()
        return [before, during, await service.health_check()]

    assert asyncio.run(run()) == [False, True, False]


def test_an_application_error_carries_its_message() -> None:
    assert str(BaseAppException("broken")) == "broken"


@pytest.mark.parametrize(
    ("level", "server_level"),
    [(LogLevelType.TRACE, "debug"), (LogLevelType.SUCCESS, "info"), (LogLevelType.ERROR, "error")],
)
def test_main_serves_the_application_factory_over_h11(
    level: LogLevelType, server_level: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[tuple[str, dict[str, Any]]] = []

    def fake_run(app: str, **options: Any) -> None:
        calls.append((app, options))

    monkeypatch.setattr(uvicorn, "run", fake_run)
    monkeypatch.setenv("APP_LOG_LEVEL", level.value)

    main_module.main()

    assert calls == [
        (
            "src.app:create_app",
            {
                "factory": True,
                "host": "127.0.0.1",
                "port": 8000,
                "http": "h11",
                "log_level": server_level,
            },
        )
    ]


@pytest.mark.parametrize(
    ("path", "ignored"),
    [(".env", True), (".env.local", True), ("private.pem", True), ("keys/jwt.key", True)]
    + [(".env.example", False), ("poetry.lock", False)],
)
def test_git_ignores_env_and_key_files(path: str, ignored: bool) -> None:
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "--quiet", path], cwd=REPO_ROOT, check=False
    )

    assert (result.returncode == 0) is ignored
