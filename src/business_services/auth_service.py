"""Sign-in of the one test operator."""

import asyncio
import hmac
from pathlib import Path

from injector import inject

from src.business_services.base_business_service import BaseBusinessService
from src.common.auth.issuance import issue_token
from src.common.auth.password_hash import verify_password
from src.configs.settings import ServiceSettings
from src.models.auth_models import LoginRequest, LoginSuccess
from src.utils.clock import Clock


class AuthService(BaseBusinessService):
    @inject
    def __init__(self, clock: Clock) -> None:
        super().__init__()
        self._clock = clock
        self._settings = ServiceSettings.get_instance()
        self._private_key = Path(self._settings.jwt_private_key_path).read_bytes()

    async def sign_in(self, request: LoginRequest) -> LoginSuccess | None:
        """A token for the operator's own values, else None, saying nothing of which was wrong."""
        username = self._settings.operator_username
        password_hash = self._settings.operator_password_hash
        if username is None or password_hash is None:
            return None
        try:
            given_username = request.username.encode("utf-8")
            request.password.encode("utf-8")
        except UnicodeEncodeError:
            return None
        # The password is checked whatever the username is, so that the time taken tells nothing.
        password_matches = await asyncio.to_thread(verify_password, request.password, password_hash)
        username_matches = hmac.compare_digest(given_username, username.encode("utf-8"))
        if not (username_matches and password_matches):
            return None
        return LoginSuccess(
            token=issue_token(username, self._private_key, self._clock.now()),
            server_time=self._clock.server_time(),
        )
