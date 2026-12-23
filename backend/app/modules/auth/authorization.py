"""Role-based authorization utilities."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException

from app.modules.auth.context import AuthContext

from app.modules.auth.dependencies import CurrentAuth

from app.modules.auth.roles import RoleCode


def forbidden() -> HTTPException:
    """Return a generic authorization failure."""

    return HTTPException(
        status_code=403,
        detail="Insufficient permissions.",
        headers={
            "Cache-Control": "no-store",
        },
    )


def enforce_roles(
    auth: AuthContext,
    *allowed_roles: RoleCode,
) -> AuthContext:
    """Require an explicitly permitted role."""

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

    if auth.role_code not in allowed_roles:
        raise forbidden()

    return auth


def require_roles(
    *allowed_roles: RoleCode,
) -> Callable[..., AuthContext]:
    """Create a reusable FastAPI role dependency."""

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

    def dependency(
        auth: CurrentAuth,
    ) -> AuthContext:

        return enforce_roles(
            auth,
            *allowed_roles,
        )

    return dependency


OwnerAuth = Annotated[
    AuthContext,
    Depends(require_roles(RoleCode.OWNER)),
]
