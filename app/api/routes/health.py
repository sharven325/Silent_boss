from fastapi import APIRouter
from app.models.responses import HealthResponse
from app.services.vector_service import VectorService
from app.utils.logger import logger

router = APIRouter()


@router.get("/", response_model=HealthResponse)
@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Check vector store connection
        vector_service = VectorService()
        count = vector_service.get_collection_count()
        vectorstore_status = f"connected ({count} documents)"
    except Exception as e:
        logger.error(f"Vector store health check failed: {e}")
        vectorstore_status = "error"

    return HealthResponse(
        status="healthy",
        version="1.0.0",
        vectorstore_status=vectorstore_status
    )
