"""PostgreSQL row locks for one-time tokens and financial transitions."""

from unittest.mock import MagicMock

from sqlalchemy import select
from sqlalchemy.sql.selectable import Select

from app.models.identity import RefreshToken
from app.repositories import common


def test_scalar_for_update_adds_for_update_on_postgresql():
    db = MagicMock()
    db.get_bind.return_value.dialect.name = "postgresql"
    captured: list[Select] = []

    def scalar(stmt):
        captured.append(stmt)
        return None

    db.scalar.side_effect = scalar
    stmt = select(RefreshToken).where(RefreshToken.id == 1)
    common.scalar_for_update(db, stmt)
    assert len(captured) == 1
    assert captured[0]._for_update_arg is not None


def test_scalar_for_update_skips_lock_on_sqlite():
    db = MagicMock()
    db.get_bind.return_value.dialect.name = "sqlite"
    captured: list[Select] = []

    def scalar(stmt):
        captured.append(stmt)
        return None

    db.scalar.side_effect = scalar
    stmt = select(RefreshToken).where(RefreshToken.id == 1)
    common.scalar_for_update(db, stmt)
    assert len(captured) == 1
    assert captured[0]._for_update_arg is None


def test_get_for_update_adds_for_update_on_postgresql():
    from app.models.identity import User

    db = MagicMock()
    db.get_bind.return_value.dialect.name = "postgresql"
    captured: list[Select] = []

    def scalar(stmt):
        captured.append(stmt)
        return MagicMock(id=1)

    db.scalar.side_effect = scalar
    common.get_for_update(db, User, 1, "User")
    assert captured[0]._for_update_arg is not None