"""The sign-in route."""

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from src.business_services.auth_service import AuthService
from src.di.dependency_container import provide_service
from src.models.auth_models import LoginRequest, LoginSuccess
from src.models.reply_models import OutcomeReply, ProblemCodeType
from src.utils.clock import Clock

LOGIN_PATH = "/api/v1/auth/login"

router = APIRouter()


def get_auth_service() -> AuthService:
    return provide_service(AuthService)


def get_clock() -> Clock:
    return provide_service(Clock)


@router.post(
    LOGIN_PATH,
    operation_id="login",
    response_model=LoginSuccess,
    responses={401: {"model": OutcomeReply}},
)
async def login(
    body: LoginRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> LoginSuccess | JSONResponse:
    success = await auth_service.sign_in(body)
    if success is None:
        reply = OutcomeReply.refused(ProblemCodeType.UNAUTHORIZED, clock.server_time())
        return JSONResponse(reply.wire(), status_code=401)
    return success
