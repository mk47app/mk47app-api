"""The salted scrypt hash of the operator's password, kept as `scrypt:<salt>:<key>`."""

import base64
import hashlib
import hmac
import secrets

from pydantic import BaseModel, ConfigDict

_SCHEME = "scrypt"
# Only characters a shell leaves alone, so the hash can stand unquoted in an env file.
_SEPARATOR = ":"
_COST = 2**14
_BLOCK_SIZE = 8
_PARALLELISM = 5
_SALT_BYTES = 16
_KEY_BYTES = 32


class PasswordHash(BaseModel):
    """The parts of a stored hash."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    salt: bytes
    key: bytes


def _derive(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_COST,
        r=_BLOCK_SIZE,
        p=_PARALLELISM,
        dklen=_KEY_BYTES,
    )


def _decode(part: str) -> bytes:
    return base64.b64decode(part, altchars=b"-_", validate=True)


def parse_password_hash(stored: str) -> PasswordHash:
    """Read a stored hash. Raises ValueError, never quoting it, when it cannot be read."""
    unreadable = ValueError("not a hash made by scripts/make_password_hash.py")
    parts = stored.split(_SEPARATOR)
    if len(parts) != 3 or parts[0] != _SCHEME:
        raise unreadable
    try:
        salt, key = _decode(parts[1]), _decode(parts[2])
    except ValueError:
        raise unreadable from None
    if len(salt) != _SALT_BYTES or len(key) != _KEY_BYTES:
        raise unreadable
    return PasswordHash(salt=salt, key=key)


def hash_password(password: str) -> str:
    """Hash a password with a new salt."""
    salt = secrets.token_bytes(_SALT_BYTES)
    encoded = (
        base64.urlsafe_b64encode(part).decode("ascii") for part in (salt, _derive(password, salt))
    )
    return _SEPARATOR.join((_SCHEME, *encoded))


def verify_password(password: str, stored: str) -> bool:
    """Say whether the password is the one the stored hash was made from."""
    parsed = parse_password_hash(stored)
    return hmac.compare_digest(_derive(password, parsed.salt), parsed.key)
