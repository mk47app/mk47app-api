"""Replace the framework's replies to a body it rejects with those of CTR-01. Nothing is echoed.

An error of the store ends here too: unhandled, the server would log it with the values sent.
"""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError, SQLAlchemyError
from starlette.exceptions import HTTPException
from starlette.responses import PlainTextResponse, Response

from src.api.v1.auth_routes import LOGIN_PATH
from src.logging.setup import get_logger
from src.models.reply_models import OutcomeReply, ProblemCodeType
from src.utils.clock import Clock


def register_error_handlers(app: FastAPI, clock: Clock) -> None:
    def rejected(request: Request) -> JSONResponse:
        # An unreadable sign-in is a wrong or missing value; any other body breaks the contract.
        if request.url.path == LOGIN_PATH:
            code, status = ProblemCodeType.UNAUTHORIZED, 401
        else:
            code, status = ProblemCodeType.INVALID_REQUEST, 422
        reply = OutcomeReply.refused(code, clock.server_time())
        return JSONResponse(reply.wire(), status_code=status)

    async def on_validation_error(request: Request, _: Exception) -> Response:
        return rejected(request)

    async def on_http_error(request: Request, error: Exception) -> Response:
        assert isinstance(error, HTTPException)
        # 400 is the framework's answer to a body it cannot parse at all.
        if error.status_code == 400:
            return rejected(request)
        return await http_exception_handler(request, error)

    async def on_store_error(_: Request, error: Exception) -> Response:
        # The class and the SQLSTATE only: the error's text, its cause and its traceback can
        # each hold a submitted value, which hide_parameters does not remove.
        sqlstate = getattr(error.orig, "sqlstate", None) if isinstance(error, DBAPIError) else None
        get_logger().error(
            "The store failed a request", error_type=type(error).__name__, sqlstate=sqlstate
        )
        # The reply the server gave before: no contract body.
        return PlainTextResponse("Internal Server Error", status_code=500)

    app.add_exception_handler(RequestValidationError, on_validation_error)
    app.add_exception_handler(HTTPException, on_http_error)
    app.add_exception_handler(SQLAlchemyError, on_store_error)


def remove_default_422(app: FastAPI) -> None:
    """Take the framework's own 422 out of the generated API description."""
    generate = app.openapi

    def openapi() -> dict[str, Any]:
        schema = generate()
        for path in schema["paths"].values():
            for operation in path.values():
                default = operation["responses"].get("422", {})
                if "HTTPValidationError" in str(default):
                    del operation["responses"]["422"]
        # The framework's two schemas go with it. The first refers to the second.
        components = schema.get("components", {}).get("schemas", {})
        for name in ("HTTPValidationError", "ValidationError"):
            if f"#/components/schemas/{name}" not in str(schema):
                components.pop(name, None)
        return schema

    app.openapi = openapi
