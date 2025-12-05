from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class DocumentMetadata(BaseModel):
    """Model for document metadata"""
    document_id: str
    source: str
    file_type: Optional[str] = None
    created_at: str
    custom_metadata: Optional[Dict[str, Any]] = None


class ChunkMetadata(BaseModel):
    """Model for chunk metadata"""
    document_id: str
    source: str
    file_type: Optional[str] = None
    page: Optional[int] = None
    chunk_index: int
    total_chunks: int
    created_at: str
    custom_metadata: Optional[Dict[str, Any]] = None
