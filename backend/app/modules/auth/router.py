"""REST API endpoints for authentication."""

from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    Response,
)
from app.modules.auth.dependencies import CurrentAuth

from app.modules.auth.schemas import (
    ChangePasswordRequest,
)

from app.modules.auth.account_service import (
    update_account_activity,
)

from app.modules.auth.password_change_service import (
    change_account_password,
    PasswordChangeStatus,
)

from app.modules.auth.mappers import to_user_response

from app.modules.auth.schemas import (
    UserResponse,
    CsrfResponse,
)

import uuid

from app.modules.auth.account_service import (
    get_account_sessions,
    revoke_account_session,
)

from app.modules.auth.schemas import (
    SessionListResponse,
)

from app.core.config import get_settings

from app.modules.auth.account_service import (
    logout_current_session,
    logout_all_sessions,
)

from app.modules.auth.cookies import (
    clear_session_cookie,
)

from app.modules.auth.schemas import (
    MessageResponse,
)

from app.db.dependencies import DatabaseSession

from app.modules.auth.schemas import (
    LoginRequest,
    LoginResponse,
)

from app.modules.auth.auth_service import (
    authenticate_user,
    LoginStatus,
)

from app.modules.auth.cookies import (
    set_session_cookie,
)

from app.modules.auth.http_security import (
    require_trusted_origin,
    get_client_ip,
    get_user_agent,
    apply_no_store_headers,
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=200,
    responses={
        400: {"description": "Invalid request"},
        401: {"description": "Invalid credentials"},
        403: {"description": "Origin not allowed"},
        413: {"description": "Request body too large"},
        415: {"description": "Unsupported media type"},
        422: {"description": "Invalid authentication request"},
        429: {"description": "Too many login attempts"},
        500: {"description": "Internal server error"},
        503: {"description": "Authentication unavailable"},
    },
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> LoginResponse:
    """Authenticate a user and establish a session."""

    settings = get_settings()

    require_trusted_origin(request, settings)

    client_ip = get_client_ip(request)

    user_agent = get_user_agent(request)

    result = authenticate_user(
        db,
        payload,
        client_ip=client_ip,
        user_agent=user_agent,
        settings=settings,
        semaphore=request.app.state.password_semaphore,
        dummy_password_hash=(
            request.app.state.dummy_password_hash
        ),
    )

    if result.status == LoginStatus.INVALID_CREDENTIALS:

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password.",
        )

    if result.status == LoginStatus.RATE_LIMITED:

        raise HTTPException(
            status_code=429,
            detail="Too many login attempts. Try again later.",
            headers={
                "Retry-After": str(
                    max(1, result.retry_after_seconds)
                ),
            },
        )

    if result.status == LoginStatus.UNAVAILABLE:

        raise HTTPException(
            status_code=503,
            detail="Authentication temporarily unavailable.",
            headers={
                "Retry-After": str(
                    max(1, result.retry_after_seconds)
                ),
            },
        )

    if (
        result.status != LoginStatus.SUCCESS
        or result.response is None
        or result.session_token is None
    ):
        raise RuntimeError(
            "Invalid authentication service result."
        )

    set_session_cookie(
        response,
        result.session_token,
        result.response.expires_at,
        settings,
    )

    apply_no_store_headers(response)

    return result.response


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=200,
    responses={
        401: {
            "description": "Authentication required"
        },
        503: {
            "description": "Authentication unavailable"
        },
    },
)
def get_me(
    auth: CurrentAuth,
    response: Response,
) -> UserResponse:
    """Return the currently authenticated user."""

    apply_no_store_headers(response)

    return to_user_response(auth)


@router.get(
    "/csrf",
    response_model=CsrfResponse,
    status_code=200,
    responses={
        401: {
            "description": "Authentication required"
        },
        503: {
            "description": "Authentication unavailable"
        },
    },
)
def get_csrf(
    auth: CurrentAuth,
    response: Response,
) -> CsrfResponse:
    """Return the current session's CSRF token."""

    apply_no_store_headers(response)

    return CsrfResponse(
        csrf_token=auth.csrf_token,
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=200,
    responses={
        401: {
            "description": "Authentication required"
        },
        403: {
            "description": "Invalid Origin or CSRF token"
        },
        503: {
            "description": "Operation unavailable"
        },
    },
)
def logout(
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> MessageResponse:
    """Revoke the current session and clear its cookie."""

    logout_current_session(
        db,
        request,
    )

    clear_session_cookie(
        response,
        get_settings(),
    )

    apply_no_store_headers(response)

    return MessageResponse(
        message="Logged out successfully.",
    )


@router.post(
    "/logout-all",
    response_model=MessageResponse,
    status_code=200,
    responses={
        401: {
            "description": "Authentication required"
        },
        403: {
            "description": "Invalid Origin or CSRF token"
        },
        503: {
            "description": "Operation unavailable"
        },
    },
)
def logout_all(
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> MessageResponse:
    """Revoke all existing sessions for the current user."""

    logout_all_sessions(
        db,
        request,
    )

    clear_session_cookie(
        response,
        get_settings(),
    )

    apply_no_store_headers(response)

    return MessageResponse(
        message="Logged out from all devices.",
    )


@router.get(
    "/sessions",
    response_model=SessionListResponse,
    status_code=200,
    responses={
        401: {
            "description": "Authentication required"
        },
        503: {
            "description": "Operation unavailable"
        },
    },
)
def get_sessions(
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> SessionListResponse:
    """List the current user's active sessions."""

    result = get_account_sessions(
        db,
        request,
    )

    apply_no_store_headers(response)

    return result


@router.delete(
    "/sessions/{session_id}",
    response_model=MessageResponse,
    status_code=200,
    responses={
        401: {
            "description": "Authentication required"
        },
        403: {
            "description": "Invalid Origin or CSRF token"
        },
        404: {
            "description": "Session not found"
        },
        503: {
            "description": "Operation unavailable"
        },
    },
)
def delete_session(
    session_id: uuid.UUID,
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> MessageResponse:
    """Revoke a specific session owned by the user."""

    is_current = revoke_account_session(
        db,
        request,
        session_id,
    )

    if is_current:

        clear_session_cookie(
            response,
            get_settings(),
        )

    apply_no_store_headers(response)

    return MessageResponse(
        message="Session revoked successfully.",
    )

@router.post(
    "/change-password",
    response_model=MessageResponse,
    status_code=200,
    responses={
        400: {
            "description": "Incorrect current password"
        },
        401: {
            "description": "Authentication required"
        },
        403: {
            "description": "Invalid Origin or CSRF token"
        },
        422: {
            "description": "Invalid password request"
        },
        429: {
            "description": "Too many password attempts"
        },
        503: {
            "description": "Operation unavailable"
        },
    },
)
def change_password(
    payload: ChangePasswordRequest,
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> MessageResponse:
    """Change password and sign out from all devices."""

    result = change_account_password(
        db,
        request,
        payload,
        semaphore=(
            request.app.state.password_semaphore
        ),
    )

    if (
        result.status
        == PasswordChangeStatus.INVALID_PASSWORD
    ):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect.",
        )

    if (
        result.status
        == PasswordChangeStatus.RATE_LIMITED
    ):
        raise HTTPException(
            status_code=429,
            detail=(
                "Too many password attempts. "
                "Try again later."
            ),
            headers={
                "Retry-After": str(
                    max(
                        1,
                        result.retry_after_seconds,
                    )
                ),
            },
        )

    if (
        result.status
        == PasswordChangeStatus.UNAVAILABLE
    ):
        raise HTTPException(
            status_code=503,
            detail=(
                "Operation temporarily unavailable."
            ),
            headers={
                "Retry-After": str(
                    max(
                        1,
                        result.retry_after_seconds,
                    )
                ),
            },
        )

    if (
        result.status
        != PasswordChangeStatus.SUCCESS
    ):
        raise RuntimeError(
            "Invalid password change result."
        )

    clear_session_cookie(
        response,
        get_settings(),
    )

    apply_no_store_headers(response)

    return MessageResponse(
        message=(
            "Password changed successfully. "
            "Please log in again."
        ),
    )


@router.post(
    "/activity",
    response_model=MessageResponse,
    status_code=200,
    responses={
        401: {
            "description": "Authentication required"
        },
        403: {
            "description": "Invalid Origin or CSRF token"
        },
        503: {
            "description": "Operation unavailable"
        },
    },
)
def update_activity(
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> MessageResponse:
    """Record activity for the current session."""

    update_account_activity(
        db,
        request,
    )

    apply_no_store_headers(response)

    return MessageResponse(
        message="Session activity acknowledged.",
    )
