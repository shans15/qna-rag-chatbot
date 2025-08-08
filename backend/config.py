import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    # OpenAI API settings
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # Anthropic API settings
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    
    # Google API settings
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Application settings
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Vector database settings
    vector_db_path: str = os.getenv("VECTOR_DB_PATH", "./data/chroma_db")
    
    # Document storage settings
    document_store_path: str = os.getenv("DOCUMENT_STORE_PATH", "./data/documents")
    
    # Logging settings
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "./logs/app.log")
    
    # LLM settings
    default_llm_provider: str = os.getenv("DEFAULT_LLM_PROVIDER", "openai")
    model_name: str = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
    temperature: float = float(os.getenv("TEMPERATURE", "0.0"))
    max_tokens: int = int(os.getenv("MAX_TOKENS", "1000"))
    
    # RAG settings
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    top_k_results: int = int(os.getenv("TOP_K_RESULTS", "4"))
    
    # Fine-tuning settings
    enable_fine_tuning: bool = os.getenv("ENABLE_FINE_TUNING", "False").lower() == "true"
    fine_tuning_data_limit: int = int(os.getenv("FINE_TUNING_DATA_LIMIT", "1000"))
    
    # AI Agents settings
    enable_ai_agents: bool = os.getenv("ENABLE_AI_AGENTS", "False").lower() == "true"
    max_agent_tasks: int = int(os.getenv("MAX_AGENT_TASKS", "10"))
    
    # Advanced ML settings
    enable_advanced_ml: bool = os.getenv("ENABLE_ADVANCED_ML", "False").lower() == "true"
    ml_models_path: str = os.getenv("ML_MODELS_PATH", "./data/ml_models")
    
    # Security settings
    enable_api_key_auth: bool = os.getenv("ENABLE_API_KEY_AUTH", "False").lower() == "true"
    api_keys: List[str] = os.getenv("API_KEYS", "").split(",") if os.getenv("API_KEYS") else []
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra fields not defined in the model

# Create settings instance
settings = Settings()

# Validate required settings
if not settings.openai_api_key:
    import warnings
    warnings.warn(
        "OpenAI API key not found. Please set OPENAI_API_KEY environment variable."
    )