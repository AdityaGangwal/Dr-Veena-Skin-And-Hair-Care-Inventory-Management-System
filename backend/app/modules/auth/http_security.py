"""HTTP security utilities for authentication."""

from fastapi import HTTPException, Request, Response

from app.core.config import Settings

from app.modules.auth.cookies import (
    get_session_cookie_name,
)

from app.modules.auth.rate_limit import (
    normalize_ip_address,
)

from app.modules.auth.session_security import (
    is_valid_token_format,
    verify_csrf_token,
)


CSRF_HEADER_NAME = "X-CSRF-Token"


def require_trusted_origin(
    request: Request,
    settings: Settings,
) -> None:
    """Require exactly one trusted Origin header."""

    origins = request.headers.getlist("origin")

    if (
        len(origins) != 1
        or origins[0] != settings.AUTH_ALLOWED_ORIGIN
    ):
        raise HTTPException(
            status_code=403,
            detail="Request origin not allowed.",
        )


def get_client_ip(request: Request) -> str:
    """Return the client address supplied by the ASGI server."""

    if request.client is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid client address.",
        )

    try:
        return normalize_ip_address(
            request.client.host
        )

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid client address.",
        ) from None


def get_user_agent(request: Request) -> str | None:
    """Extract bounded, database-safe user-agent metadata."""

    user_agent = request.headers.get("user-agent")

    if user_agent is None:
        return None

    return (
        user_agent
        .replace("\x00", "")
        .encode("utf-8", errors="replace")
        .decode("utf-8")[:512]
    )


def get_session_token(
    request: Request,
    settings: Settings,
) -> str | None:
    """Extract and validate the session cookie."""

    token = request.cookies.get(
        get_session_cookie_name(settings)
    )

    if not is_valid_token_format(token):
        return None

    return token


def require_valid_csrf(
    request: Request,
    expected_token: str,
) -> None:
    """Require a valid session-bound CSRF token."""

    tokens = request.headers.getlist(
        CSRF_HEADER_NAME
    )

    if (
        len(tokens) != 1
        or not verify_csrf_token(
            tokens[0],
            expected_token,
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid CSRF token.",
        )


def apply_no_store_headers(
    response: Response,
) -> None:
    """Prevent caching of sensitive authentication responses."""

    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
