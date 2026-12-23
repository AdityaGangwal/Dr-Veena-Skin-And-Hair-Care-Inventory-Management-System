from fastapi.exceptions import RequestValidationError

from app.modules.auth.router import (
    router as auth_router,
)

from app.modules.auth.runtime import lifespan

from app.modules.auth.middleware import (
    AuthSecurityMiddleware,
)

from app.modules.auth.error_handlers import (
    safe_validation_error_handler,
)
import logging
from fastapi.exceptions import RequestValidationError

from app.modules.auth.router import router as auth_router
from app.modules.auth.runtime import lifespan
from app.modules.auth.middleware import AuthSecurityMiddleware
from app.modules.auth.error_handlers import safe_validation_error_handler
from fastapi import FastAPI, Response, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings
from app.db.dependencies import DatabaseSession


settings = get_settings()
logger = logging.getLogger(__name__)


class RootResponse(BaseModel):
    message: str
    version: str


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class ReadinessResponse(BaseModel):
    status: str
    database: str


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Backend API for Dr. Veena's Skin & Hair Care "
        "business management system."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,    
)

app.add_middleware(AuthSecurityMiddleware)

app.add_exception_handler(
    RequestValidationError,
    safe_validation_error_handler,
)

app.include_router(auth_router)



@app.get("/", response_model=RootResponse, tags=["System"])
def root() -> RootResponse:
    return RootResponse(
        message="Welcome to Veena Business OS API",
        version=app.version
    )


@app.get(
    "/api/v1/health",
    response_model=HealthResponse,
    tags=["System"]
)
def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service="veena-business-os-backend",
        version=app.version
    )


@app.get(
    "/api/v1/ready",
    response_model=ReadinessResponse,
    responses={
        503: {
            "model": ReadinessResponse,
            "description": "Database unavailable"
        }
    },
    tags=["System"]
)
def readiness_check(
    db: DatabaseSession,
    response: Response
) -> ReadinessResponse:

    try:
        db.execute(text("SELECT 1")).scalar_one()

        return ReadinessResponse(
            status="ready",
            database="connected"
        )

    except SQLAlchemyError as error:
        logger.warning(
            "Database readiness check failed: %s",
            type(error).__name__
        )

        response.status_code = (
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

        return ReadinessResponse(
            status="not_ready",
            database="unavailable"
        )
