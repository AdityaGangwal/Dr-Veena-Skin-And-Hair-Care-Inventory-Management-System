"""Safe authentication request validation errors."""

from fastapi import Request
from fastapi.exceptions import RequestValidationError

from fastapi.exception_handlers import (
    request_validation_exception_handler,
)

from fastapi.responses import JSONResponse

from app.modules.auth.middleware import is_auth_path

from app.modules.auth.http_security import (
    apply_no_store_headers,
)


async def safe_validation_error_handler(
    request: Request,
    exc: RequestValidationError,
):
    """Prevent credential exposure in validation responses."""

    if not is_auth_path(request.url.path):

        return await request_validation_exception_handler(
            request,
            exc,
        )

    response = JSONResponse(
        status_code=422,
        content={
            "detail": "Invalid authentication request."
        },
    )

    apply_no_store_headers(response)

    return response
