"""Authenticated user and session context."""

import uuid

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True, slots=True)
class AuthContext:
    """Trusted identity for an authenticated request."""

    user_id: uuid.UUID

    username: str

    full_name: str

    role_id: uuid.UUID

    role_code: str

    role_name: str

    session_id: uuid.UUID

    csrf_token: str = field(repr=False)

    expires_at: datetime

    last_login_at: datetime | None = None
