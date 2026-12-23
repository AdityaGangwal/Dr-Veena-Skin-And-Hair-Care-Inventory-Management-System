"""Request and response schemas for authentication."""

import re
import uuid

from datetime import datetime
from ipaddress import IPv4Address, IPv6Address

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    field_validator,
    model_validator,
)

from app.modules.auth.security import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
    validate_password,
)

from app.modules.auth.session_security import (
    SESSION_TOKEN_LENGTH,
)


USERNAME_PATTERN = re.compile(
    r"[a-z0-9][a-z0-9_.-]{2,49}"
)

MAX_RAW_USERNAME_LENGTH = 256


def normalize_username(username: str) -> str:
    """Normalize and validate a username."""

    if (
        not isinstance(username, str)
        or len(username) > MAX_RAW_USERNAME_LENGTH
        or not username.isascii()
    ):
        raise ValueError("Invalid username.")

    normalized = username.strip().lower()

    if USERNAME_PATTERN.fullmatch(normalized) is None:
        raise ValueError("Invalid username.")

    return normalized


def validate_password_input(password: SecretStr) -> SecretStr:
    """Validate password input without applying new-password policy."""

    value = password.get_secret_value()

    if not value or len(value) > MAX_PASSWORD_LENGTH:
        raise ValueError("Invalid password input.")

    try:
        value.encode("utf-8")

    except UnicodeEncodeError:
        raise ValueError(
            "Invalid password encoding."
        ) from None

    return password


class AuthRequest(BaseModel):
    """Base configuration for authentication requests."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        hide_input_in_errors=True,
    )


class LoginRequest(AuthRequest):
    """Credentials submitted during login."""

    username: str

    password: SecretStr = Field(
        min_length=1,
        max_length=MAX_PASSWORD_LENGTH,
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        return normalize_username(value)

    @field_validator("password")
    @classmethod
    def validate_login_password(
        cls,
        value: SecretStr,
    ) -> SecretStr:
        return validate_password_input(value)


class ChangePasswordRequest(AuthRequest):
    """Request to change an existing password."""

    current_password: SecretStr = Field(
        min_length=1,
        max_length=MAX_PASSWORD_LENGTH,
    )

    new_password: SecretStr = Field(
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
    )

    @field_validator("current_password")
    @classmethod
    def validate_current_password(
        cls,
        value: SecretStr,
    ) -> SecretStr:
        return validate_password_input(value)

    @field_validator("new_password")
    @classmethod
    def validate_new_password(
        cls,
        value: SecretStr,
    ) -> SecretStr:
        validate_password_input(value)

        validate_password(
            value.get_secret_value()
        )

        return value

    @model_validator(mode="after")
    def validate_password_change(self):
        if (
            self.current_password.get_secret_value()
            == self.new_password.get_secret_value()
        ):
            raise ValueError(
                "New password must differ "
                "from the current password."
            )

        return self


class RoleResponse(BaseModel):
    """Public representation of an authorization role."""

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: uuid.UUID
    code: str
    name: str


class UserResponse(BaseModel):
    """Public representation of an authenticated user."""

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: uuid.UUID
    username: str
    full_name: str
    is_active: bool

    role: RoleResponse

    last_login_at: datetime | None = None


class LoginResponse(BaseModel):
    """Response returned after successful authentication."""

    user: UserResponse

    csrf_token: str = Field(
        min_length=SESSION_TOKEN_LENGTH,
        max_length=SESSION_TOKEN_LENGTH,
        pattern=r"^[A-Za-z0-9_-]{43}$",
        repr=False,
    )

    expires_at: datetime


class CsrfResponse(BaseModel):
    """Response containing the current session CSRF token."""

    csrf_token: str = Field(
        min_length=SESSION_TOKEN_LENGTH,
        max_length=SESSION_TOKEN_LENGTH,
        pattern=r"^[A-Za-z0-9_-]{43}$",
        repr=False,
    )


class SessionResponse(BaseModel):
    """Public representation of an authentication session."""

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: uuid.UUID

    ip_address: str | None = None
    user_agent: str | None = None

    created_at: datetime
    last_activity_at: datetime
    expires_at: datetime

    is_current: bool

    @field_validator("ip_address", mode="before")
    @classmethod
    def serialize_ip_address(cls, value):
        if isinstance(
            value,
            (IPv4Address, IPv6Address),
        ):
            return str(value)

        return value


class SessionListResponse(BaseModel):
    """Collection of active authentication sessions."""

    sessions: list[SessionResponse]


class MessageResponse(BaseModel):
    """Generic successful operation response."""

    message: str
