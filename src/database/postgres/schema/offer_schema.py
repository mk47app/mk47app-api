"""The offer store: one table, `offers`, and its `keep_by` trigger (spec § data)."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import DDL, CheckConstraint, DateTime, String, Text, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# A write transaction sets this, for itself only, to the database time its commit must not pass.
# A transaction that sets none is not judged.
KEEP_BY_LIMIT_SETTING = "offers.keep_by_limit"
# The trigger's own error code, so that its refusal is told apart from every other error.
KEEP_BY_SQLSTATE = "MK001"

KEEP_BY_FUNCTION_SQL = f"""
CREATE FUNCTION offers_keep_by() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF clock_timestamp()
        > NULLIF(current_setting('{KEEP_BY_LIMIT_SETTING}', true), '')::timestamptz
    THEN
        RAISE EXCEPTION 'the offer was not committed by its keep_by limit'
            USING ERRCODE = '{KEEP_BY_SQLSTATE}';
    END IF;
    RETURN NULL;
END
$$
"""

# Deferred, so that the time is checked while the transaction commits (SDC-05).
KEEP_BY_TRIGGER_SQL = """
CREATE CONSTRAINT TRIGGER offers_keep_by AFTER INSERT ON offers
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION offers_keep_by()
"""


class PostgresSchema(DeclarativeBase):
    pass


postgres_metadata = PostgresSchema.metadata


class OfferSchema(PostgresSchema):
    __tablename__ = "offers"
    __table_args__ = (
        CheckConstraint(
            "stock_statement IN ('while_stock_lasts', 'held_until_end_date')",
            name="offers_stock_statement_check",
        ),
        CheckConstraint("shop_agreement_confirmed", name="offers_agreement_check"),
    )

    attempt_id: Mapped[UUID] = mapped_column(primary_key=True)
    shop: Mapped[str] = mapped_column(Text)
    items: Mapped[str] = mapped_column(Text)
    price_or_discount: Mapped[str] = mapped_column(Text)
    conditions: Mapped[str] = mapped_column(Text)
    start_date: Mapped[date]
    end_date: Mapped[date]
    stock_statement: Mapped[str] = mapped_column(String)
    shop_agreement_confirmed: Mapped[bool]
    recorded_by: Mapped[str] = mapped_column(Text)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


# A schema built from the metadata carries the trigger too; the migration revision repeats it.
for _statement in (KEEP_BY_FUNCTION_SQL, KEEP_BY_TRIGGER_SQL):
    event.listen(OfferSchema.__table__, "after_create", DDL(_statement))
