"""Secure authentication cookie management."""

import math

from datetime import datetime, timezone

from fastapi import Response

from app.core.config import Settings
from app.modules.auth.session_security import (
    SESSION_ABSOLUTE_TIMEOUT,
    is_valid_token_format,
)


def get_session_cookie_name(settings: Settings) -> str:
    """Return the environment-specific cookie name."""

    if settings.APP_ENV == "production":
        return "__Host-veena_session"

    return "veena_session"


def is_secure_cookie(settings: Settings) -> bool:
    """Require secure cookies for HTTPS environments."""

    return (
        settings.APP_ENV == "production"
        or settings.AUTH_ALLOWED_ORIGIN.startswith(
            "https://"
        )
    )


def set_session_cookie(
    response: Response,
    token: str,
    expires_at: datetime,
    settings: Settings,
) -> None:
    """Attach the session credential to an HTTP response."""

    if not is_valid_token_format(token):
        raise ValueError("Invalid session token.")

    if (
        expires_at.tzinfo is None
        or expires_at.utcoffset() is None
    ):
        raise ValueError(
            "Timezone-aware expiration required."
        )

    now = datetime.now(timezone.utc)

    remaining = math.floor(
        (expires_at - now).total_seconds()
    )

    if remaining <= 0:
        raise ValueError("Session has expired.")

    max_age = min(
        remaining,
        int(SESSION_ABSOLUTE_TIMEOUT.total_seconds()),
    )

    response.set_cookie(
        key=get_session_cookie_name(settings),
        value=token,
        max_age=max_age,
        expires=expires_at.astimezone(timezone.utc),
        path="/",
        domain=None,
        secure=is_secure_cookie(settings),
        httponly=True,
        samesite="lax",
    )


def clear_session_cookie(
    response: Response,
    settings: Settings,
) -> None:
    """Instruct the browser to remove its session cookie."""

    response.delete_cookie(
        key=get_session_cookie_name(settings),
        path="/",
        domain=None,
        secure=is_secure_cookie(settings),
        httponly=True,
        samesite="lax",
    )
