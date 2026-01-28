"""
Application configuration using pydantic-settings.
Loads from environment variables with sensible defaults.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4-turbo-preview"
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./data/app.db"
    
    # Application
    debug: bool = True
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    
    # File Upload
    max_file_size_mb: int = 10
    allowed_extensions: List[str] = ["pdf"]
    
    # Preferences
    max_summary_tokens: int = 800
    max_specific_rules: int = 10
    max_raw_feedback: int = 50
    regeneration_threshold: int = 10  # Full regeneration every N feedbacks
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def max_file_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.max_file_size_mb * 1024 * 1024
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Using lru_cache ensures settings are loaded once and reused.
    """
    return Settings()

