from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class SourceDocument(BaseModel):
    """Model for source document in chat response"""
    content: str = Field(..., description="Retrieved chunk content")
    metadata: Dict[str, Any] = Field(..., description="Document metadata")
    relevance_score: Optional[float] = Field(None, description="Similarity score")


class ChatResponse(BaseModel):
    """Response model for chat/query endpoint"""
    query: str = Field(..., description="Original user query")
    answer: str = Field(..., description="Generated answer")
    sources: List[SourceDocument] = Field(..., description="Source documents used")
    conversation_id: Optional[str] = Field(None, description="Conversation ID")


class DocumentResponse(BaseModel):
    """Response model for document upload/text endpoints"""
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Status message")
    document_id: str = Field(..., description="Unique document ID")
    filename: Optional[str] = Field(None, description="Original filename")
    chunks_created: int = Field(..., description="Number of chunks created")
    metadata: Dict[str, Any] = Field(..., description="Document metadata")


class DocumentListItem(BaseModel):
    """Model for document list item"""
    document_id: str
    filename: Optional[str] = None
    chunks: int
    created_at: str
    metadata: Dict[str, Any]


class DocumentListResponse(BaseModel):
    """Response model for document list endpoint"""
    total: int
    documents: List[DocumentListItem]


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str = Field(..., description="Health status")
    version: str = Field(..., description="API version")
    vectorstore_status: str = Field(..., description="Vectorstore connection status")
