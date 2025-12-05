from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.config import settings
from typing import List


def get_text_splitter():
    """Initialize and return RecursiveCharacterTextSplitter"""
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len
    )


def split_text(text: str) -> List[str]:
    """Split text into chunks"""
    splitter = get_text_splitter()
    chunks = splitter.split_text(text)
    return chunks
