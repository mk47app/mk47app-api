"""The sign-in token, which this service issues for this item (ADR-0001)."""

from datetime import datetime, timedelta

import jwt

TOKEN_ALGORITHM = "RS256"
TOKEN_LIFETIME = timedelta(hours=12)


def issue_token(username: str, private_key: bytes, now: datetime) -> str:
    """Sign a token that names the operator and lasts TOKEN_LIFETIME from `now`."""
    claims = {"sub": username, "iat": now, "exp": now + TOKEN_LIFETIME}
    return jwt.encode(claims, private_key, algorithm=TOKEN_ALGORITHM)
