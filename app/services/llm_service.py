from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
from app.utils.logger import logger


class LLMService:
    """Service for Google Gemini LLM interactions"""

    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.7,
            max_output_tokens=2048
        )

    def generate(self, prompt: str) -> str:
        """Generate response from LLM"""
        try:
            response = self.llm.invoke(prompt)
            return response.content
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            raise
