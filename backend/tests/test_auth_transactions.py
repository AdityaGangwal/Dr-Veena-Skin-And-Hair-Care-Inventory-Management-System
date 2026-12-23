"""Tests for protected authentication transactions."""

import uuid

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.modules.auth.transactions import (
    authenticated_transaction,
)

from fastapi import HTTPException, Request

from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings

from app.modules.auth.context import AuthContext

from app.modules.auth.cookies import (
    get_session_cookie_name,
)

from app.modules.auth.csrf import (
    get_csrf_auth,
)

from app.modules.auth.roles import RoleCode

from app.modules.auth.session_security import (
    generate_session_token,
    generate_csrf_token,
)

from app.modules.auth.transactions import (
    authorized_transaction,
)


@pytest.fixture
def now():

    return datetime.now(timezone.utc)


@pytest.fixture
def token():

    return generate_session_token()


@pytest.fixture
def csrf_token():

    return generate_csrf_token()


@pytest.fixture
def fake_session(now, csrf_token):

    role = SimpleNamespace(
        id=uuid.uuid4(),
        code="OWNER",
        name="Owner",
    )

    user = SimpleNamespace(
    id=uuid.uuid4(),
    username="synthetic_owner",
    full_name="Synthetic Owner",
    is_active=True,
    role=role,
    last_login_at=None,
    )

    return SimpleNamespace(
        id=uuid.uuid4(),
        user=user,
        csrf_token=csrf_token,
        last_activity_at=(
            now - timedelta(minutes=5)
        ),
        expires_at=(
            now + timedelta(hours=10)
        ),
    )


@pytest.fixture
def auth_context(fake_session):

    user = fake_session.user

    return AuthContext(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        role_id=user.role.id,
        role_code=user.role.code,
        role_name=user.role.name,
        session_id=fake_session.id,
        csrf_token=fake_session.csrf_token,
        expires_at=fake_session.expires_at,
    )


@pytest.fixture
def make_request(token, csrf_token):

    settings = get_settings()

    cookie_name = get_session_cookie_name(
        settings
    )

    def factory(
        *,
        method="POST",
        origin=settings.AUTH_ALLOWED_ORIGIN,
        csrf=csrf_token,
        include_cookie=True,
        duplicate_csrf=False,
    ):

        headers = []

        if origin is not None:

            headers.append(
                (b"origin", origin.encode("ascii"))
            )

        if include_cookie:

            headers.append((
                b"cookie",
                f"{cookie_name}={token}".encode(
                    "ascii"
                ),
            ))

        if csrf is not None:

            headers.append((
                b"x-csrf-token",
                csrf.encode("ascii"),
            ))

            if duplicate_csrf:

                headers.append((
                    b"x-csrf-token",
                    csrf.encode("ascii"),
                ))

        return Request({
            "type": "http",
            "method": method,
            "path": "/protected",
            "headers": headers,
        })

    return factory


@pytest.fixture
def fake_db():

    db = MagicMock()

    db.in_transaction.return_value = False

    db.begin.return_value.__enter__.return_value = db

    db.begin.return_value.__exit__.return_value = False

    return db


@pytest.fixture
def mock_validate(
    monkeypatch,
    fake_session,
    now,
):

    service = MagicMock(
        return_value=fake_session
    )

    monkeypatch.setattr(
        "app.modules.auth.transactions.validate_session",
        service,
    )

    monkeypatch.setattr(
        "app.modules.auth.transactions.utc_now",
        lambda: now,
    )

    return service


def test_valid_csrf_dependency(
    make_request,
    auth_context,
):

    result = get_csrf_auth(
        make_request(),
        auth_context,
    )

    assert result is auth_context


@pytest.mark.parametrize(
    "csrf",
    [None, "invalid", "a" * 43],
)
def test_invalid_csrf_dependency(
    make_request,
    auth_context,
    csrf,
):

    with pytest.raises(HTTPException) as exc:

        get_csrf_auth(
            make_request(csrf=csrf),
            auth_context,
        )

    assert exc.value.status_code == 403


def test_duplicate_csrf_dependency(
    make_request,
    auth_context,
):

    with pytest.raises(HTTPException) as exc:

        get_csrf_auth(
            make_request(duplicate_csrf=True),
            auth_context,
        )

    assert exc.value.status_code == 403


@pytest.mark.parametrize(
    "method",
    ["GET", "HEAD", "OPTIONS"],
)
def test_safe_method_rejected(
    make_request,
    auth_context,
    method,
):

    with pytest.raises(HTTPException) as exc:

        get_csrf_auth(
            make_request(method=method),
            auth_context,
        )

    assert exc.value.status_code == 405


def test_authorized_transaction_success(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
    token,
):

    with authorized_transaction(
        fake_db,
        make_request(),
        RoleCode.OWNER,
    ) as auth:

        assert auth.user_id == fake_session.user.id

        assert auth.session_id == fake_session.id

        assert auth.role_code == "OWNER"

    mock_validate.assert_called_once_with(
        fake_db,
        token,
        touch=False,
    )

    fake_db.begin.assert_called_once()

    fake_db.begin.return_value.__exit__.assert_called_once_with(
        None,
        None,
        None,
    )


@pytest.mark.parametrize(
    "origin",
    [None, "https://evil.example"],
)
def test_untrusted_origin_rejected(
    fake_db,
    make_request,
    mock_validate,
    origin,
):

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(origin=origin),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    assert exc.value.status_code == 403

    fake_db.begin.assert_not_called()

    mock_validate.assert_not_called()


def test_missing_cookie_rejected(
    fake_db,
    make_request,
    mock_validate,
):

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(include_cookie=False),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    assert exc.value.status_code == 401

    fake_db.begin.assert_not_called()


def test_invalid_session_rejected(
    fake_db,
    make_request,
    mock_validate,
):

    mock_validate.return_value = None

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    assert exc.value.status_code == 401

    fake_db.flush.assert_not_called()


def test_wrong_role_rejected(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
):

    fake_session.user.role.code = "VIEWER"

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    assert exc.value.status_code == 403

    fake_db.flush.assert_not_called()


def test_multiple_roles_allowed(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
):

    fake_session.user.role.code = "ACCOUNTANT"

    with authorized_transaction(
        fake_db,
        make_request(),
        RoleCode.OWNER,
        RoleCode.ACCOUNTANT,
    ) as auth:

        assert auth.role_code == "ACCOUNTANT"


def test_invalid_csrf_does_not_touch_session(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
):

    original_activity = fake_session.last_activity_at

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(csrf="invalid"),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    assert exc.value.status_code == 403

    assert (
        fake_session.last_activity_at
        == original_activity
    )

    fake_db.flush.assert_not_called()


def test_activity_updated_when_due(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
    now,
):

    with authorized_transaction(
        fake_db,
        make_request(),
        RoleCode.OWNER,
    ):
        pass

    assert fake_session.last_activity_at == now

    fake_db.flush.assert_called_once()


def test_activity_not_updated_too_frequently(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
    now,
):

    fake_session.last_activity_at = (
        now - timedelta(seconds=30)
    )

    original_activity = fake_session.last_activity_at

    with authorized_transaction(
        fake_db,
        make_request(),
        RoleCode.OWNER,
    ):
        pass

    assert (
        fake_session.last_activity_at
        == original_activity
    )

    fake_db.flush.assert_not_called()


def test_activity_update_can_be_disabled(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
):

    original_activity = fake_session.last_activity_at

    with authorized_transaction(
        fake_db,
        make_request(),
        RoleCode.OWNER,
        touch=False,
    ):
        pass

    assert (
        fake_session.last_activity_at
        == original_activity
    )

    fake_db.flush.assert_not_called()


@pytest.mark.parametrize(
    "expiry_type",
    ["idle", "absolute"],
)
def test_expired_session_cannot_be_refreshed(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
    now,
    expiry_type,
):

    if expiry_type == "idle":

        fake_session.last_activity_at = (
            now - timedelta(minutes=30)
        )

    else:

        fake_session.expires_at = now

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    assert exc.value.status_code == 401

    fake_db.flush.assert_not_called()


def test_existing_transaction_rejected(
    fake_db,
    make_request,
    mock_validate,
):

    fake_db.in_transaction.return_value = True

    with pytest.raises(RuntimeError):

        with authorized_transaction(
            fake_db,
            make_request(),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    fake_db.begin.assert_not_called()

    mock_validate.assert_not_called()


def test_empty_roles_rejected(
    fake_db,
    make_request,
):

    with pytest.raises(ValueError):

        with authorized_transaction(
            fake_db,
            make_request(),
        ):
            pytest.fail("Operation must not execute.")


def test_invalid_role_configuration_rejected(
    fake_db,
    make_request,
):

    with pytest.raises(ValueError):

        with authorized_transaction(
            fake_db,
            make_request(),
            "OWNER",
        ):
            pytest.fail("Operation must not execute.")


def test_business_exception_exits_transaction(
    fake_db,
    make_request,
    mock_validate,
):

    with pytest.raises(ValueError):

        with authorized_transaction(
            fake_db,
            make_request(),
            RoleCode.OWNER,
        ):

            raise ValueError(
                "Synthetic business failure"
            )

    exit_args = (
        fake_db.begin.return_value
        .__exit__.call_args.args
    )

    assert exit_args[0] is ValueError


def test_database_error_sanitized(
    fake_db,
    make_request,
    mock_validate,
    caplog,
):

    mock_validate.side_effect = SQLAlchemyError(
        "Synthetic sensitive database error"
    )

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(),
            RoleCode.OWNER,
        ):
            pytest.fail("Operation must not execute.")

    assert exc.value.status_code == 503

    assert exc.value.detail == (
        "Operation temporarily unavailable."
    )

    assert (
        "Synthetic sensitive database error"
        not in caplog.text
    )


def test_commit_failure_not_reported_as_success(
    fake_db,
    make_request,
    mock_validate,
):

    fake_db.begin.return_value.__exit__.side_effect = (
        SQLAlchemyError("Synthetic commit failure")
    )

    with pytest.raises(HTTPException) as exc:

        with authorized_transaction(
            fake_db,
            make_request(),
            RoleCode.OWNER,
        ):
            pass

    assert exc.value.status_code == 503


@pytest.mark.parametrize(
    "role_code",
    ["OWNER", "VIEWER", "UNKNOWN_ROLE"],
)
def test_authenticated_transaction_any_role(
    fake_db,
    make_request,
    fake_session,
    mock_validate,
    role_code,
):

    fake_session.user.role.code = role_code

    with authenticated_transaction(
        fake_db,
        make_request(),
        touch=False,
    ) as auth:

        assert auth.role_code == role_code

    fake_db.flush.assert_not_called()


def test_authenticated_transaction_requires_session(
    fake_db,
    make_request,
    mock_validate,
):

    mock_validate.return_value = None

    with pytest.raises(HTTPException) as exc:

        with authenticated_transaction(
            fake_db,
            make_request(),
        ):

            pytest.fail(
                "Operation must not execute."
            )

    assert exc.value.status_code == 401


def test_authenticated_transaction_requires_csrf(
    fake_db,
    make_request,
    mock_validate,
):

    with pytest.raises(HTTPException) as exc:

        with authenticated_transaction(
            fake_db,
            make_request(csrf=None),
        ):

            pytest.fail(
                "Operation must not execute."
            )

    assert exc.value.status_code == 403

    fake_db.flush.assert_not_called()


def test_authenticated_transaction_requires_origin(
    fake_db,
    make_request,
    mock_validate,
):

    with pytest.raises(HTTPException) as exc:

        with authenticated_transaction(
            fake_db,
            make_request(
                origin="https://evil.example"
            ),
        ):

            pytest.fail(
                "Operation must not execute."
            )

    assert exc.value.status_code == 403

    mock_validate.assert_not_called()


def test_authenticated_transaction_no_cookie(
    fake_db,
    make_request,
    mock_validate,
):

    with pytest.raises(HTTPException) as exc:

        with authenticated_transaction(
            fake_db,
            make_request(
                include_cookie=False
            ),
        ):

            pytest.fail(
                "Operation must not execute."
            )

    assert exc.value.status_code == 401

    mock_validate.assert_not_called()
