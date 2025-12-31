"""Configuration settings for TenderDoot backend."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "TenderDoot"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/tenderdoot"

    # Vector database settings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    VECTOR_DIMENSION: int = 384

    # AI/LLM Settings
    ANTHROPIC_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    LLM_MODEL: str = "claude-3-haiku-20240307"

    # Indian Government Tender APIs
    GEM_API_URL: str = "https://gem.gov.in/api"
    EPROCURE_API_URL: str = "https://eprocure.gov.in/cppp/rulesandprocs"

    # Search settings
    MAX_SEARCH_RESULTS: int = 50
    SIMILARITY_THRESHOLD: float = 0.6

    # JWT Settings
    SECRET_KEY: str = "tenderdoot-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
