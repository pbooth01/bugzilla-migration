"""
FastAPI Demo Application
A modern API application demonstrating migration from Bugzilla

Migrated from:
    - bugzilla/Bugzilla/WebService/*.pm
    - bugzilla/Bugzilla/WebService/Server/REST/Resources/*.pm
"""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.routes.bugs import router as bugs_router


class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Health status")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "status": "healthy"
            }]
        }
    }


class RootResponse(BaseModel):
    """Root endpoint response model"""
    message: str = Field(..., description="Welcome message")
    status: str = Field(..., description="Application status")
    version: str = Field(..., description="Application version")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "message": "Welcome to FastAPI Demo",
                "status": "running",
                "version": "0.1.0"
            }]
        }
    }


app = FastAPI(
    title="FastAPI Demo",
    description="Modern API application for Bugzilla migration demo",
    version="0.1.0"
)

# Include routers
# Migrated from: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm
app.include_router(bugs_router)


@app.get("/", response_model=RootResponse)
async def root() -> RootResponse:
    """Root endpoint with Pydantic response model"""
    return RootResponse(
        message="Welcome to FastAPI Demo",
        status="running",
        version="0.1.0"
    )


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint with Pydantic response model"""
    return HealthResponse(status="healthy")
