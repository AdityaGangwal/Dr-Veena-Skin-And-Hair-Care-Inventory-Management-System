import uuid

from datetime import datetime, timedelta, timezone
from ipaddress import ip_address
from types import SimpleNamespace

import pytest

from pydantic import ValidationError

from app.modules.auth.schemas import (
    LoginRequest,
    ChangePasswordRequest,
    RoleResponse,
    UserResponse,
    LoginResponse,
    CsrfResponse,
    SessionResponse,
    SessionListResponse,
    MessageResponse,
)

from app.modules.auth.session_security import (
    generate_csrf_token,
)


PASSWORD = "Synthetic Test Password 2026!"
NEW_PASSWORD = "Another Synthetic Password 2026!"

NOW = datetime(
    2026, 12, 15, 9, 0,
    tzinfo=timezone.utc,
)


@pytest.fixture
def user_object():
    return SimpleNamespace(
        id=uuid.uuid4(),
        username="owner",
        full_name="Test Owner",
        is_active=True,
        password_hash="synthetic-secret-hash",
        last_login_at=NOW,
        password_changed_at=NOW,
        created_at=NOW,
        updated_at=NOW,
        role=SimpleNamespace(
            id=uuid.uuid4(),
            code="OWNER",
            name="Business Owner",
            description="Internal role description",
        ),
    )


@pytest.fixture
def session_data():
    return {
        "id": uuid.uuid4(),
        "ip_address": "127.0.0.1",
        "user_agent": "Test browser",
        "created_at": NOW,
        "last_activity_at": NOW,
        "expires_at": NOW + timedelta(hours=12),
        "is_current": True,
    }


def test_valid_login_request():
    request = LoginRequest(
        username="owner",
        password=PASSWORD,
    )

    assert request.username == "owner"
    assert request.password.get_secret_value() == PASSWORD


def test_username_normalized():
    request = LoginRequest(
        username="  OWNER.Admin  ",
        password=PASSWORD,
    )

    assert request.username == "owner.admin"


@pytest.mark.parametrize(
    "username",
    [
        "",
        "ab",
        "a" * 51,
        "_owner",
        "owner@123",
        "owner admin",
        "उपयोगकर्ता",
        "a" * 257,
    ],
)
def test_invalid_username_rejected(username):
    with pytest.raises(ValidationError):
        LoginRequest(
            username=username,
            password=PASSWORD,
        )


def test_numeric_username_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            username=12345,
            password=PASSWORD,
        )


def test_numeric_password_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="owner",
            password=12345,
        )


def test_empty_password_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="owner",
            password="",
        )


def test_oversized_password_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="owner",
            password="a" * 129,
        )


def test_legacy_short_password_allowed():
    request = LoginRequest(
        username="owner",
        password="old-pass",
    )

    assert request.password.get_secret_value() == "old-pass"


def test_login_does_not_apply_blocklist():
    request = LoginRequest(
        username="owner",
        password="passwordpassword",
    )

    assert request.password.get_secret_value() == (
        "passwordpassword"
    )


def test_password_whitespace_preserved():
    password = "  Synthetic Password 2026  "

    request = LoginRequest(
        username="owner",
        password=password,
    )

    assert request.password.get_secret_value() == password


def test_password_masked_in_representation():
    request = LoginRequest(
        username="owner",
        password=PASSWORD,
    )

    assert PASSWORD not in repr(request)
    assert PASSWORD not in str(request)


def test_password_masked_in_json():
    request = LoginRequest(
        username="owner",
        password=PASSWORD,
    )

    assert PASSWORD not in request.model_dump_json()


def test_invalid_password_encoding_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="owner",
            password="\ud800",
        )


def test_extra_login_fields_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="owner",
            password=PASSWORD,
            role="OWNER",
        )


def test_valid_password_change():
    request = ChangePasswordRequest(
        current_password=PASSWORD,
        new_password=NEW_PASSWORD,
    )

    assert (
        request.new_password.get_secret_value()
        == NEW_PASSWORD
    )


def test_short_new_password_rejected():
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password=PASSWORD,
            new_password="short",
        )


def test_common_new_password_rejected():
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password=PASSWORD,
            new_password="passwordpassword",
        )


def test_same_password_change_rejected():
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password=PASSWORD,
            new_password=PASSWORD,
        )


def test_legacy_current_password_allowed():
    request = ChangePasswordRequest(
        current_password="old-pass",
        new_password=NEW_PASSWORD,
    )

    assert (
        request.current_password.get_secret_value()
        == "old-pass"
    )


def test_password_change_extra_fields_rejected():
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password=PASSWORD,
            new_password=NEW_PASSWORD,
            user_id=str(uuid.uuid4()),
        )


def test_role_response_from_attributes(user_object):
    role = RoleResponse.model_validate(
        user_object.role
    )

    assert role.code == "OWNER"
    assert "description" not in role.model_dump()


def test_user_response_from_attributes(user_object):
    user = UserResponse.model_validate(user_object)

    assert user.username == "owner"
    assert user.role.code == "OWNER"


def test_user_response_excludes_sensitive_fields(user_object):
    user = UserResponse.model_validate(user_object)

    data = user.model_dump()

    assert set(data) == {
        "id",
        "username",
        "full_name",
        "is_active",
        "role",
        "last_login_at",
    }

    assert "synthetic-secret-hash" not in user.model_dump_json()


def test_login_response_excludes_session_token(user_object):
    user = UserResponse.model_validate(user_object)

    response = LoginResponse(
        user=user,
        csrf_token=generate_csrf_token(),
        expires_at=NOW + timedelta(hours=12),
    )

    assert set(response.model_dump()) == {
        "user",
        "csrf_token",
        "expires_at",
    }


def test_login_response_csrf_not_in_repr(user_object):
    token = generate_csrf_token()

    response = LoginResponse(
        user=UserResponse.model_validate(user_object),
        csrf_token=token,
        expires_at=NOW + timedelta(hours=12),
    )

    assert token not in repr(response)
    assert response.model_dump()["csrf_token"] == token


def test_valid_csrf_response():
    token = generate_csrf_token()

    response = CsrfResponse(csrf_token=token)

    assert response.csrf_token == token


@pytest.mark.parametrize(
    "token",
    [
        "invalid",
        "!" * 43,
        "a" * 44,
    ],
)
def test_invalid_csrf_response_rejected(token):
    with pytest.raises(ValidationError):
        CsrfResponse(csrf_token=token)


def test_session_response(session_data):
    response = SessionResponse(**session_data)

    assert response.is_current is True
    assert response.ip_address == "127.0.0.1"


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "::1",
    ],
)
def test_session_ip_address_serialization(
    session_data,
    address,
):
    session_data["ip_address"] = ip_address(address)

    response = SessionResponse(**session_data)

    assert response.ip_address == address


def test_session_response_excludes_credentials(session_data):
    session = SimpleNamespace(
        **session_data,
        token_hash="synthetic-token-hash",
        csrf_token="synthetic-csrf-token",
    )

    response = SessionResponse.model_validate(session)

    assert "token_hash" not in response.model_dump()
    assert "csrf_token" not in response.model_dump()
    assert "token" not in response.model_dump()


def test_session_list_response(session_data):
    response = SessionListResponse(
        sessions=[
            SessionResponse(**session_data)
        ]
    )

    assert len(response.sessions) == 1


def test_empty_session_list():
    response = SessionListResponse(sessions=[])

    assert response.sessions == []


def test_message_response():
    response = MessageResponse(
        message="Logged out successfully."
    )

    assert response.message == "Logged out successfully."

def test_unicode_ascii_confusable_username_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="\u212Aowner",
            password=PASSWORD,
        )

