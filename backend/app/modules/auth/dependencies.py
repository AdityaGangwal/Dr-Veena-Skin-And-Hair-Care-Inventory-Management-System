"""Reusable authentication dependencies."""

import logging

from typing import Annotated

from fastapi import (
    Depends,
    HTTPException,
    Request,
)
from app.modules.auth.models import UserSession

from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings

from app.db.dependencies import DatabaseSession

from app.modules.auth.context import AuthContext

from app.modules.auth.cookies import (
    get_session_cookie_name,
)

from app.modules.auth.session_security import (
    is_valid_token_format,
)

from app.modules.auth.session_service import (
    validate_session,
)


logger = logging.getLogger(__name__)


def unauthorized() -> HTTPException:
    """Return a generic authentication failure."""

    return HTTPException(
        status_code=401,
        detail="Authentication required.",
        headers={
            "Cache-Control": "no-store",
        },
    )


def extract_auth_token(request: Request) -> str:
    """Extract exactly one valid session cookie."""

    settings = get_settings()

    cookie_name = get_session_cookie_name(settings)

    matching_tokens = []

    for cookie_header in request.headers.getlist("cookie"):

        for part in cookie_header.split(";"):

            name, separator, value = (
                part.strip().partition("=")
            )

            if separator and name == cookie_name:

                matching_tokens.append(value)

    if len(matching_tokens) != 1:
        raise unauthorized()

    token = matching_tokens[0]

    if not is_valid_token_format(token):
        raise unauthorized()

    return token


def build_auth_context(
    session: UserSession,
) -> AuthContext:
    """Build trusted identity from a validated session."""

    user = session.user

    if user is None or not user.is_active:
        raise unauthorized()

    role = user.role

    if role is None:
        raise unauthorized()

    return AuthContext(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        role_id=role.id,
        role_code=role.code,
        role_name=role.name,
        session_id=session.id,
        csrf_token=session.csrf_token,
        expires_at=session.expires_at,
        last_login_at=user.last_login_at,
    )



def get_current_auth(
    request: Request,
    db: DatabaseSession,
) -> AuthContext:
    """Resolve the current authenticated identity."""

    token = extract_auth_token(request)

    try:

        with db.begin():

            session = validate_session(
                db,
                token,
                touch=False,
            )

            if session is None:
                raise unauthorized()

            context = build_auth_context(session)

        return context

    except SQLAlchemyError as exc:

        logger.error(
            "Session authentication failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Authentication temporarily unavailable.",
            headers={
                "Cache-Control": "no-store",
                "Retry-After": "3",
            },
        ) from None


CurrentAuth = Annotated[
    AuthContext,
    Depends(get_current_auth),
]
