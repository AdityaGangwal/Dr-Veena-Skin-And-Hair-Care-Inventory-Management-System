"""Database-backed authentication session management."""

import ipaddress
import uuid

from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.modules.auth.models import User, UserSession



from app.modules.auth.session_security import (
    MAX_ACTIVE_SESSIONS,
    SESSION_ABSOLUTE_TIMEOUT,
    SESSION_IDLE_TIMEOUT,
    generate_csrf_token,
    generate_session_token,
    hash_session_token,
    is_session_expired,
    is_valid_token_format,
    should_update_activity,
    utc_now,
)


class SessionCreationError(Exception):
    """Raised when an authentication session cannot be created."""


@dataclass(frozen=True)
class CreatedSession:
    """New session credentials returned to the authentication service."""

    session_id: uuid.UUID
    expires_at: datetime

    token: str = field(repr=False)
    csrf_token: str = field(repr=False)


def lock_user(
    db: Session,
    user_id: uuid.UUID,
) -> User | None:
    """Acquire a row lock on a user."""

    statement = (
        select(User)
        .where(User.id == user_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalar(statement)


def create_session(
    db: Session,
    user_id: uuid.UUID,
    *,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> CreatedSession:
    """Create a session and enforce the active-session limit."""

    user = lock_user(db, user_id)

    if user is None or not user.is_active:
        raise SessionCreationError(
            "Unable to create authentication session."
        )

    now = utc_now()

    normalized_ip = (
        str(ipaddress.ip_address(ip_address))
        if ip_address is not None
        else None
    )

    normalized_user_agent = (
        user_agent[:512]
        if user_agent is not None
        else None
    )

    statement = (
        select(UserSession)
        .where(
            UserSession.user_id == user_id,
            UserSession.revoked_at.is_(None),
            UserSession.expires_at > now,
            UserSession.last_activity_at
            > now - SESSION_IDLE_TIMEOUT,
        )
        .order_by(
            UserSession.last_activity_at.asc(),
            UserSession.created_at.asc(),
            UserSession.id.asc(),
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    active_sessions = list(
        db.scalars(statement).all()
    )

    sessions_to_revoke = max(
        0,
        len(active_sessions) - MAX_ACTIVE_SESSIONS + 1,
    )

    for existing_session in active_sessions[:sessions_to_revoke]:
        existing_session.revoked_at = now

    token = generate_session_token()
    csrf_token = generate_csrf_token()

    session = UserSession(
        user_id=user_id,
        token_hash=hash_session_token(token),
        csrf_token=csrf_token,
        ip_address=normalized_ip,
        user_agent=normalized_user_agent,
        created_at=now,
        last_activity_at=now,
        expires_at=now + SESSION_ABSOLUTE_TIMEOUT,
    )

    db.add(session)
    db.flush()

    return CreatedSession(
        session_id=session.id,
        token=token,
        csrf_token=csrf_token,
        expires_at=session.expires_at,
    )


def validate_session(
    db: Session,
    token: str,
    *,
    touch: bool = False,
) -> UserSession | None:
    """Validate a session and optionally update its activity."""

    if not is_valid_token_format(token):
        return None

    token_hash = hash_session_token(token)

    user_id = db.scalar(
        select(UserSession.user_id)
        .where(UserSession.token_hash == token_hash)
    )

    if user_id is None:
        return None

    user = lock_user(db, user_id)

    if user is None or not user.is_active:
        return None

    statement = (
        select(UserSession)
        .where(
            UserSession.token_hash == token_hash,
            UserSession.user_id == user_id,
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    session = db.scalar(statement)

    if session is None:
        return None

    now = utc_now()

    if session.revoked_at is not None:
        return None

    if is_session_expired(
        last_activity_at=session.last_activity_at,
        expires_at=session.expires_at,
        now=now,
    ):
        return None

    if touch and should_update_activity(
        session.last_activity_at,
        now,
    ):
        session.last_activity_at = now
        db.flush()

    return session


def revoke_session(
    db: Session,
    user_id: uuid.UUID,
    session_id: uuid.UUID,
) -> bool:
    """Revoke a session belonging to the specified user."""

    if lock_user(db, user_id) is None:
        return False

    statement = (
        select(UserSession)
        .where(
            UserSession.id == session_id,
            UserSession.user_id == user_id,
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    session = db.scalar(statement)

    if session is None:
        return False

    if session.revoked_at is None:
        session.revoked_at = utc_now()
        db.flush()

    return True


def revoke_all_sessions(
    db: Session,
    user_id: uuid.UUID,
) -> int:
    """Revoke all non-revoked sessions belonging to a user."""

    if lock_user(db, user_id) is None:
        return 0

    statement = (
        update(UserSession)
        .where(
            UserSession.user_id == user_id,
            UserSession.revoked_at.is_(None),
        )
        .values(revoked_at=utc_now())
        .returning(UserSession.id)
    )

    revoked_ids = db.scalars(statement).all()

    return len(revoked_ids)

def list_active_sessions(
    db: Session,
    user_id: uuid.UUID,
) -> list[UserSession]:
    """Return active sessions belonging to a specific user."""

    now = utc_now()

    statement = (
        select(UserSession)
        .where(
            UserSession.user_id == user_id,
            UserSession.revoked_at.is_(None),
            UserSession.expires_at > now,
            UserSession.last_activity_at
            > now - SESSION_IDLE_TIMEOUT,
        )
        .order_by(
            UserSession.last_activity_at.desc(),
            UserSession.created_at.desc(),
            UserSession.id.asc(),
        )
    )

    return list(
        db.scalars(statement).all()
    )

