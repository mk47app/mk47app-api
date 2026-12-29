"""One attempt to record an offer as it is sent, and the recorded offer the repository keeps."""

import re
from datetime import date, datetime
from enum import StrEnum
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

_UUID_FORM = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)
# RFC 3339: a date-time with its offset. The digits are the ASCII ones only.
_DATE_TIME_FORM = re.compile(
    r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]([01]\d|2[0-3]):[0-5]\d)",
    re.ASCII,
)


class StockStatementType(StrEnum):
    WHILE_STOCK_LASTS = "while_stock_lasts"
    HELD_UNTIL_END_DATE = "held_until_end_date"


class OfferRecord(BaseModel):
    """One row of the store. The text parts are kept exactly as given."""

    model_config = ConfigDict(
        frozen=True, extra="forbid", from_attributes=True, hide_input_in_errors=True
    )

    attempt_id: UUID
    shop: str
    items: str
    price_or_discount: str
    conditions: str
    start_date: date
    end_date: date
    stock_statement: StockStatementType
    shop_agreement_confirmed: bool
    recorded_by: str
    recorded_at: AwareDatetime


class OfferAttempt(BaseModel):
    """The body of `recordOffer` in contract INIT-MK47APP-002-CTR-01: its request rules.

    An absent offer part or confirmation is let through, so that it reaches the refusals; an
    explicit `null` or another type is refused. A member the contract does not name is ignored.
    """

    model_config = ConfigDict(frozen=True, strict=True, extra="ignore", hide_input_in_errors=True)

    attempt_id: str
    keep_by: str
    shop: str = ""
    items: str = ""
    price_or_discount: str = ""
    conditions: str = ""
    start_date: str = ""
    end_date: str = ""
    # Taken as strings: a strict enum field would refuse the plain string.
    stock_statements: list[str] = Field(default_factory=list)
    shop_agreement_confirmed: bool = False

    @field_validator("attempt_id")
    @classmethod
    def _uuid_form(cls, value: str) -> str:
        if not _UUID_FORM.fullmatch(value):
            raise ValueError("is not a UUID")
        return value

    @field_validator("keep_by")
    @classmethod
    def _date_time_with_offset(cls, value: str) -> str:
        if not _DATE_TIME_FORM.fullmatch(value):
            raise ValueError("is not an RFC 3339 date-time with an offset")
        # Refuses a day or a time that does not exist.
        datetime.fromisoformat(value.upper())
        return value

    @field_validator("stock_statements")
    @classmethod
    def _contract_values_once(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value) or not set(value) <= set(StockStatementType):
            raise ValueError("holds another value or a repeated one")
        return value
