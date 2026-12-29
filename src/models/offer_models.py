"""The recorded offer, as the repository takes and gives it."""

from datetime import date
from enum import StrEnum
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict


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
