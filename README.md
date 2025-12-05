# WhatsApp RAG Backend

A RAG (Retrieval-Augmented Generation) backend built with FastAPI, LangChain, Google Gemini, and ChromaDB for a WhatsApp-style chat interface.

## Features

- 📄 Document upload support (PDF, TXT, DOCX)
- 💬 Direct text input for indexing
- 🔍 Semantic search with ChromaDB
- 🤖 AI-powered responses using Google Gemini
- 🎯 RESTful API with FastAPI
- 📊 Automatic text chunking and embedding

## Prerequisites

- Python 3.11+
- Google Cloud API Key for Gemini

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and add your Google API key:

```bash
cp .env.example .env
```

Edit `.env` and set:
```env
GOOGLE_API_KEY=your-google-api-key-here
```

**Getting Google API Key:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the Generative Language API
3. Go to APIs & Services > Credentials
4. Create API Key
5. Copy and paste into `.env`

## Running the Server

```bash
python run.py
```

The server will start at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Health Check
```
GET /health
```

### Upload Document
```
POST /api/documents/upload
Content-Type: multipart/form-data

file: [PDF, TXT, or DOCX file]
metadata: [Optional JSON string]
```

### Add Text Document
```
POST /api/documents/text
Content-Type: application/json

{
  "text": "Your text content here",
  "metadata": {
    "title": "Optional title",
    "author": "Optional author"
  }
}
```

### Chat/Query
```
POST /api/chat
Content-Type: application/json

{
  "query": "What is the main topic?",
  "top_k": 4
}
```

### List Documents
```
GET /api/documents
```

### Delete Document
```
DELETE /api/documents/{document_id}
```

## Project Structure

```
RAG-backend/
├── app/
│   ├── api/routes/      # API endpoints
│   ├── core/            # Core components (embeddings, vectorstore)
│   ├── models/          # Pydantic models
│   ├── services/        # Business logic
│   ├── utils/           # Utilities (parsers, text splitters)
│   ├── config.py        # Configuration
│   └── main.py          # FastAPI app
├── data/
│   ├── chromadb/        # Persistent vector store
│   └── uploads/         # Temporary file uploads
├── logs/                # Application logs
├── .env                 # Environment variables
├── requirements.txt     # Python dependencies
├── run.py              # Application runner
└── README.md           # This file
```

## Testing

### Test Health Endpoint
```bash
curl http://localhost:8000/health
```

### Test Text Upload
```bash
curl -X POST http://localhost:8000/api/documents/text \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This is a test document about artificial intelligence and machine learning.",
    "metadata": {"title": "AI Test Doc"}
  }'
```

### Test Chat
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is this document about?",
    "top_k": 4
  }'
```

## Configuration

Edit `.env` to customize:

- `CHUNK_SIZE`: Text chunk size (default: 1000)
- `CHUNK_OVERLAP`: Chunk overlap (default: 200)
- `TOP_K_RESULTS`: Number of retrieved documents (default: 4)
- `MAX_FILE_SIZE_MB`: Maximum upload file size (default: 10)

## Troubleshooting

### Import Errors
Make sure virtual environment is activated and dependencies are installed:
```bash
pip install -r requirements.txt
```

### ChromaDB Errors
Delete the ChromaDB directory and restart:
```bash
rm -rf data/chromadb
python run.py
```

### API Key Errors
Verify your Google API key is correct in `.env` and the Generative Language API is enabled in Google Cloud Console.

## Development

The server runs with hot reload enabled by default. Any code changes will automatically restart the server.

## License

MIT License
