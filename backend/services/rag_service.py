import logging
from typing import List, Dict, Any, Optional

from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate

from config import settings
from services.llm_factory import LLMFactory

logger = logging.getLogger(__name__)

class RAGService:
    """Service for Retrieval-Augmented Generation"""
    
    def __init__(self, llm_provider: str = None):
        self.llm_provider = llm_provider or settings.default_llm_provider
        self.llm = None
        self.embeddings = None
        self.vector_store = None
        self.qa_chain = None
        
    async def initialize(self):
        """Initialize the RAG service components"""
        logger.info(f"Initializing RAG service with {self.llm_provider} provider")
        
        try:
            # Get LLM provider
            provider = LLMFactory.get_provider(self.llm_provider)
            if not provider:
                logger.warning(f"Provider {self.llm_provider} not available, falling back to OpenAI")
                provider = LLMFactory.get_provider('openai')
                if not provider:
                    raise ValueError("No LLM provider available")
            
            # Check if provider is configured
            if not provider.is_configured():
                logger.warning(f"Provider {self.llm_provider} not configured, falling back to OpenAI")
                openai_provider = LLMFactory.get_provider('openai')
                if openai_provider and openai_provider.is_configured():
                    provider = openai_provider
                    self.llm_provider = 'openai'
                else:
                    raise ValueError("No configured LLM provider available. Please set up API keys.")
            
            # Initialize embeddings
            self.embeddings = provider.get_embeddings()
            
            # Initialize LLM
            self.llm = provider.get_chat_model(
                model_name=settings.model_name,
                temperature=settings.temperature,
                max_tokens=settings.max_tokens
            )
            
            if not self.embeddings or not self.llm:
                raise ValueError(f"Failed to initialize LLM components for provider {self.llm_provider}")
            
        except Exception as e:
            logger.error(f"Error initializing {self.llm_provider} provider: {str(e)}")
            # Fallback to OpenAI if available
            if self.llm_provider != 'openai' and settings.openai_api_key:
                logger.info("Falling back to OpenAI provider")
                self.llm_provider = 'openai'
                provider = LLMFactory.get_provider('openai')
                self.embeddings = provider.get_embeddings()
                self.llm = provider.get_chat_model(
                    model_name=settings.model_name,
                    temperature=settings.temperature,
                    max_tokens=settings.max_tokens
                )
            else:
                raise
        
        # Initialize vector store
        try:
            self.vector_store = Chroma(
                persist_directory=settings.vector_db_path,
                embedding_function=self.embeddings
            )
            logger.info(f"Loaded vector store from {settings.vector_db_path}")
        except Exception as e:
            logger.warning(f"Could not load existing vector store: {str(e)}")
            logger.info("Creating new vector store")
            self.vector_store = Chroma(
                persist_directory=settings.vector_db_path,
                embedding_function=self.embeddings
            )
        
        # Create QA chain with custom prompt
        template = """
        You are a helpful AI assistant that answers questions based on the provided context.
        Use only the following context to answer the question. If you don't know the answer or
        the context doesn't contain the information, say "I don't have enough information to answer this question."
        Don't make up or hallucinate any information that's not in the context.
        
        Context: {context}
        
        Question: {question}
        
        Answer:
        """
        
        prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=template
        )
        
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(
                search_kwargs={"k": settings.top_k_results}
            ),
            return_source_documents=True,
            chain_type_kwargs={
                "prompt": prompt,
            }
        )
        
        # Log QA chain configuration for debugging
        logger.info(f"QA chain configured with prompt input variables: {prompt.input_variables}")
        
        logger.info("RAG service initialized successfully")
    
    async def generate_answer(self, question: str, chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Generate an answer to a question using RAG"""
        if not self.qa_chain:
            raise ValueError("RAG service not properly initialized")
            
        if not question or not question.strip():
            raise ValueError("Question cannot be empty")
            
        if not chat_history:
            chat_history = []
            
        logger.info(f"Generating answer for question: {question}")
        
        try:
            # Format chat history for the prompt
            formatted_history = ""
            for message in chat_history:
                if isinstance(message, dict):
                    if "user" in message:
                        formatted_history += f"Human: {message['user']}\n"
                    if "assistant" in message:
                        formatted_history += f"AI: {message['assistant']}\n"
            
            # Create a formatted query that includes chat history context
            if formatted_history:
                formatted_query = f"Chat History:\n{formatted_history}\nCurrent Question: {question}"
            else:
                formatted_query = question
            
            # Ensure the query is properly formatted and not empty
            if not formatted_query.strip():
                formatted_query = question
            
            # Generate answer with proper input validation
            # RetrievalQA expects 'query' as the default input key, not 'question'
            question_input = {"query": formatted_query}
            logger.debug(f"Invoking QA chain with input keys: {list(question_input.keys())}")
            result = self.qa_chain.invoke(question_input)
            
        except Exception as e:
            logger.error(f"Error in QA chain invocation: {str(e)}")
            raise
        
        # Extract source documents
        source_documents = result.get("source_documents", [])
        sources = []
        
        for doc in source_documents:
            source = {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            sources.append(source)
        
        # Calculate confidence score (simple heuristic based on source relevance)
        confidence_score = min(len(sources) / settings.top_k_results, 1.0) if sources else 0.5
        
        return {
            "answer": result["result"],
            "sources": sources,
            "confidence_score": confidence_score
        }