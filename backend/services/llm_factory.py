import logging
from typing import Dict, Any, Optional, Union
from abc import ABC, abstractmethod

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseLLM

from config import settings

logger = logging.getLogger(__name__)

class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def get_chat_model(self, **kwargs) -> BaseLLM:
        """Get chat model instance"""
        pass
    
    @abstractmethod
    def get_embeddings(self, **kwargs) -> Embeddings:
        """Get embeddings model instance"""
        pass
    
    @abstractmethod
    def supports_fine_tuning(self) -> bool:
        """Check if provider supports fine-tuning"""
        pass
    
    @abstractmethod
    def is_configured(self) -> bool:
        """Check if provider is properly configured with API keys"""
        pass
    
    def get_mock_response(self, question: str) -> str:
        """Get mock response when API key is not configured"""
        return f"Mock response from {self.__class__.__name__}: This would answer '{question}' if API key was configured."

class OpenAIProvider(LLMProvider):
    """OpenAI LLM provider"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def is_configured(self) -> bool:
        return bool(self.api_key)
    
    def get_chat_model(self, **kwargs) -> ChatOpenAI:
        if not self.is_configured():
            return None
        return ChatOpenAI(
            openai_api_key=self.api_key,
            model_name=kwargs.get('model_name', settings.model_name),
            temperature=kwargs.get('temperature', settings.temperature),
            max_tokens=kwargs.get('max_tokens', settings.max_tokens)
        )
    
    def get_embeddings(self, **kwargs) -> OpenAIEmbeddings:
        if not self.is_configured():
            return None
        return OpenAIEmbeddings(
            openai_api_key=self.api_key,
            model=kwargs.get('embedding_model', 'text-embedding-ada-002')
        )
    
    def supports_fine_tuning(self) -> bool:
        return True

class AnthropicProvider(LLMProvider):
    """Anthropic Claude LLM provider"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def is_configured(self) -> bool:
        return bool(self.api_key)
    
    def get_chat_model(self, **kwargs) -> ChatAnthropic:
        if not self.is_configured():
            return None
        return ChatAnthropic(
            anthropic_api_key=self.api_key,
            model=kwargs.get('model_name', 'claude-3-sonnet-20240229'),
            temperature=kwargs.get('temperature', settings.temperature),
            max_tokens=kwargs.get('max_tokens', settings.max_tokens)
        )
    
    def get_embeddings(self, **kwargs) -> Embeddings:
        if not self.is_configured():
            return None
        # Anthropic doesn't provide embeddings, fallback to OpenAI
        if hasattr(settings, 'openai_api_key') and settings.openai_api_key:
            return OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
        logger.warning("Anthropic doesn't provide embeddings. Please configure OpenAI API key for embeddings.")
        return None
    
    def supports_fine_tuning(self) -> bool:
        return False

class GoogleProvider(LLMProvider):
    """Google Gemini LLM provider"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def is_configured(self) -> bool:
        return bool(self.api_key)
    
    def get_chat_model(self, **kwargs) -> ChatGoogleGenerativeAI:
        if not self.is_configured():
            return None
        return ChatGoogleGenerativeAI(
            google_api_key=self.api_key,
            model=kwargs.get('model_name', 'gemini-pro'),
            temperature=kwargs.get('temperature', settings.temperature),
            max_output_tokens=kwargs.get('max_tokens', settings.max_tokens)
        )
    
    def get_embeddings(self, **kwargs) -> Embeddings:
        if not self.is_configured():
            return None
        # Google doesn't provide embeddings through LangChain, fallback to OpenAI
        if hasattr(settings, 'openai_api_key') and settings.openai_api_key:
            return OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
        logger.warning("Google doesn't provide embeddings through LangChain. Please configure OpenAI API key for embeddings.")
        return None
    
    def supports_fine_tuning(self) -> bool:
        return True

class LLMFactory:
    """Factory class for creating LLM providers"""
    
    _providers: Dict[str, LLMProvider] = {}
    
    @classmethod
    def register_provider(cls, name: str, provider: LLMProvider):
        """Register a new LLM provider"""
        cls._providers[name] = provider
        logger.info(f"Registered LLM provider: {name}")
    
    @classmethod
    def get_provider(cls, name: str) -> LLMProvider:
        """Get LLM provider by name"""
        if name not in cls._providers:
            raise ValueError(f"Unknown LLM provider: {name}")
        return cls._providers[name]
    
    @classmethod
    def list_providers(cls) -> list:
        """List all registered providers"""
        return list(cls._providers.keys())
    
    @classmethod
    def initialize_providers(cls):
        """Initialize all available providers based on configuration"""
        # OpenAI
        openai_key = getattr(settings, 'openai_api_key', None)
        cls.register_provider('openai', OpenAIProvider(openai_key))
        
        # Anthropic
        anthropic_key = getattr(settings, 'anthropic_api_key', None)
        cls.register_provider('anthropic', AnthropicProvider(anthropic_key))
        
        # Google
        google_key = getattr(settings, 'google_api_key', None)
        cls.register_provider('google', GoogleProvider(google_key))
        
        logger.info(f"Initialized LLM providers: {cls.list_providers()}")

# Initialize providers on module import
LLMFactory.initialize_providers()