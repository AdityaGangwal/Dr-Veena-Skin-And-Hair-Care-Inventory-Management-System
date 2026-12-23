"""Unit tests for administrative password recovery."""

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import SQLAlchemyError

from app.modules.auth import recovery_service as service


NEW_PASSWORD = "SyntheticRecoveryPassword!2026"


@pytest.fixture
def environment(monkeypatch):

    db = MagicMock()

    db.in_transaction.return_value = True

    now = datetime.now(timezone.utc)

    user = SimpleNamespace(
        id=uuid4(),
        username="owner",
        is_active=True,
        password_hash="synthetic-old-hash",
        password_changed_at=None,
    )

    db.scalar.return_value = user

    mocks = {
        "configure_transaction_timeouts": MagicMock(),
        "hash_password": MagicMock(
            return_value="synthetic-new-hash"
        ),
        "get_database_time": MagicMock(
            return_value=now
        ),
        "revoke_all_sessions": MagicMock(
            return_value=3
        ),
    }

    for name, mock in mocks.items():

        monkeypatch.setattr(
            service,
            name,
            mock,
        )

    return SimpleNamespace(
        db=db,
        user=user,
        now=now,
        mocks=mocks,
    )


def execute(environment):

    return service.reset_owner_password(
        environment.db,
        username="  Owner  ",
        new_password=NEW_PASSWORD,
    )


def test_successful_recovery(environment):

    env = environment

    result = execute(env)

    assert env.user.password_hash == (
        "synthetic-new-hash"
    )

    assert env.user.password_changed_at == env.now

    assert result.user_id == env.user.id

    assert result.username == "owner"

    assert result.revoked_sessions == 3

    env.mocks["hash_password"].assert_called_once_with(
        NEW_PASSWORD
    )

    env.mocks[
        "revoke_all_sessions"
    ].assert_called_once_with(
        env.db,
        env.user.id,
    )


def test_transaction_required(environment):

    environment.db.in_transaction.return_value = False

    with pytest.raises(RuntimeError):

        execute(environment)

    environment.db.scalar.assert_not_called()


def test_missing_owner_rejected(environment):

    environment.db.scalar.return_value = None

    with pytest.raises(service.OwnerNotFoundError):

        execute(environment)

    environment.mocks[
        "hash_password"
    ].assert_not_called()


def test_inactive_owner_rejected(environment):

    environment.user.is_active = False

    with pytest.raises(service.InactiveOwnerError):

        execute(environment)

    environment.mocks[
        "hash_password"
    ].assert_not_called()

    environment.mocks[
        "revoke_all_sessions"
    ].assert_not_called()


def test_invalid_password_rejected(environment):

    environment.mocks[
        "hash_password"
    ].side_effect = ValueError(
        "Invalid password."
    )

    with pytest.raises(ValueError):

        execute(environment)

    assert environment.user.password_hash == (
        "synthetic-old-hash"
    )

    assert environment.user.password_changed_at is None

    environment.db.flush.assert_not_called()

    environment.mocks[
        "revoke_all_sessions"
    ].assert_not_called()


def test_user_row_is_locked(environment):

    execute(environment)

    statement = (
        environment.db.scalar.call_args.args[0]
    )

    sql = str(
        statement.compile(
            dialect=postgresql.dialect()
        )
    )

    assert "FOR UPDATE OF users" in sql


def test_query_restricted_to_owner(environment):

    execute(environment)

    statement = (
        environment.db.scalar.call_args.args[0]
    )

    compiled = statement.compile(
        dialect=postgresql.dialect()
    )

    sql = str(compiled)

    assert "roles.code" in sql

    assert "users.username" in sql

    assert "OWNER" in compiled.params.values()

    assert "owner" in compiled.params.values()


def test_transaction_timeouts_configured(environment):

    execute(environment)

    environment.mocks[
        "configure_transaction_timeouts"
    ].assert_called_once_with(
        environment.db
    )


def test_password_flushed_before_revocation(environment):

    env = environment

    def revoke(db, user_id):

        assert db.flush.call_count == 1

        assert env.user.password_hash == (
            "synthetic-new-hash"
        )

        return 3

    env.mocks[
        "revoke_all_sessions"
    ].side_effect = revoke

    execute(env)

    assert env.db.flush.call_count == 2


def test_revocation_failure_propagates(environment):

    environment.mocks[
        "revoke_all_sessions"
    ].side_effect = SQLAlchemyError(
        "Synthetic revocation failure."
    )

    with pytest.raises(SQLAlchemyError):

        execute(environment)

    environment.db.commit.assert_not_called()


def test_no_sessions_to_revoke(environment):

    environment.mocks[
        "revoke_all_sessions"
    ].return_value = 0

    result = execute(environment)

    assert result.revoked_sessions == 0


def test_service_does_not_manage_transaction(environment):

    execute(environment)

    environment.db.commit.assert_not_called()

    environment.db.rollback.assert_not_called()

    environment.db.close.assert_not_called()


def test_result_contains_no_credentials(environment):

    result = execute(environment)

    assert not hasattr(result, "password")

    assert not hasattr(result, "new_password")

    assert not hasattr(result, "password_hash")

    assert NEW_PASSWORD not in repr(result)

    assert "synthetic-new-hash" not in repr(result)