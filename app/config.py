"""
Application configuration management using pydantic-settings
Loads configuration from .env file
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables

    Attributes:
        DATABASE_URL: Database connection string
        DATABASE_ECHO: Enable SQLAlchemy query logging
        API_KEYS: List of valid API keys for authentication
        LOG_LEVEL: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        LOG_FILE: Path to log file
    """
    # Database Configuration
    DATABASE_URL: str
    DATABASE_ECHO: bool = False

    # Authentication Configuration
    API_KEYS: str  # Comma-separated string, will be parsed to list

    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def api_keys_list(self) -> List[str]:
        """Parse comma-separated API keys into list"""
        return [key.strip() for key in self.API_KEYS.split(",") if key.strip()]


# Global settings instance
settings = Settings()