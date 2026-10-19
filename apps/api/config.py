import uuid
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

# Unique session ID generated on every server startup
SERVER_INSTANCE_ID = str(uuid.uuid4())


class Settings(BaseSettings):
    PROJECT_NAME: str = "CodeX API"
    VERSION: str = "0.1.0"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    DATABASE_URL: str = "sqlite:///./ghostwriter.db"
    ENVIRONMENT: str = "development"

    DEFAULT_MODEL_PROVIDER: str = "gemini"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-3.1-flash-lite"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

