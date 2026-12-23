"""HTTP tests for the authentication router."""

import uuid

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.core.config import get_settings

from app.db.dependencies import get_db

from app.modules.auth.auth_service import (
    LoginResult,
    LoginStatus,
)

from app.modules.auth.schemas import (
    LoginResponse,
    UserResponse,
    RoleResponse,
)

from app.modules.auth.session_security import (
    generate_session_token,
    generate_csrf_token,
)


LOGIN_URL = "/api/v1/auth/login"

VALID_PAYLOAD = {
    "username": "owner",
    "password": "Synthetic Test Password 2026!",
}


@pytest.fixture
def client():

    def fake_db():
        yield MagicMock()

    app.dependency_overrides[get_db] = fake_db

    try:

        with TestClient(
            app,
            client=("127.0.0.1", 12345),
        ) as test_client:

            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def headers():
    return {
        "Origin": get_settings().AUTH_ALLOWED_ORIGIN,
    }


@pytest.fixture
def mock_auth(monkeypatch):

    service = MagicMock()

    monkeypatch.setattr(
        "app.modules.auth.router.authenticate_user",
        service,
    )

    return service


def assert_no_store(response):

    assert response.headers["cache-control"] == (
        "no-store"
    )

    assert response.headers["pragma"] == "no-cache"

    assert response.headers["expires"] == "0"


def test_login_registered_in_openapi(client):

    response = client.get("/openapi.json")

    assert LOGIN_URL in response.json()["paths"]


def test_missing_origin_rejected(
    client,
    mock_auth,
):
    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 403

    mock_auth.assert_not_called()

    assert_no_store(response)


def test_untrusted_origin_rejected(
    client,
    mock_auth,
):
    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers={
            "Origin": "https://evil.example"
        },
    )

    assert response.status_code == 403

    mock_auth.assert_not_called()

    assert_no_store(response)


def test_duplicate_origin_rejected(
    client,
    mock_auth,
    headers,
):
    origin = headers["Origin"]

    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers=[
            ("Origin", origin),
            ("Origin", origin),
        ],
    )

    assert response.status_code == 403

    mock_auth.assert_not_called()


def test_non_json_request_rejected(
    client,
    headers,
    mock_auth,
):
    response = client.post(
        LOGIN_URL,
        content="username=owner",
        headers={
            **headers,
            "Content-Type": "text/plain",
        },
    )

    assert response.status_code == 415

    mock_auth.assert_not_called()

    assert_no_store(response)


def test_oversized_request_rejected(
    client,
    headers,
    mock_auth,
):
    response = client.post(
        LOGIN_URL,
        content=b"x" * 8193,
        headers={
            **headers,
            "Content-Type": "application/json",
        },
    )

    assert response.status_code == 413

    mock_auth.assert_not_called()

    assert_no_store(response)


def test_missing_password_rejected(
    client,
    headers,
    mock_auth,
):
    response = client.post(
        LOGIN_URL,
        json={"username": "owner"},
        headers=headers,
    )

    assert response.status_code == 422

    assert response.json() == {
        "detail": "Invalid authentication request."
    }

    mock_auth.assert_not_called()

    assert_no_store(response)


def test_validation_error_does_not_expose_password(
    client,
    headers,
    mock_auth,
):
    secret = "synthetic-sensitive-value" * 20

    response = client.post(
        LOGIN_URL,
        json={
            "username": "owner",
            "password": secret,
        },
        headers=headers,
    )

    assert response.status_code == 422

    assert secret not in response.text

    assert "synthetic-sensitive-value" not in (
        response.text
    )

    mock_auth.assert_not_called()


def test_extra_field_error_does_not_expose_input(
    client,
    headers,
    mock_auth,
):
    response = client.post(
        LOGIN_URL,
        json={
            **VALID_PAYLOAD,
            "sensitive-field-name": "sensitive-value",
        },
        headers=headers,
    )

    assert response.status_code == 422

    assert "sensitive-field-name" not in response.text

    assert "sensitive-value" not in response.text

    mock_auth.assert_not_called()


def test_malformed_json_sanitized(
    client,
    headers,
    mock_auth,
):
    response = client.post(
        LOGIN_URL,
        content='{"password": "sensitive-value"',
        headers={
            **headers,
            "Content-Type": "application/json",
        },
    )

    assert response.status_code == 422

    assert "sensitive-value" not in response.text

    mock_auth.assert_not_called()

    assert_no_store(response)


def test_invalid_credentials(
    client,
    headers,
    mock_auth,
):
    mock_auth.return_value = LoginResult(
        status=LoginStatus.INVALID_CREDENTIALS,
    )

    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers=headers,
    )

    assert response.status_code == 401

    assert response.json() == {
        "detail": "Invalid username or password."
    }

    assert "set-cookie" not in response.headers

    assert_no_store(response)


def test_rate_limited_response(
    client,
    headers,
    mock_auth,
):
    mock_auth.return_value = LoginResult(
        status=LoginStatus.RATE_LIMITED,
        retry_after_seconds=120,
    )

    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers=headers,
    )

    assert response.status_code == 429

    assert response.headers["retry-after"] == "120"

    assert "set-cookie" not in response.headers

    assert_no_store(response)


def test_unavailable_response(
    client,
    headers,
    mock_auth,
):
    mock_auth.return_value = LoginResult(
        status=LoginStatus.UNAVAILABLE,
        retry_after_seconds=3,
    )

    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers=headers,
    )

    assert response.status_code == 503

    assert response.headers["retry-after"] == "3"

    assert "set-cookie" not in response.headers

    assert_no_store(response)


def test_successful_login(
    client,
    headers,
    mock_auth,
):
    now = datetime.now(timezone.utc)

    token = generate_session_token()

    csrf_token = generate_csrf_token()

    public_user = UserResponse(
        id=uuid.uuid4(),
        username="owner",
        full_name="Synthetic Owner",
        is_active=True,
        role=RoleResponse(
            id=uuid.uuid4(),
            code="OWNER",
            name="Owner",
        ),
        last_login_at=now,
    )

    mock_auth.return_value = LoginResult(
        status=LoginStatus.SUCCESS,
        session_token=token,
        response=LoginResponse(
            user=public_user,
            csrf_token=csrf_token,
            expires_at=now + timedelta(hours=12),
        ),
    )

    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers=headers,
    )

    assert response.status_code == 200

    assert response.json()["user"]["username"] == (
        "owner"
    )

    assert response.json()["csrf_token"] == csrf_token

    assert token not in response.text

    cookie_header = response.headers["set-cookie"]

    assert token in cookie_header

    assert "httponly" in cookie_header.lower()

    assert "samesite=lax" in cookie_header.lower()

    assert "domain=" not in cookie_header.lower()

    assert_no_store(response)

    mock_auth.assert_called_once()


def test_forwarded_ip_not_used(
    client,
    headers,
    mock_auth,
):
    mock_auth.return_value = LoginResult(
        status=LoginStatus.INVALID_CREDENTIALS,
    )

    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers={
            **headers,
            "X-Forwarded-For": "192.0.2.100",
        },
    )

    assert response.status_code == 401

    assert mock_auth.call_args.kwargs["client_ip"] == (
        "127.0.0.1"
    )


def test_runtime_resources_initialized(client):

    assert hasattr(
        app.state,
        "password_semaphore",
    )

    assert app.state.dummy_password_hash.startswith(
        "$argon2id$"
    )


def test_unexpected_error_sanitized(
    client,
    headers,
    mock_auth,
    caplog,
):
    mock_auth.side_effect = RuntimeError(
        "Synthetic sensitive exception message"
    )

    response = client.post(
        LOGIN_URL,
        json=VALID_PAYLOAD,
        headers=headers,
    )

    assert response.status_code == 500

    assert response.json() == {
        "detail": "Internal server error."
    }

    assert "Synthetic sensitive exception message" not in (
        response.text
    )

    assert "Synthetic sensitive exception message" not in (
        caplog.text
    )

    assert_no_store(response)


def test_auth_unknown_route_not_cached(client):

    response = client.get(
        "/api/v1/auth/unknown"
    )

    assert response.status_code == 404

    assert_no_store(response)


def test_health_endpoint_unaffected(client):

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"
