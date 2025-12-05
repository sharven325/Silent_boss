from typing import List, Dict, Any
from langchain.schema import Document
from app.core.vectorstore import get_vectorstore
from app.utils.logger import logger
import uuid


class VectorService:
    """Service for ChromaDB vector operations"""

    def __init__(self):
        self.vectorstore = get_vectorstore()

    def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]]) -> List[str]:
        """Add documents to vector store"""
        try:
            documents = [
                Document(page_content=text, metadata=metadata)
                for text, metadata in zip(texts, metadatas)
            ]

            ids = self.vectorstore.add_documents(documents)
            logger.info(f"Added {len(ids)} documents to vector store")
            return ids
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise

    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """Search for similar documents"""
        try:
            results = self.vectorstore.similarity_search(query, k=k)
            logger.info(f"Found {len(results)} similar documents for query")
            return results
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            raise

    def similarity_search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        """Search for similar documents with relevance scores"""
        try:
            results = self.vectorstore.similarity_search_with_score(query, k=k)
            logger.info(f"Found {len(results)} documents with scores")
            return results
        except Exception as e:
            logger.error(f"Error in similarity search with score: {e}")
            raise

    def delete_documents(self, document_id: str) -> bool:
        """Delete documents by document_id from metadata"""
        try:
            # ChromaDB delete by filter
            self.vectorstore.delete(
                filter={"document_id": document_id}
            )
            logger.info(f"Deleted documents with document_id: {document_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            raise

    def get_collection_count(self) -> int:
        """Get total number of documents in collection"""
        try:
            collection = self.vectorstore._collection
            count = collection.count()
            return count
        except Exception as e:
            logger.error(f"Error getting collection count: {e}")
            return 0
