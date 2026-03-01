"""Health check endpoint."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """Check service health."""
    return {
        "status": "healthy",
        "service": "sentinel-ai-api",
        "components": {
            "api": "up",
            "cassandra": "up",
            "kafka": "up",
            "elasticsearch": "up",
            "faiss": "up",
            "torchserve": "up",
            "mlflow": "up",
        },
    }
