"""Cryptographic utilities and policies for authentication sessions."""

import hashlib
import re
import secrets

from datetime import datetime, timedelta, timezone


SESSION_TOKEN_BYTES = 32
SESSION_TOKEN_LENGTH = 43

SESSION_IDLE_TIMEOUT = timedelta(minutes=30)
SESSION_ABSOLUTE_TIMEOUT = timedelta(hours=12)
SESSION_ACTIVITY_INTERVAL = timedelta(seconds=60)

MAX_ACTIVE_SESSIONS = 5


TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_-]{43}")


def utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""

    return datetime.now(timezone.utc)


def generate_session_token() -> str:
    """Generate a cryptographically secure session token."""

    return secrets.token_urlsafe(SESSION_TOKEN_BYTES)


def generate_csrf_token() -> str:
    """Generate an independent cryptographically secure CSRF token."""

    return secrets.token_urlsafe(SESSION_TOKEN_BYTES)


def is_valid_token_format(token: str) -> bool:
    """Check whether a token has the expected format."""

    return (
        isinstance(token, str)
        and len(token) == SESSION_TOKEN_LENGTH
        and TOKEN_PATTERN.fullmatch(token) is not None
    )


def hash_session_token(token: str) -> str:
    """Generate the SHA-256 digest of a session token."""

    if not is_valid_token_format(token):
        raise ValueError("Invalid session token format.")

    return hashlib.sha256(
        token.encode("ascii")
    ).hexdigest()


def is_session_expired(
    *,
    last_activity_at: datetime,
    expires_at: datetime,
    now: datetime,
) -> bool:
    """Check idle and absolute session expiration."""

    if now >= expires_at:
        return True

    if now >= last_activity_at + SESSION_IDLE_TIMEOUT:
        return True

    return False


def should_update_activity(
    last_activity_at: datetime,
    now: datetime,
) -> bool:
    """Determine whether a session activity update is due."""

    return (
        now - last_activity_at
        >= SESSION_ACTIVITY_INTERVAL
    )


def verify_csrf_token(
    provided_token: str,
    expected_token: str,
) -> bool:
    """Compare two CSRF tokens using constant-time comparison."""

    if not is_valid_token_format(provided_token):
        return False

    if not is_valid_token_format(expected_token):
        return False

    return secrets.compare_digest(
        provided_token,
        expected_token,
    )
