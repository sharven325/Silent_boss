from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class ChatRequest(BaseModel):
    """Request model for chat/query endpoint"""
    query: str = Field(..., min_length=1, description="User query")
    conversation_id: Optional[str] = Field(None, description="Optional conversation ID")
    top_k: Optional[int] = Field(4, ge=1, le=10, description="Number of documents to retrieve")


class TextDocumentRequest(BaseModel):
    """Request model for adding text document"""
    text: str = Field(..., min_length=1, description="Text content to index")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Optional metadata")


class UploadMetadata(BaseModel):
    """Optional metadata for file upload"""
    title: Optional[str] = None
    author: Optional[str] = None
    source: Optional[str] = None
    custom: Optional[Dict[str, Any]] = None
