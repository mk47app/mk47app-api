"""The record route. The token is judged by the middleware and the body by its model."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from src.business_services.offer_service import OfferService
from src.di.dependency_container import provide_service
from src.models.auth_models import AuthContext
from src.models.offer_models import OfferAttempt
from src.models.reply_models import OutcomeReply, OutcomeType

OFFERS_PATH = "/api/v1/offers"

_STATUS: dict[OutcomeType, int] = {
    OutcomeType.RECORDED: 200,
    OutcomeType.REFUSED: 422,
    OutcomeType.FAILED: 503,
}

router = APIRouter()


def get_offer_service() -> OfferService:
    return provide_service(OfferService)


def get_auth_context(request: Request) -> AuthContext:
    return AuthContext.model_validate(request.state.auth)


@router.post(
    OFFERS_PATH,
    operation_id="recordOffer",
    response_model=OutcomeReply,
    responses={status: {"model": OutcomeReply} for status in (401, 422, 503)},
)
async def record_offer(
    body: OfferAttempt,
    offer_service: Annotated[OfferService, Depends(get_offer_service)],
    auth: Annotated[AuthContext, Depends(get_auth_context)],
) -> JSONResponse:
    reply = await offer_service.record(body, auth)
    return JSONResponse(reply.wire(), status_code=_STATUS[reply.outcome])
