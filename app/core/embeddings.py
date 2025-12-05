from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.config import settings


def get_embeddings():
    """Initialize and return Google Generative AI embeddings"""
    return GoogleGenerativeAIEmbeddings(
        model=settings.GEMINI_EMBEDDING_MODEL,
        google_api_key=settings.GOOGLE_API_KEY
    )
