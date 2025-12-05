from fastapi import APIRouter, HTTPException
from app.models.requests import ChatRequest
from app.models.responses import ChatResponse, SourceDocument
from app.services.rag_service import RAGService
from app.utils.logger import logger

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat/query endpoint with RAG"""
    try:
        logger.info(f"Received chat query: {request.query[:50]}...")

        # Initialize RAG service
        rag_service = RAGService()

        # Perform RAG query
        result = rag_service.query(
            query=request.query,
            top_k=request.top_k
        )

        # Format sources
        sources = [
            SourceDocument(
                content=source['content'],
                metadata=source['metadata'],
                relevance_score=source.get('relevance_score')
            )
            for source in result['sources']
        ]

        return ChatResponse(
            query=result['query'],
            answer=result['answer'],
            sources=sources,
            conversation_id=request.conversation_id
        )

    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")
