"""Application-lifetime authentication resources."""

from contextlib import asynccontextmanager
from threading import BoundedSemaphore

from fastapi import FastAPI

from app.core.config import get_settings

from app.modules.auth.auth_service import (
    generate_dummy_password_hash,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize authentication resources at startup."""

    settings = get_settings()

    app.state.password_semaphore = BoundedSemaphore(
        settings.AUTH_MAX_CONCURRENT_PASSWORD_CHECKS
    )

    app.state.dummy_password_hash = (
        generate_dummy_password_hash()
    )

    try:
        yield

    finally:
        del app.state.password_semaphore
        del app.state.dummy_password_hash
