"""
Application configuration using Pydantic BaseSettings.
Reads from environment variables and .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    API_TITLE: str = "RAG Pipeline API"
    API_VERSION: str = "0.1.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Database
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "rag_db"
    MONGODB_CONNECT_TIMEOUT_MS: int = 2000

    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384

    # LLM: local mode is the zero-key default; OpenAI remains opt-in.
    LLM_PROVIDER: str = "local"  # local or openai
    LOCAL_MODE: bool = True
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-3.5-turbo"

    # Retrieval
    TOP_K_DOCS: int = 5
    SIMILARITY_THRESHOLD: float = 0.5

    # LangSmith (Phase 2)
    LANGSMITH_API_KEY: Optional[str] = None
    LANGSMITH_PROJECT: str = "rag-pipeline"

    # Support both `python -m uvicorn` from backend/ and the root launcher.
    model_config = SettingsConfigDict(
        env_file=("backend/.env", ".env"),
        case_sensitive=True,
    )

    @property
    def cors_origins(self) -> List[str]:
        """Return configured CORS origins as a normalized list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def has_openai_key(self) -> bool:
        """Return whether a real OpenAI key is configured."""
        return bool(
            self.OPENAI_API_KEY
            and not self.OPENAI_API_KEY.lower().startswith("sk-your-key")
        )


settings = Settings()
