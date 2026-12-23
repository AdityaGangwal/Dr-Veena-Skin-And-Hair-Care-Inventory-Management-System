"""Tests for authenticated account endpoints."""

import uuid

from datetime import datetime, timedelta, timezone

from app.modules.auth.password_change_service import (
    PasswordChangeResult,
    PasswordChangeStatus,
)

from unittest.mock import MagicMock

from app.core.config import get_settings

from app.db.dependencies import get_db

from app.modules.auth.cookies import (
    get_session_cookie_name,
)

from app.modules.auth.schemas import (
    SessionListResponse,
    SessionResponse,
)

from app.modules.auth import router as auth_router_module

import pytest

from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.main import app

from app.modules.auth.context import AuthContext

from app.modules.auth.dependencies import (
    get_current_auth,
    unauthorized,
)

from app.modules.auth.mappers import (
    to_user_response,
)

from app.modules.auth.session_security import (
    generate_csrf_token,
)


@pytest.fixture
def auth_context():

    now = datetime.now(timezone.utc)

    return AuthContext(
        user_id=uuid.uuid4(),
        username="synthetic_owner",
        full_name="Synthetic Owner",
        role_id=uuid.uuid4(),
        role_code="OWNER",
        role_name="Owner",
        session_id=uuid.uuid4(),
        csrf_token=generate_csrf_token(),
        expires_at=now + timedelta(hours=12),
        last_login_at=now,
    )


@pytest.fixture
def client():

    try:

        with TestClient(app) as test_client:

            yield test_client

    finally:

        app.dependency_overrides.pop(
            get_current_auth,
            None,
        )


@pytest.fixture
def authenticated_client(
    client,
    auth_context,
):

    app.dependency_overrides[
        get_current_auth
    ] = lambda: auth_context

    return client


def test_user_response_mapper(auth_context):

    result = to_user_response(auth_context)

    assert result.id == auth_context.user_id

    assert result.username == auth_context.username

    assert result.full_name == auth_context.full_name

    assert result.is_active is True

    assert result.role.id == auth_context.role_id

    assert result.role.code == auth_context.role_code

    assert result.role.name == auth_context.role_name

    assert result.last_login_at == (
        auth_context.last_login_at
    )


def test_me_success(
    authenticated_client,
    auth_context,
):

    response = authenticated_client.get(
        "/api/v1/auth/me"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(
        auth_context.user_id
    )

    assert data["username"] == (
        auth_context.username
    )

    assert data["full_name"] == (
        auth_context.full_name
    )

    assert data["is_active"] is True

    assert data["role"]["code"] == "OWNER"

    assert data["last_login_at"] is not None


def test_me_excludes_sensitive_fields(
    authenticated_client,
    auth_context,
):

    response = authenticated_client.get(
        "/api/v1/auth/me"
    )

    assert response.status_code == 200

    data = response.json()

    assert set(data) == {
        "id",
        "username",
        "full_name",
        "is_active",
        "role",
        "last_login_at",
    }

    assert "password" not in data

    assert "password_hash" not in data

    assert "session_id" not in data

    assert "csrf_token" not in data

    assert "session_token" not in data

    assert auth_context.csrf_token not in (
        response.text
    )


def test_me_no_store(
    authenticated_client,
):

    response = authenticated_client.get(
        "/api/v1/auth/me"
    )

    assert response.status_code == 200

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    assert response.headers["Pragma"] == (
        "no-cache"
    )

    assert response.headers["Expires"] == "0"


def test_csrf_success(
    authenticated_client,
    auth_context,
):

    response = authenticated_client.get(
        "/api/v1/auth/csrf"
    )

    assert response.status_code == 200

    assert response.json() == {
        "csrf_token": auth_context.csrf_token,
    }

    assert len(
        response.json()["csrf_token"]
    ) == 43


def test_csrf_token_remains_stable(
    authenticated_client,
):

    first = authenticated_client.get(
        "/api/v1/auth/csrf"
    )

    second = authenticated_client.get(
        "/api/v1/auth/csrf"
    )

    assert first.status_code == 200

    assert second.status_code == 200

    assert first.json() == second.json()


def test_csrf_no_store(
    authenticated_client,
):

    response = authenticated_client.get(
        "/api/v1/auth/csrf"
    )

    assert response.status_code == 200

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    assert response.headers["Pragma"] == (
        "no-cache"
    )

    assert response.headers["Expires"] == "0"


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/auth/me",
        "/api/v1/auth/csrf",
    ],
)
def test_missing_authentication(client, path):

    response = client.get(path)

    assert response.status_code == 401

    assert response.json() == {
        "detail": "Authentication required.",
    }

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/auth/me",
        "/api/v1/auth/csrf",
    ],
)
def test_invalid_session(client, path):

    def reject_authentication():

        raise unauthorized()

    app.dependency_overrides[
        get_current_auth
    ] = reject_authentication

    response = client.get(path)

    assert response.status_code == 401


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/auth/me",
        "/api/v1/auth/csrf",
    ],
)
def test_authentication_unavailable(
    client,
    path,
):

    def unavailable():

        raise HTTPException(
            status_code=503,
            detail=(
                "Authentication temporarily unavailable."
            ),
            headers={
                "Retry-After": "3",
            },
        )

    app.dependency_overrides[
        get_current_auth
    ] = unavailable

    response = client.get(path)

    assert response.status_code == 503

    assert response.headers["Retry-After"] == "3"

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/auth/me",
        "/api/v1/auth/csrf",
    ],
)
def test_read_endpoint_does_not_set_cookie(
    authenticated_client,
    path,
):

    response = authenticated_client.get(path)

    assert response.status_code == 200

    assert "set-cookie" not in response.headers


def test_account_endpoints_in_openapi(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "/api/v1/auth/me" in paths

    assert "/api/v1/auth/csrf" in paths

@pytest.fixture
def logout_db():

    db = MagicMock()

    def override_db():

        yield db

    app.dependency_overrides[get_db] = override_db

    try:

        yield db

    finally:

        app.dependency_overrides.pop(
            get_db,
            None,
        )


@pytest.mark.parametrize(
    "path, service_name, message",
    [
        (
            "/api/v1/auth/logout",
            "logout_current_session",
            "Logged out successfully.",
        ),
        (
            "/api/v1/auth/logout-all",
            "logout_all_sessions",
            "Logged out from all devices.",
        ),
    ],
)
def test_logout_success(
    client,
    logout_db,
    monkeypatch,
    path,
    service_name,
    message,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        service_name,
        service,
    )

    response = client.post(
        path,
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "message": message,
    }

    service.assert_called_once()

    assert service.call_args.args[0] is logout_db

    cookie_header = response.headers[
        "set-cookie"
    ]

    cookie_name = get_session_cookie_name(
        get_settings()
    )

    assert cookie_header.startswith(
        f"{cookie_name}="
    )

    assert "Max-Age=0" in cookie_header

    assert "Path=/" in cookie_header

    assert "httponly" in cookie_header.lower()

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


@pytest.mark.parametrize(
    "path, service_name",
    [
        (
            "/api/v1/auth/logout",
            "logout_current_session",
        ),
        (
            "/api/v1/auth/logout-all",
            "logout_all_sessions",
        ),
    ],
)
@pytest.mark.parametrize(
    "status_code",
    [401, 403, 503],
)
def test_logout_failure_does_not_clear_cookie(
    client,
    logout_db,
    monkeypatch,
    path,
    service_name,
    status_code,
):

    service = MagicMock(
        side_effect=HTTPException(
            status_code=status_code,
            detail="Synthetic logout failure.",
        )
    )

    monkeypatch.setattr(
        auth_router_module,
        service_name,
        service,
    )

    response = client.post(
        path,
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == status_code

    assert "set-cookie" not in response.headers

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/auth/logout",
        "/api/v1/auth/logout-all",
    ],
)
def test_logout_requires_trusted_origin(
    client,
    logout_db,
    monkeypatch,
    path,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        "logout_current_session",
        service,
    )

    monkeypatch.setattr(
        auth_router_module,
        "logout_all_sessions",
        service,
    )

    response = client.post(
        path,
        headers={
            "Origin": "https://evil.example",
        },
    )

    assert response.status_code == 403

    service.assert_not_called()


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/auth/logout",
        "/api/v1/auth/logout-all",
    ],
)
def test_logout_not_allowed_via_get(
    client,
    path,
):

    response = client.get(path)

    assert response.status_code == 405

def test_get_sessions_success(
    client,
    logout_db,
    monkeypatch,
):

    now = datetime.now(timezone.utc)

    session_id = uuid.uuid4()

    result = SessionListResponse(
        sessions=[
            SessionResponse(
                id=session_id,
                ip_address="192.0.2.10",
                user_agent="Synthetic browser",
                created_at=now,
                last_activity_at=now,
                expires_at=now + timedelta(hours=12),
                is_current=True,
            )
        ],
    )

    service = MagicMock(return_value=result)

    monkeypatch.setattr(
        auth_router_module,
        "get_account_sessions",
        service,
    )

    response = client.get(
        "/api/v1/auth/sessions"
    )

    assert response.status_code == 200

    sessions = response.json()["sessions"]

    assert len(sessions) == 1

    assert sessions[0]["id"] == str(session_id)

    assert sessions[0]["is_current"] is True

    assert "token_hash" not in sessions[0]

    assert "csrf_token" not in sessions[0]

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    assert "set-cookie" not in response.headers

    service.assert_called_once()


@pytest.mark.parametrize(
    "status_code",
    [401, 503],
)
def test_get_sessions_failure(
    client,
    logout_db,
    monkeypatch,
    status_code,
):

    monkeypatch.setattr(
        auth_router_module,
        "get_account_sessions",
        MagicMock(
            side_effect=HTTPException(
                status_code=status_code,
                detail="Synthetic failure.",
            )
        ),
    )

    response = client.get(
        "/api/v1/auth/sessions"
    )

    assert response.status_code == status_code

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


@pytest.mark.parametrize(
    "is_current",
    [True, False],
)
def test_delete_session_success(
    client,
    logout_db,
    monkeypatch,
    is_current,
):

    session_id = uuid.uuid4()

    service = MagicMock(
        return_value=is_current
    )

    monkeypatch.setattr(
        auth_router_module,
        "revoke_account_session",
        service,
    )

    response = client.delete(
        f"/api/v1/auth/sessions/{session_id}",
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "message": "Session revoked successfully.",
    }

    service.assert_called_once()

    assert service.call_args.args[0] is logout_db

    assert service.call_args.args[2] == session_id

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    if is_current:

        assert "Max-Age=0" in (
            response.headers["set-cookie"]
        )

    else:

        assert "set-cookie" not in response.headers


@pytest.mark.parametrize(
    "status_code",
    [401, 403, 404, 503],
)
def test_delete_session_failure(
    client,
    logout_db,
    monkeypatch,
    status_code,
):

    monkeypatch.setattr(
        auth_router_module,
        "revoke_account_session",
        MagicMock(
            side_effect=HTTPException(
                status_code=status_code,
                detail="Synthetic failure.",
            )
        ),
    )

    response = client.delete(
        f"/api/v1/auth/sessions/{uuid.uuid4()}",
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == status_code

    assert "set-cookie" not in response.headers

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


def test_delete_session_invalid_uuid(
    client,
    logout_db,
    monkeypatch,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        "revoke_account_session",
        service,
    )

    response = client.delete(
        "/api/v1/auth/sessions/not-a-uuid",
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == 422

    service.assert_not_called()


def test_delete_session_untrusted_origin(
    client,
    logout_db,
    monkeypatch,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        "revoke_account_session",
        service,
    )

    response = client.delete(
        f"/api/v1/auth/sessions/{uuid.uuid4()}",
        headers={
            "Origin": "https://evil.example",
        },
    )

    assert response.status_code == 403

    service.assert_not_called()


def test_session_endpoints_in_openapi(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "get" in (
        paths["/api/v1/auth/sessions"]
    )

    assert "delete" in (
        paths["/api/v1/auth/sessions/{session_id}"]
    )


@pytest.fixture
def password_change_body():

    return {
        "current_password": "SyntheticOldPassword!",
        "new_password": "SyntheticNewPassword!",
    }


def test_change_password_success(
    client,
    logout_db,
    monkeypatch,
    password_change_body,
):

    service = MagicMock(
        return_value=PasswordChangeResult(
            status=PasswordChangeStatus.SUCCESS,
        )
    )

    monkeypatch.setattr(
        auth_router_module,
        "change_account_password",
        service,
    )

    response = client.post(
        "/api/v1/auth/change-password",
        json=password_change_body,
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "message": (
            "Password changed successfully. "
            "Please log in again."
        )
    }

    assert "Max-Age=0" in (
        response.headers["set-cookie"]
    )

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    service.assert_called_once()

    assert service.call_args.args[0] is logout_db

    assert (
        service.call_args.kwargs["semaphore"]
        is client.app.state.password_semaphore
    )


@pytest.mark.parametrize(
    "status,http_status,retry",
    [
        (
            PasswordChangeStatus.INVALID_PASSWORD,
            400,
            0,
        ),
        (
            PasswordChangeStatus.RATE_LIMITED,
            429,
            120,
        ),
        (
            PasswordChangeStatus.UNAVAILABLE,
            503,
            3,
        ),
    ],
)
def test_change_password_failure(
    client,
    logout_db,
    monkeypatch,
    password_change_body,
    status,
    http_status,
    retry,
):

    monkeypatch.setattr(
        auth_router_module,
        "change_account_password",
        MagicMock(
            return_value=PasswordChangeResult(
                status=status,
                retry_after_seconds=retry,
            )
        ),
    )

    response = client.post(
        "/api/v1/auth/change-password",
        json=password_change_body,
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == http_status

    assert "set-cookie" not in response.headers

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    if retry:

        assert response.headers["Retry-After"] == (
            str(retry)
        )


@pytest.mark.parametrize(
    "new_password",
    [
        "short",
        "SyntheticOldPassword!",
        "passwordpassword",
    ],
)
def test_change_password_invalid_payload(
    client,
    logout_db,
    monkeypatch,
    password_change_body,
    new_password,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        "change_account_password",
        service,
    )

    password_change_body["new_password"] = (
        new_password
    )

    response = client.post(
        "/api/v1/auth/change-password",
        json=password_change_body,
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == 422

    assert password_change_body[
        "current_password"
    ] not in response.text

    assert new_password not in response.text

    service.assert_not_called()


@pytest.mark.parametrize(
    "status",
    [401, 403],
)
def test_change_password_auth_failure(
    client,
    logout_db,
    monkeypatch,
    password_change_body,
    status,
):

    monkeypatch.setattr(
        auth_router_module,
        "change_account_password",
        MagicMock(
            side_effect=HTTPException(
                status_code=status,
                detail="Synthetic rejection.",
            )
        ),
    )

    response = client.post(
        "/api/v1/auth/change-password",
        json=password_change_body,
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == status

    assert "set-cookie" not in response.headers


def test_change_password_untrusted_origin(
    client,
    logout_db,
    monkeypatch,
    password_change_body,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        "change_account_password",
        service,
    )

    response = client.post(
        "/api/v1/auth/change-password",
        json=password_change_body,
        headers={
            "Origin": "https://evil.example",
        },
    )

    assert response.status_code == 403

    service.assert_not_called()


def test_change_password_in_openapi(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    assert "post" in response.json()["paths"][
        "/api/v1/auth/change-password"
    ]


def test_update_activity_success(
    client,
    logout_db,
    monkeypatch,
):

    service = MagicMock(
        return_value=None
    )

    monkeypatch.setattr(
        auth_router_module,
        "update_account_activity",
        service,
    )

    response = client.post(
        "/api/v1/auth/activity",
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "message": "Session activity acknowledged.",
    }

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    assert "set-cookie" not in response.headers

    service.assert_called_once()

    assert service.call_args.args[0] is logout_db


@pytest.mark.parametrize(
    "status",
    [401, 403, 503],
)
def test_update_activity_failure(
    client,
    logout_db,
    monkeypatch,
    status,
):

    monkeypatch.setattr(
        auth_router_module,
        "update_account_activity",
        MagicMock(
            side_effect=HTTPException(
                status_code=status,
                detail="Synthetic rejection.",
            )
        ),
    )

    response = client.post(
        "/api/v1/auth/activity",
        headers={
            "Origin": (
                get_settings().AUTH_ALLOWED_ORIGIN
            ),
        },
    )

    assert response.status_code == status

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    assert "set-cookie" not in response.headers


def test_update_activity_untrusted_origin(
    client,
    logout_db,
    monkeypatch,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        "update_account_activity",
        service,
    )

    response = client.post(
        "/api/v1/auth/activity",
        headers={
            "Origin": "https://evil.example",
        },
    )

    assert response.status_code == 403

    service.assert_not_called()


def test_update_activity_missing_origin(
    client,
    logout_db,
    monkeypatch,
):

    service = MagicMock()

    monkeypatch.setattr(
        auth_router_module,
        "update_account_activity",
        service,
    )

    response = client.post(
        "/api/v1/auth/activity"
    )

    assert response.status_code == 403

    service.assert_not_called()


def test_update_activity_get_not_allowed(client):

    response = client.get(
        "/api/v1/auth/activity"
    )

    assert response.status_code == 405


def test_update_activity_in_openapi(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "post" in paths[
        "/api/v1/auth/activity"
    ]
