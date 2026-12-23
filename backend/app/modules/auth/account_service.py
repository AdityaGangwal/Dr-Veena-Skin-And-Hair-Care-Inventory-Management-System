"""Authenticated account management services."""

import logging
import uuid

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.modules.auth.dependencies import (
    build_auth_context,
    extract_auth_token,
)

from app.modules.auth.mappers import (
    to_session_response,
)

from app.modules.auth.schemas import (
    SessionListResponse,
)

from app.modules.auth.session_service import (
    list_active_sessions,
    validate_session,
)

from fastapi import Request

from sqlalchemy.orm import Session

from app.modules.auth.dependencies import (
    unauthorized,
)

from app.modules.auth.session_service import (
    revoke_session,
    revoke_all_sessions,
)

from app.modules.auth.transactions import (
    authenticated_transaction,
)

logger = logging.getLogger(__name__)

def logout_current_session(
    db: Session,
    request: Request,
) -> None:
    """Revoke the currently authenticated session."""

    with authenticated_transaction(
        db,
        request,
        touch=False,
    ) as auth:

        revoked = revoke_session(
            db,
            auth.user_id,
            auth.session_id,
        )

        if not revoked:
            raise unauthorized()


def logout_all_sessions(
    db: Session,
    request: Request,
) -> int:
    """Revoke all sessions belonging to the current user."""

    with authenticated_transaction(
        db,
        request,
        touch=False,
    ) as auth:

        revoked_count = revoke_all_sessions(
            db,
            auth.user_id,
        )

    return revoked_count


def get_account_sessions(
    db: Session,
    request: Request,
) -> SessionListResponse:
    """Return the authenticated user's active sessions."""

    if db.in_transaction():
        raise RuntimeError(
            "Session listing requires "
            "a clean database session."
        )

    token = extract_auth_token(request)

    try:

        with db.begin():

            current_session = validate_session(
                db,
                token,
                touch=False,
            )

            if current_session is None:
                raise unauthorized()

            auth = build_auth_context(
                current_session
            )

            sessions = list_active_sessions(
                db,
                auth.user_id,
            )

            result = SessionListResponse(
                sessions=[
                    to_session_response(
                        session,
                        auth.session_id,
                    )
                    for session in sessions
                ],
            )

        return result

    except SQLAlchemyError as exc:

        logger.error(
            "Session listing failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Operation temporarily unavailable.",
            headers={
                "Cache-Control": "no-store",
            },
        ) from None


def revoke_account_session(
    db: Session,
    request: Request,
    session_id: uuid.UUID,
) -> bool:
    """Revoke an owned session.

    Returns True when the current session was revoked.
    """

    with authenticated_transaction(
        db,
        request,
        touch=False,
    ) as auth:

        revoked = revoke_session(
            db,
            auth.user_id,
            session_id,
        )

        if not revoked:

            raise HTTPException(
                status_code=404,
                detail="Session not found.",
                headers={
                    "Cache-Control": "no-store",
                },
            )

        is_current = (
            session_id == auth.session_id
        )

    return is_current

def update_account_activity(
    db: Session,
    request: Request,
) -> None:
    """Record authenticated session activity."""

    with authenticated_transaction(
        db,
        request,
        touch=True,
    ):
        pass
