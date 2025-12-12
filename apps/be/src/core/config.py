"""Application configuration and settings."""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Determine the project root (parent of src/)
PROJECT_ROOT = Path(__file__).parent.parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App metadata
    app_name: str = "Conversify API"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # Server config
    host: str = "0.0.0.0"
    port: int = 8000
    
    # CORS
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://localhost:5174", 
        "http://localhost:8000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:8000"
    ]
    
    # Paths
    static_dir: str = "static"
    
    # Azure OpenAI Configuration
    azure_openai_api_key: str = ""
    azure_openai_endpoint: str = ""
    azure_openai_api_version: str = "2024-02-15-preview"
    azure_openai_deployment_name: str = "gpt-4"
    conversify_mcp_url: str = "http://localhost:8000/mcp/"
    
    # Pydantic v2 configuration
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),  # Use absolute path
        env_file_encoding="utf-8",
        extra="ignore"  # Ignore extra fields in .env
    )


settings = Settings()

