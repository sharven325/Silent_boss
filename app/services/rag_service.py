from typing import Dict, Any, List
from app.services.vector_service import VectorService
from app.services.llm_service import LLMService
from app.config import settings
from app.utils.logger import logger


class RAGService:
    """Service for RAG (Retrieval-Augmented Generation) operations"""

    def __init__(self):
        self.vector_service = VectorService()
        self.llm_service = LLMService()

    def query(self, query: str, top_k: int = None) -> Dict[str, Any]:
        """Perform RAG query: retrieve relevant documents and generate answer"""
        try:
            if top_k is None:
                top_k = settings.TOP_K_RESULTS

            # Retrieve relevant documents with scores
            results = self.vector_service.similarity_search_with_score(query, k=top_k)

            # Extract documents and scores
            documents = [doc for doc, score in results]
            scores = [score for doc, score in results]

            # Format context from retrieved documents
            context = self._format_context(documents)

            # Generate answer using LLM
            prompt = self._create_prompt(query, context)
            answer = self.llm_service.generate(prompt)

            # Format sources
            sources = self._format_sources(documents, scores)

            result = {
                'query': query,
                'answer': answer,
                'sources': sources
            }

            logger.info(f"RAG query completed: {len(sources)} sources used")
            return result

        except Exception as e:
            logger.error(f"Error in RAG query: {e}")
            raise

    def _format_context(self, documents: List) -> str:
        """Format retrieved documents into context string"""
        context_parts = []
        for idx, doc in enumerate(documents, 1):
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', '')
            page_info = f" (Page {page})" if page else ""

            context_parts.append(
                f"[Source {idx}: {source}{page_info}]\n{doc.page_content}"
            )

        return "\n\n".join(context_parts)

    def _create_prompt(self, query: str, context: str) -> str:
        """Create prompt for LLM with context and query"""
        prompt = f"""You are a helpful AI assistant in a WhatsApp chat. Use the context below to answer the user's question in a natural, conversational way.

IMPORTANT RULES:
- Write like you're texting on WhatsApp - casual and friendly
- NO markdown formatting (no **, ##, -, *, or bullet points)
- Use plain text only with natural line breaks
- Keep it concise and conversational
- If you don't know based on the context, just say you don't know
- Don't make up information
- At the end, mention which documents you used (e.g., "Source: filename.pdf")

Context:
{context}

User's question: {query}

Your response:"""
        return prompt

    def _format_sources(self, documents: List, scores: List[float]) -> List[Dict[str, Any]]:
        """Format source documents with metadata"""
        sources = []
        for doc, score in zip(documents, scores):
            source = {
                'content': doc.page_content,
                'metadata': doc.metadata,
                'relevance_score': float(score) if score else None
            }
            sources.append(source)

        return sources
