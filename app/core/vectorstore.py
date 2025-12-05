import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_chroma import Chroma
from app.config import settings
from app.core.embeddings import get_embeddings
import os


def get_chroma_client():
    """Initialize and return ChromaDB persistent client"""
    # Ensure the persist directory exists
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)

    client = chromadb.PersistentClient(
        path=settings.CHROMA_PERSIST_DIR,
        settings=ChromaSettings(
            anonymized_telemetry=False,
            allow_reset=True
        )
    )
    return client


def get_vectorstore():
    """Initialize and return Chroma vectorstore with embeddings"""
    embeddings = get_embeddings()

    vectorstore = Chroma(
        client=get_chroma_client(),
        collection_name=settings.CHROMA_COLLECTION_NAME,
        embedding_function=embeddings
    )

    return vectorstore
