from typing import Dict, Any, List
import os
import uuid
from datetime import datetime
from app.utils.file_parser import FileParser
from app.utils.text_splitter import split_text
from app.utils.logger import logger


class DocumentService:
    """Service for document processing"""

    @staticmethod
    def process_file(file_path: str, file_type: str, filename: str, custom_metadata: Dict = None) -> Dict[str, Any]:
        """Process uploaded file and prepare for indexing"""
        try:
            # Parse file
            parsed_data = FileParser.parse_file(file_path, file_type)
            text = parsed_data['text']

            # Split text into chunks
            chunks = split_text(text)

            # Generate document ID
            document_id = str(uuid.uuid4())
            created_at = datetime.utcnow().isoformat()

            # Prepare metadata for each chunk
            metadatas = []
            for idx, chunk in enumerate(chunks):
                metadata = {
                    'document_id': document_id,
                    'source': filename,
                    'file_type': file_type,
                    'chunk_index': idx,
                    'total_chunks': len(chunks),
                    'created_at': created_at
                }

                # Add page number if available (for PDFs)
                if 'page_contents' in parsed_data:
                    # Simple heuristic: assign chunks to pages based on content position
                    metadata['page'] = min(idx + 1, parsed_data.get('pages', 1))

                # Add custom metadata
                if custom_metadata:
                    metadata['custom_metadata'] = custom_metadata

                metadatas.append(metadata)

            result = {
                'document_id': document_id,
                'filename': filename,
                'chunks': chunks,
                'metadatas': metadatas,
                'chunks_created': len(chunks),
                'parsed_data': parsed_data
            }

            logger.info(f"Processed file {filename}: {len(chunks)} chunks created")
            return result

        except Exception as e:
            logger.error(f"Error processing file: {e}")
            raise

    @staticmethod
    def process_text(text: str, custom_metadata: Dict = None) -> Dict[str, Any]:
        """Process text input and prepare for indexing"""
        try:
            # Split text into chunks
            chunks = split_text(text)

            # Generate document ID
            document_id = str(uuid.uuid4())
            created_at = datetime.utcnow().isoformat()

            # Prepare metadata for each chunk
            metadatas = []
            for idx, chunk in enumerate(chunks):
                metadata = {
                    'document_id': document_id,
                    'source': 'text_input',
                    'file_type': 'text',
                    'chunk_index': idx,
                    'total_chunks': len(chunks),
                    'created_at': created_at
                }

                # Add custom metadata
                if custom_metadata:
                    metadata.update(custom_metadata)

                metadatas.append(metadata)

            result = {
                'document_id': document_id,
                'chunks': chunks,
                'metadatas': metadatas,
                'chunks_created': len(chunks),
                'character_count': len(text)
            }

            logger.info(f"Processed text input: {len(chunks)} chunks created")
            return result

        except Exception as e:
            logger.error(f"Error processing text: {e}")
            raise
