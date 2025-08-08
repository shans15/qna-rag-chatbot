import pytest
import os
import sys
from unittest.mock import MagicMock, patch

# Add the parent directory to the path so we can import the modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.rag_service import RAGService


@pytest.fixture
def mock_embeddings():
    mock = MagicMock()
    return mock


@pytest.fixture
def mock_llm():
    mock = MagicMock()
    return mock


@pytest.fixture
def mock_vector_store():
    mock = MagicMock()
    mock.as_retriever.return_value = MagicMock()
    return mock


@pytest.fixture
def mock_qa_chain():
    mock = MagicMock()
    mock.return_value = {
        "result": "This is a test answer",
        "source_documents": [
            MagicMock(page_content="Test content", metadata={"filename": "test.pdf"})
        ]
    }
    return mock


@pytest.fixture
def rag_service(mock_embeddings, mock_llm, mock_vector_store, mock_qa_chain):
    with patch('services.rag_service.OpenAIEmbeddings', return_value=mock_embeddings), \
         patch('services.rag_service.ChatOpenAI', return_value=mock_llm), \
         patch('services.rag_service.Chroma', return_value=mock_vector_store), \
         patch('services.rag_service.RetrievalQA.from_chain_type', return_value=mock_qa_chain):
        
        service = RAGService()
        return service


@pytest.mark.asyncio
async def test_initialize(rag_service, mock_embeddings, mock_llm, mock_vector_store):
    # Test initialization
    await rag_service.initialize()
    
    assert rag_service.embeddings == mock_embeddings
    assert rag_service.llm == mock_llm
    assert rag_service.vector_store == mock_vector_store
    assert rag_service.qa_chain is not None


@pytest.mark.asyncio
async def test_generate_answer(rag_service, mock_qa_chain):
    # Initialize the service
    await rag_service.initialize()
    
    # Set the qa_chain
    rag_service.qa_chain = mock_qa_chain
    
    # Test generate_answer
    question = "What is RAG?"
    chat_history = [{"user": "Hello", "assistant": "Hi there!"}]
    
    result = await rag_service.generate_answer(question, chat_history)
    
    # Verify the result structure
    assert "answer" in result
    assert "sources" in result
    assert "confidence_score" in result
    
    # Verify the answer content
    assert result["answer"] == "This is a test answer"
    
    # Verify that sources were extracted
    assert len(result["sources"]) > 0
    assert "content" in result["sources"][0]
    assert "metadata" in result["sources"][0]
    
    # Verify that confidence score is calculated
    assert 0 <= result["confidence_score"] <= 1.0


@pytest.mark.asyncio
async def test_generate_answer_empty_history(rag_service, mock_qa_chain):
    # Initialize the service
    await rag_service.initialize()
    
    # Set the qa_chain
    rag_service.qa_chain = mock_qa_chain
    
    # Test generate_answer with empty chat history
    question = "What is RAG?"
    
    result = await rag_service.generate_answer(question)
    
    # Verify the result structure
    assert "answer" in result
    assert "sources" in result
    assert "confidence_score" in result