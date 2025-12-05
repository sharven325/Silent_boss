from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import health, documents, chat, whatsapp
from app.utils.logger import logger

# Initialize FastAPI app
app = FastAPI(
    title="WhatsApp RAG Backend",
    description="RAG backend for WhatsApp-style chat interface using LangChain and Google Gemini",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(documents.router, prefix="/api", tags=["Documents"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(whatsapp.router, prefix="/api", tags=["WhatsApp"])


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("Starting WhatsApp RAG Backend...")
    logger.info(f"CORS origins: {settings.cors_origins_list}")
    logger.info(f"ChromaDB persist directory: {settings.CHROMA_PERSIST_DIR}")
    logger.info(f"WhatsApp webhook enabled for Phone ID: {settings.WHATSAPP_PHONE_NUMBER_ID}")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("Shutting down WhatsApp RAG Backend...")
