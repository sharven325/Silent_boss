from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import os
import shutil
from datetime import datetime
import json

from app.models.requests import TextDocumentRequest
from app.models.responses import DocumentResponse
from app.services.document_service import DocumentService
from app.services.vector_service import VectorService
from app.config import settings
from app.utils.logger import logger

router = APIRouter()

# Ensure uploads directory exists
UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/documents/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    metadata: Optional[str] = Form(None)
):
    """Upload and process document file (PDF, TXT, DOCX)"""
    try:
        # Validate file type
        file_ext = file.filename.split('.')[-1].lower()
        if file_ext not in ['pdf', 'txt', 'docx']:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file_ext}. Supported: PDF, TXT, DOCX"
            )

        # Validate file size
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if file_size > max_size:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max size: {settings.MAX_FILE_SIZE_MB}MB"
            )

        # Save uploaded file temporarily
        temp_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"File uploaded: {file.filename} ({file_size} bytes)")

        # Parse metadata if provided
        custom_metadata = None
        if metadata:
            try:
                custom_metadata = json.loads(metadata)
            except json.JSONDecodeError:
                logger.warning("Invalid metadata JSON, ignoring")

        # Process document
        document_service = DocumentService()
        processed = document_service.process_file(
            file_path=temp_path,
            file_type=file_ext,
            filename=file.filename,
            custom_metadata=custom_metadata
        )

        # Add to vector store
        vector_service = VectorService()
        vector_service.add_documents(
            texts=processed['chunks'],
            metadatas=processed['metadatas']
        )

        # Clean up temp file
        os.remove(temp_path)

        # Prepare response metadata
        response_metadata = {
            "file_size_bytes": file_size,
            "processed_at": datetime.utcnow().isoformat()
        }

        if 'pages' in processed['parsed_data']:
            response_metadata['pages'] = processed['parsed_data']['pages']

        return DocumentResponse(
            success=True,
            message="Document processed successfully",
            document_id=processed['document_id'],
            filename=processed['filename'],
            chunks_created=processed['chunks_created'],
            metadata=response_metadata
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        # Clean up temp file if exists
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@router.post("/documents/text", response_model=DocumentResponse)
async def add_text_document(request: TextDocumentRequest):
    """Add text document directly"""
    try:
        logger.info(f"Received text document: {len(request.text)} characters")

        # Process text
        document_service = DocumentService()
        processed = document_service.process_text(
            text=request.text,
            custom_metadata=request.metadata
        )

        # Add to vector store
        vector_service = VectorService()
        vector_service.add_documents(
            texts=processed['chunks'],
            metadatas=processed['metadatas']
        )

        # Prepare response metadata
        response_metadata = {
            "character_count": processed['character_count'],
            "processed_at": datetime.utcnow().isoformat()
        }

        if request.metadata:
            response_metadata['custom'] = request.metadata

        return DocumentResponse(
            success=True,
            message="Text document processed successfully",
            document_id=processed['document_id'],
            filename=None,
            chunks_created=processed['chunks_created'],
            metadata=response_metadata
        )

    except Exception as e:
        logger.error(f"Error adding text document: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing text: {str(e)}")


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete document by ID"""
    try:
        logger.info(f"Deleting document: {document_id}")

        vector_service = VectorService()
        success = vector_service.delete_documents(document_id)

        if success:
            return {
                "success": True,
                "message": "Document deleted successfully",
                "document_id": document_id
            }
        else:
            raise HTTPException(status_code=404, detail="Document not found")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")


@router.get("/documents")
async def list_documents():
    """List all indexed documents"""
    try:
        vector_service = VectorService()
        count = vector_service.get_collection_count()

        return {
            "total": count,
            "message": f"Total documents indexed: {count}"
        }

    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")
