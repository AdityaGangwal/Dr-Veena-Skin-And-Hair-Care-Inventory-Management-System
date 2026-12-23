"""Tests for authentication dependencies."""

import uuid

from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from fastapi import HTTPException, Request

from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings

from app.modules.auth.context import AuthContext

from app.modules.auth.cookies import (
    get_session_cookie_name,
)

from app.modules.auth.dependencies import (
    extract_auth_token,
    get_current_auth,
)

from app.modules.auth.session_security import (
    generate_session_token,
    generate_csrf_token,
)


@pytest.fixture
def token():
    return generate_session_token()


@pytest.fixture
def cookie_name():
    return get_session_cookie_name(get_settings())


def make_request(*cookie_headers):

    return Request({
        "type": "http",
        "method": "GET",
        "path": "/protected",
        "headers": [
            (b"cookie", value.encode("ascii"))
            for value in cookie_headers
        ],
    })


@pytest.fixture
def valid_request(token, cookie_name):

    return make_request(
        f"{cookie_name}={token}"
    )


@pytest.fixture
def fake_db():

    db = MagicMock()

    db.begin.return_value.__enter__.return_value = db

    db.begin.return_value.__exit__.return_value = False

    return db


@pytest.fixture
def fake_session():

    role = SimpleNamespace(
        id=uuid.uuid4(),
        code="OWNER",
        name="Owner",
    )

    user = SimpleNamespace(
        id=uuid.uuid4(),
        username="owner",
        full_name="Synthetic Owner",
        is_active=True,
        role=role,
        password_hash="synthetic-password-hash",
        last_login_at=None,
    )

    return SimpleNamespace(
        id=uuid.uuid4(),
        user=user,
        csrf_token=generate_csrf_token(),
        expires_at=(
            datetime.now(timezone.utc)
            + timedelta(hours=12)
        ),
    )


@pytest.fixture
def mock_validate(monkeypatch, fake_session):

    service = MagicMock(
        return_value=fake_session
    )

    monkeypatch.setattr(
        "app.modules.auth.dependencies.validate_session",
        service,
    )

    return service


def test_valid_cookie_extracted(
    valid_request,
    token,
):
    assert extract_auth_token(valid_request) == token


def test_missing_cookie_rejected():

    with pytest.raises(HTTPException) as exc:

        extract_auth_token(make_request())

    assert exc.value.status_code == 401


def test_unrelated_cookie_rejected():

    with pytest.raises(HTTPException) as exc:

        extract_auth_token(
            make_request("theme=dark")
        )

    assert exc.value.status_code == 401


def test_unrelated_cookie_allowed(
    cookie_name,
    token,
):
    request = make_request(
        f"theme=dark; {cookie_name}={token}"
    )

    assert extract_auth_token(request) == token


@pytest.mark.parametrize(
    "invalid_token",
    [
        "",
        "short",
        "!" * 43,
        "a" * 44,
    ],
)
def test_malformed_cookie_rejected(
    cookie_name,
    invalid_token,
):
    request = make_request(
        f"{cookie_name}={invalid_token}"
    )

    with pytest.raises(HTTPException) as exc:

        extract_auth_token(request)

    assert exc.value.status_code == 401


def test_duplicate_cookie_rejected(
    cookie_name,
    token,
):
    request = make_request(
        f"{cookie_name}={token}; "
        f"{cookie_name}={token}"
    )

    with pytest.raises(HTTPException) as exc:

        extract_auth_token(request)

    assert exc.value.status_code == 401


def test_duplicate_cookie_headers_rejected(
    cookie_name,
    token,
):
    request = make_request(
        f"{cookie_name}={token}",
        f"{cookie_name}={token}",
    )

    with pytest.raises(HTTPException) as exc:

        extract_auth_token(request)

    assert exc.value.status_code == 401


def test_current_auth_context(
    valid_request,
    fake_db,
    fake_session,
    mock_validate,
    token,
):
    auth = get_current_auth(
        valid_request,
        fake_db,
    )

    assert isinstance(auth, AuthContext)

    assert auth.user_id == fake_session.user.id

    assert auth.username == "owner"

    assert auth.full_name == "Synthetic Owner"

    assert auth.role_id == fake_session.user.role.id

    assert auth.role_code == "OWNER"

    assert auth.role_name == "Owner"

    assert auth.session_id == fake_session.id

    assert auth.csrf_token == fake_session.csrf_token

    assert auth.expires_at == fake_session.expires_at

    mock_validate.assert_called_once_with(
        fake_db,
        token,
        touch=False,
    )


def test_context_is_immutable(
    valid_request,
    fake_db,
    mock_validate,
):
    auth = get_current_auth(
        valid_request,
        fake_db,
    )

    with pytest.raises(FrozenInstanceError):

        auth.role_code = "MANAGER"


def test_context_excludes_credentials(
    valid_request,
    fake_db,
    mock_validate,
    token,
):
    auth = get_current_auth(
        valid_request,
        fake_db,
    )

    assert not hasattr(auth, "password_hash")

    assert not hasattr(auth, "session_token")

    assert token not in repr(auth)

    assert auth.csrf_token not in repr(auth)


def test_invalid_session_rejected(
    valid_request,
    fake_db,
    mock_validate,
):
    mock_validate.return_value = None

    with pytest.raises(HTTPException) as exc:

        get_current_auth(
            valid_request,
            fake_db,
        )

    assert exc.value.status_code == 401

    assert exc.value.detail == (
        "Authentication required."
    )


def test_inactive_user_rejected(
    valid_request,
    fake_db,
    fake_session,
    mock_validate,
):
    fake_session.user.is_active = False

    with pytest.raises(HTTPException) as exc:

        get_current_auth(
            valid_request,
            fake_db,
        )

    assert exc.value.status_code == 401


def test_missing_user_rejected(
    valid_request,
    fake_db,
    fake_session,
    mock_validate,
):
    fake_session.user = None

    with pytest.raises(HTTPException) as exc:

        get_current_auth(
            valid_request,
            fake_db,
        )

    assert exc.value.status_code == 401


def test_missing_role_rejected(
    valid_request,
    fake_db,
    fake_session,
    mock_validate,
):
    fake_session.user.role = None

    with pytest.raises(HTTPException) as exc:

        get_current_auth(
            valid_request,
            fake_db,
        )

    assert exc.value.status_code == 401


def test_database_error_sanitized(
    valid_request,
    fake_db,
    mock_validate,
    caplog,
):
    mock_validate.side_effect = SQLAlchemyError(
        "Synthetic sensitive database error"
    )

    with pytest.raises(HTTPException) as exc:

        get_current_auth(
            valid_request,
            fake_db,
        )

    assert exc.value.status_code == 503

    assert exc.value.detail == (
        "Authentication temporarily unavailable."
    )

    assert exc.value.headers["Retry-After"] == "3"

    assert (
        "Synthetic sensitive database error"
        not in caplog.text
    )


def test_missing_cookie_does_not_query_database(
    fake_db,
    mock_validate,
):
    with pytest.raises(HTTPException):

        get_current_auth(
            make_request(),
            fake_db,
        )

    mock_validate.assert_not_called()

    fake_db.begin.assert_not_called()


def test_authentication_transaction_closed(
    valid_request,
    fake_db,
    mock_validate,
):
    get_current_auth(
        valid_request,
        fake_db,
    )

    fake_db.begin.assert_called_once()

    transaction = fake_db.begin.return_value

    transaction.__enter__.assert_called_once()

    transaction.__exit__.assert_called_once_with(
        None,
        None,
        None,
    )


def test_authentication_failure_not_cached(
    fake_db,
    mock_validate,
):
    with pytest.raises(HTTPException) as exc:

        get_current_auth(
            make_request(),
            fake_db,
        )

    assert exc.value.headers["Cache-Control"] == (
        "no-store"
    )
