"""Authentication response mapping utilities."""

from app.modules.auth.context import AuthContext

import uuid

from app.modules.auth.models import UserSession
from app.modules.auth.schemas import SessionResponse

from app.modules.auth.schemas import (
    RoleResponse,
    UserResponse,
)


def to_user_response(
    auth: AuthContext,
) -> UserResponse:
    """Convert trusted identity into a public response."""

    return UserResponse(
        id=auth.user_id,
        username=auth.username,
        full_name=auth.full_name,
        is_active=True,
        role=RoleResponse(
            id=auth.role_id,
            code=auth.role_code,
            name=auth.role_name,
        ),
        last_login_at=auth.last_login_at,
    )

def to_session_response(
    session: UserSession,
    current_session_id: uuid.UUID,
) -> SessionResponse:
    """Convert a database session into a safe API response."""

    return SessionResponse(
        id=session.id,
        ip_address=session.ip_address,
        user_agent=session.user_agent,
        created_at=session.created_at,
        last_activity_at=session.last_activity_at,
        expires_at=session.expires_at,
        is_current=(
            session.id == current_session_id
        ),
    )
