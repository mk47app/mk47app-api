"""One attempt to record an offer: the refusals, then the write."""

from datetime import date
from uuid import UUID
from zoneinfo import ZoneInfo

from injector import inject

from src.business_services.base_business_service import BaseBusinessService
from src.configs.settings import ServiceSettings
from src.database.postgres.repository.offer_repository import OfferRepository
from src.models.auth_models import AuthContext
from src.models.offer_models import OfferAttempt, OfferRecord, StockStatementType
from src.models.reply_models import OfferPartType, OutcomeReply, Problem, ProblemCodeType
from src.utils.clock import Clock


def _stated_date(value: str) -> date | None:
    """A real date written YYYY-MM-DD, else None: every other form counts as not stated."""
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    # Python also reads the other ISO forms; only the one that is written back the same counts.
    return parsed if parsed.isoformat() == value else None


def _missing(part: OfferPartType) -> Problem:
    return Problem(code=ProblemCodeType.MISSING_PART, part=part)


class OfferService(BaseBusinessService):
    @inject
    def __init__(self, clock: Clock, repository: OfferRepository) -> None:
        super().__init__()
        self._clock = clock
        self._repository = repository
        self._settings = ServiceSettings.get_instance()
        self._shop_time_zone = ZoneInfo(self._settings.shop_time_zone)

    async def record(self, attempt: OfferAttempt, auth: AuthContext) -> OutcomeReply:
        """Refuse with every thing wrong, or write the offer exactly as sent."""
        problems = self._refusals(attempt)
        if problems:
            return OutcomeReply.refused_for(problems, self._clock.server_time())
        await self._repository.add(
            OfferRecord(
                attempt_id=UUID(attempt.attempt_id),
                shop=attempt.shop,
                items=attempt.items,
                price_or_discount=attempt.price_or_discount,
                conditions=attempt.conditions,
                start_date=date.fromisoformat(attempt.start_date),
                end_date=date.fromisoformat(attempt.end_date),
                stock_statement=StockStatementType(attempt.stock_statements[0]),
                shop_agreement_confirmed=attempt.shop_agreement_confirmed,
                recorded_by=auth.username,
                recorded_at=self._clock.now(),
            )
        )
        return OutcomeReply.recorded(self._clock.server_time())

    def _refusals(self, attempt: OfferAttempt) -> list[Problem]:
        texts = {
            OfferPartType.SHOP: attempt.shop,
            OfferPartType.ITEMS: attempt.items,
            OfferPartType.PRICE_OR_DISCOUNT: attempt.price_or_discount,
            OfferPartType.CONDITIONS: attempt.conditions,
        }
        # Only the space character: a tab or a line break is stated text.
        problems = [_missing(part) for part, value in texts.items() if not value.strip(" ")]
        start = _stated_date(attempt.start_date)
        end = _stated_date(attempt.end_date)
        if start is None:
            problems.append(_missing(OfferPartType.START_DATE))
        if end is None:
            problems.append(_missing(OfferPartType.END_DATE))
        if len(attempt.stock_statements) != 1:
            problems.append(_missing(OfferPartType.STOCK_STATEMENTS))
        if attempt.shop.strip(" ") and not self._is_the_known_shop(attempt.shop):
            problems.append(Problem(code=ProblemCodeType.UNKNOWN_SHOP, part=OfferPartType.SHOP))
        if start is not None and end is not None and end < start:
            problems.append(
                Problem(code=ProblemCodeType.END_BEFORE_START, part=OfferPartType.END_DATE)
            )
        if end is not None and end < self._clock.now().astimezone(self._shop_time_zone).date():
            problems.append(
                Problem(code=ProblemCodeType.END_DATE_PAST, part=OfferPartType.END_DATE)
            )
        if not attempt.shop_agreement_confirmed:
            problems.append(Problem(code=ProblemCodeType.AGREEMENT_NOT_CONFIRMED))
        return problems

    def _is_the_known_shop(self, stated: str) -> bool:
        """Letter case and spaces at either end are ignored, and nothing else."""
        return stated.strip(" ").casefold() == self._settings.shop_name.strip(" ").casefold()
