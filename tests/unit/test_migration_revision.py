"""The first migration revision, read and never applied (spec § decisions, SDC-08).

`upgrade` and `downgrade` run against a stand-in for Alembic's operations that only records them,
so no database is touched.
"""

import importlib.util
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import sqlalchemy as sa

from src.database.postgres.schema.offer_schema import (
    KEEP_BY_FUNCTION_SQL,
    KEEP_BY_TRIGGER_SQL,
    OfferSchema,
    postgres_metadata,
)

VERSIONS = Path(__file__).resolve().parents[2] / "postgres_migrations" / "versions"


class RecordingOperations:
    def __init__(self) -> None:
        self.calls: list[tuple[str, tuple[Any, ...]]] = []

    # An operation the revision should not use is missing here, so it fails.
    def create_table(self, *arguments: Any) -> None:
        self.calls.append(("create_table", arguments))

    def drop_table(self, *arguments: Any) -> None:
        self.calls.append(("drop_table", arguments))

    def execute(self, *arguments: Any) -> None:
        self.calls.append(("execute", arguments))

    def f(self, name: str) -> str:
        return name


def _revision() -> ModuleType:
    [path] = VERSIONS.glob("*.py")
    spec = importlib.util.spec_from_file_location("first_revision", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _calls(direction: str, monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, tuple[Any, ...]]]:
    module = _revision()
    operations = RecordingOperations()
    monkeypatch.setattr(module, "op", operations)
    getattr(module, direction)()
    return operations.calls


def _words(statement: object) -> str:
    return " ".join(str(statement).split())


def _definition(table: sa.Table) -> tuple[list[tuple[str, str, bool]], list[str], list[str]]:
    columns = [(column.name, repr(column.type), bool(column.nullable)) for column in table.columns]
    checks = sorted(
        _words(constraint.sqltext)
        for constraint in table.constraints
        if isinstance(constraint, sa.CheckConstraint)
    )
    return columns, list(table.primary_key.columns.keys()), checks


def test_there_is_one_revision_and_it_is_the_first() -> None:
    assert _revision().down_revision is None


def test_upgrade_creates_the_table_of_the_metadata_then_the_trigger(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _calls("upgrade", monkeypatch)

    assert [name for name, _ in calls] == ["create_table", "execute", "execute"]
    table_name, *items = calls[0][1]
    assert list(postgres_metadata.tables) == [table_name] == [OfferSchema.__tablename__]
    # The revision's columns and constraints, as a table of their own to compare.
    made = sa.Table(table_name, sa.MetaData(), *items)
    assert _definition(made) == _definition(postgres_metadata.tables[table_name])
    assert [_words(arguments[0]) for _, arguments in calls[1:]] == [
        _words(KEEP_BY_FUNCTION_SQL),
        _words(KEEP_BY_TRIGGER_SQL),
    ]


def test_downgrade_removes_the_trigger_the_table_and_the_function(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _calls("downgrade", monkeypatch)

    assert [(name, _words(arguments[0])) for name, arguments in calls] == [
        ("execute", "DROP TRIGGER offers_keep_by ON offers"),
        ("drop_table", "offers"),
        ("execute", "DROP FUNCTION offers_keep_by()"),
    ]
