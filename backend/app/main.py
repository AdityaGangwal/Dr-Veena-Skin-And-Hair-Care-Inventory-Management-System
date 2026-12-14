from fastapi import FastAPI
from pydantic import BaseModel


# Response schemas
class RootResponse(BaseModel):
    message: str
    version: str


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


# Application initialization
app = FastAPI(
    title="Veena Business OS API",
    description=(
        "Backend API for Dr. Veena's Skin & Hair Care "
        "business management system."
    ),
    version="0.1.0",
)


# Root endpoint
@app.get("/", response_model=RootResponse, tags=["System"])
def root() -> RootResponse:
    return RootResponse(
        message="Welcome to Veena Business OS API",
        version=app.version,
    )


# Health check endpoint
@app.get("/api/v1/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service="veena-business-os-backend",
        version=app.version,
    )
