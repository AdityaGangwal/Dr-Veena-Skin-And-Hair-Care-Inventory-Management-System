"""CSRF-protected authentication dependencies."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request

from app.core.config import get_settings

from app.modules.auth.context import AuthContext

from app.modules.auth.dependencies import CurrentAuth

from app.modules.auth.http_security import (
    require_trusted_origin,
    require_valid_csrf,
)


UNSAFE_METHODS = frozenset({
    "POST",
    "PUT",
    "PATCH",
    "DELETE",
})


def require_mutation_method(
    request: Request,
) -> None:
    """Reject unsupported mutation methods."""

    if request.method not in UNSAFE_METHODS:

        raise HTTPException(
            status_code=405,
            detail="Mutation method required.",
            headers={
                "Allow": "POST, PUT, PATCH, DELETE",
                "Cache-Control": "no-store",
            },
        )


def validate_mutation_request(
    request: Request,
    auth: AuthContext,
) -> None:
    """Validate method, origin and CSRF token."""

    require_mutation_method(request)

    require_trusted_origin(
        request,
        get_settings(),
    )

    require_valid_csrf(
        request,
        auth.csrf_token,
    )


def get_csrf_auth(
    request: Request,
    auth: CurrentAuth,
) -> AuthContext:
    """Require authentication and CSRF protection."""

    validate_mutation_request(
        request,
        auth,
    )

    return auth


CsrfAuth = Annotated[
    AuthContext,
    Depends(get_csrf_auth),
]
