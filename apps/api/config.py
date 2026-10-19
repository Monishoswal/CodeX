import shutil
import uuid
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

# Unique session ID generated on every server startup
SERVER_INSTANCE_ID = str(uuid.uuid4())

# Auto-migrate ghostwriter.db to codex.db if needed
_legacy_db = Path("ghostwriter.db")
_codex_db = Path("codex.db")
if not _codex_db.exists() and _legacy_db.exists():
    try:
        shutil.copy2(_legacy_db, _codex_db)
    except Exception:
        pass


class Settings(BaseSettings):
    PRODUCT_NAME: str = "Codex"
    PROJECT_NAME: str = "Codex API"
    VERSION: str = "0.1.0"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    DATABASE_URL: str = "sqlite:///./codex.db"
    ENVIRONMENT: str = "development"

    DEFAULT_MODEL_PROVIDER: str = "gemini"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    # Codex Subagent Team Settings
    CODEX_AGENT_TEAM: str = "off"  # 'on' | 'off'
    CODEX_MODEL_ARCHITECT: str = "gemini:gemini-3.5-flash-lite"
    CODEX_MODEL_BACKEND: str = "groq:llama-3.3-70b-versatile"
    CODEX_MODEL_FRONTEND: str = "gemini:gemini-3.5-flash-lite"
    CODEX_MODEL_CRITIC: str = "gemini:gemini-3.8-flash"
    CODEX_MODEL_SECURITY: str = "groq:llama-3.3-70b-versatile"
    CODEX_MODEL_MAPPER: str = "gemini:gemini-3.5-flash-lite"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
