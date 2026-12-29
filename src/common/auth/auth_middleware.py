"""The token check, made before anything of the request's body is read."""

from typing import Any

import jwt
from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from src.common.auth.issuance import TOKEN_ALGORITHM
from src.models.auth_models import AuthContext
from src.models.reply_models import OutcomeReply, ProblemCodeType
from src.utils.clock import Clock

_POLICY_VIOLATION = 1008


class AuthMiddleware:
    """Refuses every request outside the public paths that has no token of the operator.

    With no operator set up, `operator_username` is None and every token is refused.
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        public_paths: frozenset[str],
        public_key: bytes,
        operator_username: str | None,
        clock: Clock,
    ) -> None:
        self._app = app
        self._public_paths = public_paths
        self._public_key = public_key
        self._operator_username = operator_username
        self._clock = clock

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "lifespan" or (
            scope["type"] == "http" and scope["path"] in self._public_paths
        ):
            await self._app(scope, receive, send)
            return
        if scope["type"] != "http":
            await send({"type": "websocket.close", "code": _POLICY_VIOLATION})
            return
        auth = self._authenticate(Headers(scope=scope).get("authorization"))
        if auth is None:
            reply = OutcomeReply.refused(ProblemCodeType.UNAUTHORIZED, self._clock.server_time())
            await JSONResponse(reply.wire(), status_code=401)(scope, receive, send)
            return
        scope.setdefault("state", {})["auth"] = auth
        await self._app(scope, receive, send)

    def _authenticate(self, authorization: str | None) -> AuthContext | None:
        scheme, _, token = (authorization or "").partition(" ")
        if scheme.lower() != "bearer" or self._operator_username is None:
            return None
        try:
            claims = jwt.decode(
                token.strip(),
                self._public_key,
                algorithms=[TOKEN_ALGORITHM],
                # PyJWT reads the system time; the times are judged below by the service's clock.
                options={"require": ["sub", "exp"], "verify_exp": False, "verify_iat": False},
            )
        except jwt.InvalidTokenError:
            return None
        if claims["sub"] != self._operator_username or not self._is_current(claims):
            return None
        return AuthContext(username=self._operator_username)

    def _is_current(self, claims: dict[str, Any]) -> bool:
        """Not expired, and not issued later than now. A time that is not a number is refused."""
        now = self._clock.now().timestamp()
        expires, issued = claims["exp"], claims.get("iat")
        if not (isinstance(expires, int | float) and expires > now):
            return False
        return issued is None or (isinstance(issued, int | float) and issued <= now)
