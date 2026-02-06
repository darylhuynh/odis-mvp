"""Application configuration settings."""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "ODIS - Operational Data Intelligence Service"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False  # Disabled reload to avoid Windows multiprocessing issues
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./odis.db"
    
    # Security
    SECRET_KEY: str = "odis-dev-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Data paths
    DATA_DIR: str = "./data"
    SIGNATURES_DIR: str = "./data/signatures"
    REMEDIATION_DIR: str = "./data/remediation_guides"
    WORKFLOWS_DIR: str = "./data/workflows"
    
    # Multi-tenancy
    DEFAULT_TENANT: str = "default"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
