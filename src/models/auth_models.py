"""The sign-in bodies of contract INIT-MK47APP-002-CTR-01 and the request's auth context."""

from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="ignore", hide_input_in_errors=True)

    username: str
    password: str = Field(repr=False)


class LoginSuccess(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    token: str = Field(repr=False)
    server_time: str


class AuthContext(BaseModel):
    """Who sent a request. This programme has no tenant and no role."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    username: str
