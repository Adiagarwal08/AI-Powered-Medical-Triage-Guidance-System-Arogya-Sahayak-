"""
Configuration management using Pydantic Settings
"""
import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    google_api_key: Optional[str] = Field(default=None, alias="GOOGLE_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    huggingface_api_key: Optional[str] = Field(default=None, alias="HUGGINGFACE_API_KEY")
    
    # Vector Database
    vector_db_type: str = Field(default="chroma", alias="VECTOR_DB_TYPE")
    vector_db_path: str = Field(default="./data/vector_db", alias="VECTOR_DB_PATH")
    
    # Logging
    log_db_path: str = Field(default="./data/logs.db", alias="LOG_DB_PATH")
    log_json_path: str = Field(default="./data/logs.json", alias="LOG_JSON_PATH")
    
    # LLM Configuration
    llm_provider: str = Field(default="google", alias="LLM_PROVIDER")
    llm_model: str = Field(default="gemini-2.5-flash", alias="LLM_MODEL")
    embedding_provider: str = Field(default="openai", alias="EMBEDDING_PROVIDER")
    embedding_model: str = Field(default="text-embedding-3-small", alias="EMBEDDING_MODEL")
    temperature: float = Field(default=0.3, alias="TEMPERATURE")
    
    # RAG Configuration
    top_k_retrieval: int = Field(default=5, alias="TOP_K_RETRIEVAL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

