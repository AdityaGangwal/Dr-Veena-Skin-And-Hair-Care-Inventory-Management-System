"""Tests for authenticated account services."""

import uuid

from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from fastapi import HTTPException

from app.modules.auth import account_service

from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import SQLAlchemyError

from app.modules.auth.schemas import SessionListResponse

@pytest.fixture
def auth():

    return SimpleNamespace(
        user_id=uuid.uuid4(),
        session_id=uuid.uuid4(),
    )


@pytest.fixture
def db():

    return MagicMock()


@pytest.fixture
def request_object():

    return MagicMock()


@pytest.fixture
def transaction(monkeypatch, auth):

    events = []

    @contextmanager
    def fake_transaction(
        db,
        request,
        *,
        touch=True,
    ):

        events.append("begin")

        assert touch is False

        try:

            yield auth

        except Exception:

            events.append("rollback")

            raise

        else:

            events.append("commit")

    monkeypatch.setattr(
        account_service,
        "authenticated_transaction",
        fake_transaction,
    )

    return events


def test_logout_current_session(
    monkeypatch,
    db,
    request_object,
    auth,
    transaction,
):

    revoke = MagicMock(return_value=True)

    monkeypatch.setattr(
        account_service,
        "revoke_session",
        revoke,
    )

    account_service.logout_current_session(
        db,
        request_object,
    )

    revoke.assert_called_once_with(
        db,
        auth.user_id,
        auth.session_id,
    )

    assert transaction == [
        "begin",
        "commit",
    ]


def test_missing_session_rejected(
    monkeypatch,
    db,
    request_object,
    transaction,
):

    monkeypatch.setattr(
        account_service,
        "revoke_session",
        MagicMock(return_value=False),
    )

    with pytest.raises(HTTPException) as exc:

        account_service.logout_current_session(
            db,
            request_object,
        )

    assert exc.value.status_code == 401

    assert transaction == [
        "begin",
        "rollback",
    ]


def test_logout_all_sessions(
    monkeypatch,
    db,
    request_object,
    auth,
    transaction,
):

    revoke = MagicMock(return_value=3)

    monkeypatch.setattr(
        account_service,
        "revoke_all_sessions",
        revoke,
    )

    count = account_service.logout_all_sessions(
        db,
        request_object,
    )

    assert count == 3

    revoke.assert_called_once_with(
        db,
        auth.user_id,
    )

    assert transaction == [
        "begin",
        "commit",
    ]


@pytest.mark.parametrize(
    "operation, service_name",
    [
        (
            "logout_current_session",
            "revoke_session",
        ),
        (
            "logout_all_sessions",
            "revoke_all_sessions",
        ),
    ],
)
def test_revocation_failure_rolls_back(
    monkeypatch,
    db,
    request_object,
    transaction,
    operation,
    service_name,
):

    monkeypatch.setattr(
        account_service,
        service_name,
        MagicMock(
            side_effect=RuntimeError(
                "Synthetic revocation failure"
            )
        ),
    )

    with pytest.raises(RuntimeError):

        getattr(
            account_service,
            operation,
        )(
            db,
            request_object,
        )

    assert transaction == [
        "begin",
        "rollback",
    ]


@pytest.mark.parametrize(
    "is_current",
    [True, False],
)
def test_revoke_account_session(
    monkeypatch,
    db,
    request_object,
    auth,
    transaction,
    is_current,
):

    target_id = (
        auth.session_id
        if is_current
        else uuid.uuid4()
    )

    revoke = MagicMock(return_value=True)

    monkeypatch.setattr(
        account_service,
        "revoke_session",
        revoke,
    )

    result = account_service.revoke_account_session(
        db,
        request_object,
        target_id,
    )

    assert result is is_current

    revoke.assert_called_once_with(
        db,
        auth.user_id,
        target_id,
    )

    assert transaction == [
        "begin",
        "commit",
    ]


def test_revoke_unknown_or_unowned_session(
    monkeypatch,
    db,
    request_object,
    transaction,
):

    monkeypatch.setattr(
        account_service,
        "revoke_session",
        MagicMock(return_value=False),
    )

    with pytest.raises(HTTPException) as exc:

        account_service.revoke_account_session(
            db,
            request_object,
            uuid.uuid4(),
        )

    assert exc.value.status_code == 404

    assert exc.value.detail == "Session not found."

    assert transaction == [
        "begin",
        "rollback",
    ]


@pytest.fixture
def listing_dependencies(
    monkeypatch,
    db,
    auth,
):

    db.in_transaction.return_value = False

    db.begin.return_value.__exit__.return_value = False

    now = datetime.now(timezone.utc)

    session = SimpleNamespace(
        id=auth.session_id,
        user_id=auth.user_id,
        ip_address="192.0.2.10",
        user_agent="Synthetic browser",
        created_at=now - timedelta(minutes=5),
        last_activity_at=now,
        expires_at=now + timedelta(hours=11),
    )

    token = MagicMock(
        return_value="synthetic-token"
    )

    validate = MagicMock(
        return_value=session
    )

    build = MagicMock(
        return_value=auth
    )

    listing = MagicMock(
        return_value=[session]
    )

    monkeypatch.setattr(
        account_service,
        "extract_auth_token",
        token,
    )

    monkeypatch.setattr(
        account_service,
        "validate_session",
        validate,
    )

    monkeypatch.setattr(
        account_service,
        "build_auth_context",
        build,
    )

    monkeypatch.setattr(
        account_service,
        "list_active_sessions",
        listing,
    )

    return SimpleNamespace(
        token=token,
        validate=validate,
        build=build,
        listing=listing,
        session=session,
    )


def test_get_account_sessions(
    db,
    request_object,
    auth,
    listing_dependencies,
):

    result = account_service.get_account_sessions(
        db,
        request_object,
    )

    assert isinstance(
        result,
        SessionListResponse,
    )

    assert len(result.sessions) == 1

    assert result.sessions[0].is_current is True

    listing_dependencies.token.assert_called_once_with(
        request_object
    )

    listing_dependencies.validate.assert_called_once_with(
        db,
        "synthetic-token",
        touch=False,
    )

    listing_dependencies.listing.assert_called_once_with(
        db,
        auth.user_id,
    )

    db.begin.assert_called_once()

    db.begin.return_value.__exit__.assert_called_once_with(
        None,
        None,
        None,
    )


def test_get_account_sessions_invalid_session(
    db,
    request_object,
    listing_dependencies,
):

    listing_dependencies.validate.return_value = None

    with pytest.raises(HTTPException) as exc:

        account_service.get_account_sessions(
            db,
            request_object,
        )

    assert exc.value.status_code == 401

    listing_dependencies.listing.assert_not_called()


def test_get_account_sessions_database_failure(
    db,
    request_object,
    listing_dependencies,
    caplog,
):

    listing_dependencies.listing.side_effect = (
        SQLAlchemyError(
            "Synthetic sensitive database error"
        )
    )

    with pytest.raises(HTTPException) as exc:

        account_service.get_account_sessions(
            db,
            request_object,
        )

    assert exc.value.status_code == 503

    assert exc.value.detail == (
        "Operation temporarily unavailable."
    )

    assert (
        "Synthetic sensitive database error"
        not in caplog.text
    )


def test_session_listing_rejects_existing_transaction(
    db,
    request_object,
):

    db.in_transaction.return_value = True

    with pytest.raises(RuntimeError):

        account_service.get_account_sessions(
            db,
            request_object,
        )

    db.begin.assert_not_called()


def test_session_listing_missing_cookie(
    db,
    request_object,
    listing_dependencies,
):

    listing_dependencies.token.side_effect = (
        HTTPException(
            status_code=401,
            detail="Authentication required.",
        )
    )

    with pytest.raises(HTTPException) as exc:

        account_service.get_account_sessions(
            db,
            request_object,
        )

    assert exc.value.status_code == 401

    db.begin.assert_not_called()

    listing_dependencies.validate.assert_not_called()

def test_update_account_activity(
    monkeypatch,
    db,
    request_object,
):

    transaction_mock = MagicMock()

    monkeypatch.setattr(
        account_service,
        "authenticated_transaction",
        transaction_mock,
    )

    result = account_service.update_account_activity(
        db,
        request_object,
    )

    assert result is None

    transaction_mock.assert_called_once_with(
        db,
        request_object,
        touch=True,
    )

    context = transaction_mock.return_value

    context.__enter__.assert_called_once()

    context.__exit__.assert_called_once_with(
        None,
        None,
        None,
    )


@pytest.mark.parametrize(
    "status",
    [401, 403, 503],
)
def test_update_account_activity_rejected(
    monkeypatch,
    db,
    request_object,
    status,
):

    transaction_mock = MagicMock()

    transaction_mock.return_value.__enter__.side_effect = (
        HTTPException(
            status_code=status,
            detail="Synthetic rejection.",
        )
    )

    monkeypatch.setattr(
        account_service,
        "authenticated_transaction",
        transaction_mock,
    )

    with pytest.raises(HTTPException) as exc:

        account_service.update_account_activity(
            db,
            request_object,
        )

    assert exc.value.status_code == status

    transaction_mock.assert_called_once_with(
        db,
        request_object,
        touch=True,
    )
