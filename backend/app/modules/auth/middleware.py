"""Security middleware for authentication endpoints."""

import logging

from fastapi import HTTPException, Request
from starlette.datastructures import MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Scope, Receive, Send

from app.core.config import get_settings

from app.modules.auth.http_security import (
    require_trusted_origin,
    apply_no_store_headers,
)


logger = logging.getLogger(__name__)

AUTH_PREFIX = "/api/v1/auth"

MAX_AUTH_BODY_BYTES = 8 * 1024

SAFE_METHODS = frozenset({
    "GET",
    "HEAD",
    "OPTIONS",
})


def is_auth_path(path: str) -> bool:
    return (
        path == AUTH_PREFIX
        or path.startswith(AUTH_PREFIX + "/")
    )


class AuthSecurityMiddleware:
    """Protect authentication HTTP requests and responses."""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:

        if (
            scope["type"] != "http"
            or not is_auth_path(scope["path"])
        ):
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive=receive)

        response_started = False

        async def secure_send(message):
            nonlocal response_started

            if message["type"] == "http.response.start":

                headers = MutableHeaders(scope=message)

                headers["Cache-Control"] = "no-store"
                headers["Pragma"] = "no-cache"
                headers["Expires"] = "0"

                response_started = True

            await send(message)

        async def reject(status_code, detail):
            response = JSONResponse(
                status_code=status_code,
                content={"detail": detail},
            )

            apply_no_store_headers(response)

            await response(scope, receive, secure_send)

        try:

            if request.method not in SAFE_METHODS:

                require_trusted_origin(
                    request,
                    get_settings(),
                )

                content_lengths = request.headers.getlist(
                    "content-length"
                )

                if len(content_lengths) > 1:
                    await reject(
                        400,
                        "Invalid request length.",
                    )
                    return

                if content_lengths:

                    length = content_lengths[0]

                    if (
                        not length.isascii()
                        or not length.isdigit()
                    ):
                        await reject(
                            400,
                            "Invalid request length.",
                        )
                        return

                    if len(length) > 10:
                        await reject(
                            413,
                            "Request body too large.",
                        )
                        return

                    if int(length) > MAX_AUTH_BODY_BYTES:
                        await reject(
                            413,
                            "Request body too large.",
                        )
                        return

                if (
                    request.method == "POST"
                    and scope["path"].rstrip("/")
                    == AUTH_PREFIX + "/login"
                ):
                    content_types = request.headers.getlist(
                        "content-type"
                    )

                    if (
                        len(content_types) != 1
                        or content_types[0]
                        .split(";", 1)[0]
                        .strip()
                        .lower()
                        != "application/json"
                    ):
                        await reject(
                            415,
                            "Content-Type must be application/json.",
                        )
                        return

                body = bytearray()

                while True:

                    message = await receive()

                    if message["type"] == "http.disconnect":
                        return

                    if message["type"] != "http.request":
                        await reject(
                            400,
                            "Invalid request.",
                        )
                        return

                    chunk = message.get("body", b"")

                    if (
                        len(body) + len(chunk)
                        > MAX_AUTH_BODY_BYTES
                    ):
                        await reject(
                            413,
                            "Request body too large.",
                        )
                        return

                    body.extend(chunk)

                    if not message.get("more_body", False):
                        break

                if (
                    content_lengths
                    and len(body) != int(content_lengths[0])
                ):
                    await reject(
                        400,
                        "Invalid request length.",
                    )
                    return

                delivered = False

                async def replay_receive():
                    nonlocal delivered

                    if not delivered:
                        delivered = True

                        return {
                            "type": "http.request",
                            "body": bytes(body),
                            "more_body": False,
                        }

                    return await receive()

                await self.app(
                    scope,
                    replay_receive,
                    secure_send,
                )

            else:

                await self.app(
                    scope,
                    receive,
                    secure_send,
                )

        except HTTPException as exc:

            if response_started:
                raise

            await reject(
                exc.status_code,
                exc.detail,
            )

        except Exception as exc:

            # Log only the exception type.
            # Never log request bodies or credentials.
            logger.error(
                "Authentication request failed: %s",
                type(exc).__name__,
            )

            if response_started:
                raise

            await reject(
                500,
                "Internal server error.",
            )
