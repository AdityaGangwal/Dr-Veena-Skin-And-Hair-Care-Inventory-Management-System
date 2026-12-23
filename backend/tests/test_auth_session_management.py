"""Tests for session listing and response mapping."""

import uuid

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from sqlalchemy.dialects import postgresql

from app.modules.auth.mappers import (
    to_session_response,
)

from app.modules.auth.session_service import (
    list_active_sessions,
)

from app.modules.auth.session_security import (
    SESSION_IDLE_TIMEOUT,
)


@pytest.fixture
def session():

    now = datetime.now(timezone.utc)

    return SimpleNamespace(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        ip_address="192.0.2.10",
        user_agent="Synthetic browser",
        created_at=now - timedelta(minutes=10),
        last_activity_at=now,
        expires_at=now + timedelta(hours=11),
        revoked_at=None,
        token_hash="synthetic-token-hash",
        csrf_token="synthetic-csrf-token",
    )


@pytest.mark.parametrize(
    "is_current",
    [True, False],
)
def test_session_mapper(
    session,
    is_current,
):

    current_id = (
        session.id
        if is_current
        else uuid.uuid4()
    )

    result = to_session_response(
        session,
        current_id,
    )

    assert result.id == session.id

    assert str(result.ip_address) == (
        session.ip_address
    )

    assert result.user_agent == session.user_agent

    assert result.created_at == session.created_at

    assert result.last_activity_at == (
        session.last_activity_at
    )

    assert result.expires_at == session.expires_at

    assert result.is_current is is_current


def test_mapper_excludes_credentials(session):

    result = to_session_response(
        session,
        session.id,
    )

    data = result.model_dump()

    assert set(data) == {
        "id",
        "ip_address",
        "user_agent",
        "created_at",
        "last_activity_at",
        "expires_at",
        "is_current",
    }

    assert session.token_hash not in (
        result.model_dump_json()
    )

    assert session.csrf_token not in (
        result.model_dump_json()
    )


def test_mapper_allows_missing_device_information(
    session,
):

    session.ip_address = None

    session.user_agent = None

    result = to_session_response(
        session,
        session.id,
    )

    assert result.ip_address is None

    assert result.user_agent is None


def test_list_active_sessions(session):

    db = MagicMock()

    db.scalars.return_value.all.return_value = [
        session,
    ]

    result = list_active_sessions(
        db,
        session.user_id,
    )

    assert result == [session]

    db.scalars.assert_called_once()

    db.commit.assert_not_called()

    db.flush.assert_not_called()


def test_empty_session_list():

    db = MagicMock()

    db.scalars.return_value.all.return_value = []

    result = list_active_sessions(
        db,
        uuid.uuid4(),
    )

    assert result == []


def test_active_session_query_filters(
    monkeypatch,
):

    db = MagicMock()

    db.scalars.return_value.all.return_value = []

    user_id = uuid.uuid4()

    now = datetime.now(timezone.utc)

    monkeypatch.setattr(
        "app.modules.auth.session_service.utc_now",
        lambda: now,
    )

    list_active_sessions(
        db,
        user_id,
    )

    statement = db.scalars.call_args.args[0]

    compiled = statement.compile(
        dialect=postgresql.dialect()
    )

    sql = str(compiled)

    assert "user_sessions.user_id =" in sql

    assert "user_sessions.revoked_at IS NULL" in sql

    assert "user_sessions.expires_at >" in sql

    assert "user_sessions.last_activity_at >" in sql

    assert user_id in compiled.params.values()

    assert now in compiled.params.values()

    assert (
        now - SESSION_IDLE_TIMEOUT
        in compiled.params.values()
    )


def test_session_query_ordering():

    db = MagicMock()

    db.scalars.return_value.all.return_value = []

    list_active_sessions(
        db,
        uuid.uuid4(),
    )

    statement = db.scalars.call_args.args[0]

    sql = str(
        statement.compile(
            dialect=postgresql.dialect()
        )
    )

    assert (
        "ORDER BY user_sessions.last_activity_at DESC, "
        "user_sessions.created_at DESC, "
        "user_sessions.id ASC"
    ) in sql
