import logging
import os
import uuid
from typing import List, Dict, Any, Union
from datetime import datetime

from langchain.document_loaders import (
    PyPDFLoader,
    TextLoader,
    WebBaseLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain.vectorstores import Chroma

from config import settings

logger = logging.getLogger(__name__)

class DocumentService:
    """Service for document processing and management"""
    
    def __init__(self):
        self.document_store_path = settings.document_store_path
        self.vector_db_path = settings.vector_db_path
        self.embeddings = None
        self.vector_store = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
    
    async def initialize(self):
        """Initialize the document service"""
        logger.info("Initializing document service")
        
        # Create directories if they don't exist
        os.makedirs(self.document_store_path, exist_ok=True)
        
        # Initialize OpenAI embeddings
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.openai_api_key
        )
        
        # Initialize vector store
        try:
            self.vector_store = Chroma(
                persist_directory=self.vector_db_path,
                embedding_function=self.embeddings
            )
            logger.info(f"Loaded vector store from {self.vector_db_path}")
        except Exception as e:
            logger.warning(f"Could not load existing vector store: {str(e)}")
            logger.info("Creating new vector store")
            self.vector_store = Chroma(
                persist_directory=self.vector_db_path,
                embedding_function=self.embeddings
            )
        
        logger.info("Document service initialized successfully")
    
    async def process_document(self, file_content: bytes, filename: str) -> str:
        """Process a document and add it to the vector store"""
        logger.info(f"Processing document: {filename}")
        
        # Generate a unique ID for the document
        document_id = str(uuid.uuid4())
        
        # Determine file type and use appropriate loader
        file_extension = os.path.splitext(filename)[1].lower()
        
        # Save the file
        file_path = os.path.join(self.document_store_path, f"{document_id}{file_extension}")
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Load and process the document
        documents = []
        try:
            if file_extension == ".pdf":
                loader = PyPDFLoader(file_path)
                documents = loader.load()
            elif file_extension in [".txt", ".md", ".html"]:
                loader = TextLoader(file_path)
                documents = loader.load()
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            # Add metadata to chunks
            for chunk in chunks:
                chunk.metadata["document_id"] = document_id
                chunk.metadata["filename"] = filename
                chunk.metadata["upload_time"] = datetime.now().isoformat()
            
            # Add chunks to vector store
            self.vector_store.add_documents(chunks)
            self.vector_store.persist()
            
            # Save document metadata
            metadata = {
                "document_id": document_id,
                "filename": filename,
                "file_path": file_path,
                "upload_time": datetime.now().isoformat(),
                "chunk_count": len(chunks)
            }
            
            metadata_path = os.path.join(self.document_store_path, f"{document_id}.metadata.json")
            import json
            with open(metadata_path, "w") as f:
                json.dump(metadata, f)
            
            logger.info(f"Document processed successfully: {document_id}")
            return document_id
            
        except Exception as e:
            # Clean up on failure
            if os.path.exists(file_path):
                os.remove(file_path)
            logger.error(f"Error processing document: {str(e)}")
            raise
    
    async def process_website(self, url: str) -> str:
        """Process a website and add it to the vector store"""
        logger.info(f"Processing website: {url}")
        
        # Generate a unique ID for the document
        document_id = str(uuid.uuid4())
        
        try:
            # Load website content
            loader = WebBaseLoader(url)
            documents = loader.load()
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            # Add metadata to chunks
            for chunk in chunks:
                chunk.metadata["document_id"] = document_id
                chunk.metadata["source_url"] = url
                chunk.metadata["upload_time"] = datetime.now().isoformat()
            
            # Add chunks to vector store
            self.vector_store.add_documents(chunks)
            self.vector_store.persist()
            
            # Save document metadata
            metadata = {
                "document_id": document_id,
                "source_url": url,
                "upload_time": datetime.now().isoformat(),
                "chunk_count": len(chunks)
            }
            
            metadata_path = os.path.join(self.document_store_path, f"{document_id}.metadata.json")
            import json
            with open(metadata_path, "w") as f:
                json.dump(metadata, f)
            
            logger.info(f"Website processed successfully: {document_id}")
            return document_id
            
        except Exception as e:
            logger.error(f"Error processing website: {str(e)}")
            raise
    
    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in the document store"""
        documents = []
        
        try:
            # Find all metadata files
            for filename in os.listdir(self.document_store_path):
                if filename.endswith(".metadata.json"):
                    metadata_path = os.path.join(self.document_store_path, filename)
                    import json
                    with open(metadata_path, "r") as f:
                        metadata = json.load(f)
                        documents.append(metadata)
        except Exception as e:
            logger.error(f"Error listing documents: {str(e)}")
            raise
        
        return documents
    
    async def delete_document(self, document_id: str) -> None:
        """Delete a document from the document store and vector store"""
        logger.info(f"Deleting document: {document_id}")
        
        try:
            # Find metadata file
            metadata_path = os.path.join(self.document_store_path, f"{document_id}.metadata.json")
            if not os.path.exists(metadata_path):
                raise ValueError(f"Document not found: {document_id}")
            
            # Load metadata
            import json
            with open(metadata_path, "r") as f:
                metadata = json.load(f)
            
            # Delete document file if it exists
            if "file_path" in metadata and os.path.exists(metadata["file_path"]):
                os.remove(metadata["file_path"])
            
            # Delete metadata file
            os.remove(metadata_path)
            
            # Delete from vector store
            # Note: Chroma doesn't have a direct delete by metadata method,
            # so we need to recreate the vector store without the deleted document
            # This is a limitation of the current implementation
            # In a production system, we would use a vector store that supports deletion
            
            # For now, we'll just log this limitation
            logger.warning(f"Document {document_id} removed from document store, but not from vector store")
            logger.warning("To fully remove from vector store, you need to rebuild the vector store")
            
            logger.info(f"Document deleted successfully: {document_id}")
        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
            raise