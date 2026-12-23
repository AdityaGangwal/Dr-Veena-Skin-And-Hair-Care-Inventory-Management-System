"""Unit tests for predefined role provisioning."""

from unittest.mock import MagicMock

import pytest

from sqlalchemy.dialects import postgresql

from app.modules.auth.roles import RoleCode

from app.modules.auth.role_service import (
    SYSTEM_ROLES,
    seed_system_roles,
)


def test_all_role_codes_are_defined():

    assert {
        role.code for role in SYSTEM_ROLES
    } == set(RoleCode)


def test_role_codes_are_unique():

    codes = [
        role.code for role in SYSTEM_ROLES
    ]

    assert len(codes) == len(set(codes))


def test_role_metadata_is_valid():

    for role in SYSTEM_ROLES:

        assert role.name.strip()

        assert len(role.name) <= 100

        assert role.description.strip()

        assert len(role.code.value) <= 50


@pytest.mark.parametrize(
    "created_count",
    [0, 1, 3, 6],
)
def test_seed_result_counts(created_count):

    db = MagicMock()

    db.scalars.return_value.all.return_value = [
        role.code.value
        for role in SYSTEM_ROLES[:created_count]
    ]

    result = seed_system_roles(db)

    assert result.created == created_count

    assert result.existing == (
        len(SYSTEM_ROLES) - created_count
    )

    assert result.total == len(SYSTEM_ROLES)


def test_seed_uses_conflict_safe_insert():

    db = MagicMock()

    db.scalars.return_value.all.return_value = []

    seed_system_roles(db)

    statement = db.scalars.call_args.args[0]

    compiled = statement.compile(
        dialect=postgresql.dialect()
    )

    sql = str(compiled)

    assert "INSERT INTO roles" in sql

    assert "ON CONFLICT (code) DO NOTHING" in sql

    assert "RETURNING roles.code" in sql


def test_seed_does_not_manage_transaction():

    db = MagicMock()

    db.scalars.return_value.all.return_value = []

    seed_system_roles(db)

    db.commit.assert_not_called()

    db.rollback.assert_not_called()

    db.close.assert_not_called()


def test_seed_propagates_database_failure():

    from sqlalchemy.exc import SQLAlchemyError

    db = MagicMock()

    db.scalars.side_effect = SQLAlchemyError(
        "Synthetic database failure"
    )

    with pytest.raises(SQLAlchemyError):

        seed_system_roles(db)