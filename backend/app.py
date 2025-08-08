import logging
import os
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from config import settings
from services.rag_service import RAGService
from services.document_service import DocumentService
from api.advanced_endpoints import router as advanced_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(settings.log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="A Retrieval-Augmented Generation API for answering questions based on documents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
document_service = DocumentService()
rag_service = RAGService()

# Include advanced endpoints
app.include_router(advanced_router, prefix="/api/advanced", tags=["advanced"])

# Pydantic models for request/response
class ChatRequest(BaseModel):
    question: str
    chat_history: Optional[List[Dict[str, str]]] = []
    
class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    confidence_score: float

class WebsiteProcessRequest(BaseModel):
    url: str

class WebsiteProcessResponse(BaseModel):
    document_id: str
    url: str
    status: str
    message: str

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting RAG Chatbot API")
    os.makedirs(settings.vector_db_path, exist_ok=True)
    os.makedirs(settings.document_store_path, exist_ok=True)
    os.makedirs(os.path.dirname(settings.log_file), exist_ok=True)
    
    # Initialize services
    await document_service.initialize()
    await rag_service.initialize()
    
    logger.info("RAG Chatbot API started successfully")

@app.post("/api/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a document (PDF or text) to be processed and indexed"""
    try:
        # Read file content
        file_content = await file.read()
        document_id = await document_service.process_document(file_content, file.filename)
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            status="success",
            message="Document uploaded and processed successfully"
        )
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process a chat request and return an answer based on the documents"""
    try:
        result = await rag_service.generate_answer(
            question=request.question,
            chat_history=request.chat_history
        )
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence_score=result["confidence_score"]
        )
    except Exception as e:
        logger.error(f"Error generating answer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents", response_model=List[Dict[str, Any]])
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = await document_service.list_documents()
        return documents
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document by ID"""
    try:
        await document_service.delete_document(document_id)
        return {"status": "success", "message": f"Document {document_id} deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/websites/process", response_model=WebsiteProcessResponse)
async def process_website(request: WebsiteProcessRequest):
    """Process a website URL and add its content to the vector store"""
    try:
        document_id = await document_service.process_website(request.url)
        return WebsiteProcessResponse(
            document_id=document_id,
            url=request.url,
            status="success",
            message=f"Website {request.url} processed successfully"
        )
    except Exception as e:
        logger.error(f"Error processing website: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app", 
        host=settings.app_host, 
        port=settings.app_port,
        reload=settings.debug
    )