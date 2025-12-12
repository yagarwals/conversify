"""Default API routes."""
from fastapi import APIRouter


router = APIRouter(tags=["default"])


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "conversify-be",
        "version": "0.1.0"
    }


@router.get("/api/ping")
async def get_data():
    """Sample data endpoint."""
    return {
        "message": "pong"
    }

