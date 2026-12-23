"""Transaction-bound authentication and authorization."""

import logging

from collections.abc import Iterator
from contextlib import contextmanager
from collections.abc import Callable
from fastapi import HTTPException, Request

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings

from app.modules.auth.authorization import (
    enforce_roles,
)

from app.modules.auth.context import AuthContext

from app.modules.auth.csrf import (
    require_mutation_method,
)

from app.modules.auth.dependencies import (
    build_auth_context,
    extract_auth_token,
    unauthorized,
)

from app.modules.auth.http_security import (
    require_trusted_origin,
    require_valid_csrf,
)

from app.modules.auth.roles import RoleCode

from app.modules.auth.session_security import (
    should_update_activity,
    utc_now,
    is_session_expired,
)

from app.modules.auth.session_service import (
    validate_session,
)


logger = logging.getLogger(__name__)


@contextmanager
def _authenticated_transaction(
    db: Session,
    request: Request,
    *,
    authorize: Callable[[AuthContext], None] | None,
    touch: bool,
) -> Iterator[AuthContext]:
    """Internal transaction with session and CSRF validation."""

    if db.in_transaction():
        raise RuntimeError(
            "Authenticated transaction requires "
            "a clean database session."
        )

    require_mutation_method(request)

    require_trusted_origin(
        request,
        get_settings(),
    )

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

            auth = build_auth_context(session)

            if authorize is not None:
                authorize(auth)

            require_valid_csrf(
                request,
                auth.csrf_token,
            )

            now = utc_now()

            if is_session_expired(
                last_activity_at=session.last_activity_at,
                expires_at=session.expires_at,
                now=now,
            ):
                raise unauthorized()

            if touch and should_update_activity(
                session.last_activity_at,
                now,
            ):

                session.last_activity_at = now

                db.flush()

            yield auth

    except SQLAlchemyError as exc:

        logger.error(
            "Authorized transaction failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Operation temporarily unavailable.",
            headers={
                "Cache-Control": "no-store",
            },
        ) from None


@contextmanager
def authorized_transaction(
    db: Session,
    request: Request,
    *allowed_roles: RoleCode,
    touch: bool = True,
) -> Iterator[AuthContext]:
    """Authorize a role-restricted mutation atomically."""

    if not allowed_roles:
        raise ValueError(
            "At least one allowed role is required."
        )

    if not all(
        isinstance(role, RoleCode)
        for role in allowed_roles
    ):
        raise ValueError(
            "Allowed roles must be RoleCode values."
        )

    def authorize(auth: AuthContext) -> None:

        enforce_roles(
            auth,
            *allowed_roles,
        )

    with _authenticated_transaction(
        db,
        request,
        authorize=authorize,
        touch=touch,
    ) as auth:

        yield auth


@contextmanager
def authenticated_transaction(
    db: Session,
    request: Request,
    *,
    touch: bool = True,
) -> Iterator[AuthContext]:
    """Execute a self-service authenticated mutation."""

    with _authenticated_transaction(
        db,
        request,
        authorize=None,
        touch=touch,
    ) as auth:

        yield auth

