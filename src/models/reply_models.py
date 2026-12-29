"""The reply shapes of contract INIT-MK47APP-002-CTR-01 that carry an outcome."""

from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict


class OutcomeType(StrEnum):
    RECORDED = "recorded"
    REFUSED = "refused"
    FAILED = "failed"


class ProblemCodeType(StrEnum):
    MISSING_PART = "MISSING_PART"
    UNKNOWN_SHOP = "UNKNOWN_SHOP"
    END_BEFORE_START = "END_BEFORE_START"
    END_DATE_PAST = "END_DATE_PAST"
    AGREEMENT_NOT_CONFIRMED = "AGREEMENT_NOT_CONFIRMED"
    INVALID_REQUEST = "INVALID_REQUEST"
    UNAUTHORIZED = "UNAUTHORIZED"


class OfferPartType(StrEnum):
    SHOP = "shop"
    ITEMS = "items"
    PRICE_OR_DISCOUNT = "price_or_discount"
    CONDITIONS = "conditions"
    START_DATE = "start_date"
    END_DATE = "end_date"
    STOCK_STATEMENTS = "stock_statements"


class Problem(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    code: ProblemCodeType
    part: OfferPartType | None = None


class OutcomeReply(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    outcome: OutcomeType
    problems: list[Problem]
    server_time: str

    @classmethod
    def recorded(cls, server_time: str) -> Self:
        return cls(outcome=OutcomeType.RECORDED, problems=[], server_time=server_time)

    @classmethod
    def refused(cls, code: ProblemCodeType, server_time: str) -> Self:
        """A refusal with one problem that names no part."""
        return cls.refused_for([Problem(code=code)], server_time)

    @classmethod
    def refused_for(cls, problems: list[Problem], server_time: str) -> Self:
        """A refusal that lists every thing wrong."""
        return cls(outcome=OutcomeType.REFUSED, problems=problems, server_time=server_time)

    def wire(self) -> dict[str, object]:
        """The JSON body. A problem that names no part has no `part` member at all."""
        return self.model_dump(mode="json", exclude_none=True)
