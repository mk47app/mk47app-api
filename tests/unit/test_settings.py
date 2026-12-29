"""Settings, start-up refusals and the password hash script (TSK-W1-02).

Every value here is a test value. Keys and passwords are made at run time.
"""

import subprocess
import sys
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa

from src.app import create_app
from src.common.auth.password_hash import hash_password, verify_password
from src.configs.settings import AppSettings, ServiceSettings
from src.logging.setup import get_logger

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "make_password_hash.py"
OPERATOR_NAMES = ("OPERATOR_USERNAME", "OPERATOR_PASSWORD_HASH")
SETTING_NAMES = (
    "APP_ENVIRONMENT",
    "APP_LOG_LEVEL",
    "LOG_FORMAT",
    "APP_HOST",
    "APP_PORT",
    "SHOP_NAME",
    "SHOP_TIME_ZONE",
    "JWT_PRIVATE_KEY_PATH",
    "JWT_PUBLIC_KEY_PATH",
    "DATABASE_URL",
    *OPERATOR_NAMES,
)


def _private_pem(key: rsa.RSAPrivateKey | ec.EllipticCurvePrivateKey) -> bytes:
    return key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )


def _public_pem(key: rsa.RSAPrivateKey | ec.EllipticCurvePrivateKey) -> bytes:
    return key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )


def _write(path: Path, content: bytes) -> str:
    path.write_bytes(content)
    return str(path)


def _new_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture(autouse=True)
def clean_state(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in SETTING_NAMES:
        monkeypatch.delenv(name, raising=False)
    AppSettings.reset_instance()
    ServiceSettings.reset_instance()
    yield
    get_logger().remove()
    AppSettings.reset_instance()
    ServiceSettings.reset_instance()


@pytest.fixture
def valid_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    key = _new_key()
    values = {
        "SHOP_NAME": "Test Shop",
        "SHOP_TIME_ZONE": "Asia/Kolkata",
        "JWT_PRIVATE_KEY_PATH": _write(tmp_path / "private.pem", _private_pem(key)),
        "JWT_PUBLIC_KEY_PATH": _write(tmp_path / "public.pem", _public_pem(key)),
        "OPERATOR_USERNAME": "test-operator",
        "OPERATOR_PASSWORD_HASH": hash_password(uuid.uuid4().hex),
        # Building the application connects to no database.
        "DATABASE_URL": f"postgresql+asyncpg://test:{uuid.uuid4().hex}@127.0.0.1:5432/test",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    return values


def _start() -> None:
    AppSettings.reset_instance()
    ServiceSettings.reset_instance()
    create_app()


def _refusal() -> str:
    with pytest.raises(ValueError) as caught:
        _start()
    return str(caught.value)


def _set(monkeypatch: pytest.MonkeyPatch, name: str, value: str | None) -> None:
    if value is None:
        monkeypatch.delenv(name, raising=False)
    else:
        monkeypatch.setenv(name, value)


def test_the_service_starts_with_valid_settings(valid_env: dict[str, str]) -> None:
    _start()

    assert ServiceSettings.get_instance().shop_name == valid_env["SHOP_NAME"]
    assert ServiceSettings.get_instance().operator_is_set_up


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("SHOP_NAME", None),
        ("SHOP_NAME", ""),
        ("SHOP_NAME", "   "),
        ("SHOP_TIME_ZONE", None),
        ("SHOP_TIME_ZONE", ""),
        ("SHOP_TIME_ZONE", "   "),
        ("SHOP_TIME_ZONE", "Nowhere/Unmade-Zone"),
        ("SHOP_TIME_ZONE", "+05:30"),
        ("SHOP_TIME_ZONE", "localtime"),
    ],
)
def test_tcs_066_an_unusable_shop_setting_is_refused(
    name: str,
    value: str | None,
    valid_env: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """TCS-066: the shop's name or time zone is absent, blank or not an IANA name."""
    _set(monkeypatch, name, value)

    message = _refusal()

    assert name in message
    if value and value.strip():
        assert value not in message


@pytest.mark.parametrize("name", ["JWT_PRIVATE_KEY_PATH", "JWT_PUBLIC_KEY_PATH"])
@pytest.mark.parametrize(
    "problem", ["absent", "blank", "no file", "unreadable", "a directory", "not a key", "not RSA"]
)
def test_tcs_067_an_unusable_key_is_refused(
    name: str,
    problem: str,
    valid_env: dict[str, str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """TCS-067: a key path or its content cannot be used."""
    content = f"not-a-key-{uuid.uuid4().hex}".encode()
    elliptic = ec.generate_private_key(ec.SECP256R1())
    value: str | None
    match problem:
        case "absent":
            value = None
        case "blank":
            value = "   "
        case "no file":
            value = str(tmp_path / f"missing-{uuid.uuid4().hex}.pem")
        case "unreadable":
            value = _write(tmp_path / "unreadable.pem", Path(valid_env[name]).read_bytes())
            Path(value).chmod(0)
        case "a directory":
            value = str(tmp_path)
        case "not a key":
            value = _write(tmp_path / "junk.pem", content)
        case _:
            pem = _private_pem if name == "JWT_PRIVATE_KEY_PATH" else _public_pem
            value = _write(tmp_path / "elliptic.pem", pem(elliptic))
    _set(monkeypatch, name, value)

    message = _refusal()

    assert name in message
    assert content.decode() not in message
    assert "-----BEGIN" not in message
    if value and value.strip():
        assert value not in message


def test_tcs_067_an_encrypted_private_key_is_refused(
    valid_env: dict[str, str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-067: a private key that needs a password is not usable."""
    encrypted = _new_key().private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.BestAvailableEncryption(uuid.uuid4().hex.encode()),
    )
    value = _write(tmp_path / "encrypted.pem", encrypted)
    monkeypatch.setenv("JWT_PRIVATE_KEY_PATH", value)

    message = _refusal()

    assert "JWT_PRIVATE_KEY_PATH" in message
    assert value not in message


def test_tcs_067_a_public_key_of_another_pair_is_refused(
    valid_env: dict[str, str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-067: the public key does not match the private key."""
    value = _write(tmp_path / "other.pem", _public_pem(_new_key()))
    monkeypatch.setenv("JWT_PUBLIC_KEY_PATH", value)

    message = _refusal()

    assert "JWT_PUBLIC_KEY_PATH" in message
    assert value not in message
    assert "-----BEGIN" not in message


@pytest.mark.parametrize("value", [None, "", "   "], ids=["absent", "empty", "spaces"])
def test_tcs_074_a_missing_or_blank_database_url_is_refused(
    value: str | None, valid_env: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-074: the database URL is absent or blank."""
    _set(monkeypatch, "DATABASE_URL", value)

    message = _refusal()

    assert "DATABASE_URL" in message
    assert valid_env["DATABASE_URL"] not in message


@pytest.mark.parametrize(
    "template",
    [
        "not a url {secret}",
        "postgresql://test:{secret}@127.0.0.1:5432/test",
        "sqlite+aiosqlite:///{secret}",
        "postgresql+asyncpg://test:{secret}@127.0.0.1:port/test",
    ],
    ids=["not a URL", "another driver", "another store", "bad port"],
)
def test_an_unusable_database_url_is_refused(
    template: str, valid_env: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Spec § acceptance-tests ACT-13: an unusable value is refused, naming only the setting."""
    secret = uuid.uuid4().hex
    monkeypatch.setenv("DATABASE_URL", template.format(secret=secret))

    message = _refusal()

    assert "DATABASE_URL" in message
    assert secret not in message


@pytest.mark.parametrize(
    ("supplied", "other"),
    [OPERATOR_NAMES, OPERATOR_NAMES[::-1]],
)
@pytest.mark.parametrize("empty", [None, "   "])
def test_tcs_068_only_one_operator_value_is_refused(
    supplied: str,
    other: str,
    empty: str | None,
    valid_env: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """TCS-068: only the operator username, or only the password hash, is supplied."""
    _set(monkeypatch, other, empty)

    message = _refusal()

    assert other in message
    assert valid_env[supplied] not in message


@pytest.mark.parametrize(
    "value",
    [
        "plain-text-password",
        "scrypt:only-two-parts",
        "bcrypt:AAAAAAAAAAAAAAAAAAAAAA==:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=",
        "scrypt:not base64!:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=",
        "scrypt:AAAA:AAAA",
        "scrypt::",
    ],
)
def test_tcs_068_a_hash_that_cannot_be_read_is_refused(
    value: str, valid_env: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-068: the password hash cannot be read."""
    monkeypatch.setenv("OPERATOR_PASSWORD_HASH", value)

    message = _refusal()

    assert "OPERATOR_PASSWORD_HASH" in message
    assert value not in message


@pytest.mark.parametrize(
    ("username", "password_hash"),
    [(None, None), ("", "   "), (None, ""), ("   ", None)],
)
def test_tcs_079_no_operator_starts_with_one_warning(
    username: str | None,
    password_hash: str | None,
    valid_env: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """TCS-079: both operator values absent or blank."""
    _set(monkeypatch, "OPERATOR_USERNAME", username)
    _set(monkeypatch, "OPERATOR_PASSWORD_HASH", password_hash)
    capsys.readouterr()

    _start()

    lines = capsys.readouterr().err.splitlines()
    warnings = [line for line in lines if "WARNING" in line]
    assert len(warnings) == 1
    assert all(name in warnings[0] for name in OPERATOR_NAMES)
    for value in valid_env.values():
        assert value not in warnings[0]
    assert not ServiceSettings.get_instance().operator_is_set_up


def _run_script(stdin: str, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *arguments],
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )


@pytest.mark.parametrize("stdin", ["", "another-test-password\n"])
@pytest.mark.parametrize("option", [(), ("--password",)])
def test_tcs_071_the_script_takes_no_password_argument(stdin: str, option: tuple[str, ...]) -> None:
    """TCS-071: a password given as an argument is neither hashed nor printed."""
    password = uuid.uuid4().hex

    result = _run_script(stdin, *option, password)

    assert result.returncode != 0
    assert result.stdout == ""
    assert password not in result.stderr


def test_tcs_071_the_script_refuses_an_empty_password() -> None:
    """TCS-071: with nothing on standard input there is no hash."""
    result = _run_script("\n")

    assert result.returncode != 0
    assert result.stdout == ""


def test_tcs_080_hashes_from_the_script_are_salted_and_start_the_service(
    valid_env: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """TCS-080: two hashes of one password differ, hide it, and are accepted at start."""
    password = f"test password {uuid.uuid4().hex} é"

    results = [_run_script(f"{password}\n") for _ in range(2)]

    assert [result.returncode for result in results] == [0, 0]
    hashes = [result.stdout.removesuffix("\n") for result in results]
    assert hashes[0] != hashes[1]
    for password_hash in hashes:
        assert password not in password_hash
        # Safe to put unquoted in an env file that a shell reads.
        assert not set(password_hash) & set(" $'\"`\\;&|<>()#")
        assert verify_password(password, password_hash)
        assert not verify_password(f"{password} ", password_hash)
        monkeypatch.setenv("OPERATOR_PASSWORD_HASH", password_hash)
        _start()
        assert ServiceSettings.get_instance().operator_is_set_up
