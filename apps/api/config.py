import os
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
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    CODEX_JWT_SECRET: Optional[str] = None

    DEFAULT_MODEL_PROVIDER: str = "gemini"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-flash-lite-latest"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    GROQ_API_KEY_TEXT: Optional[str] = None
    GROQ_API_KEY_BUILDER: Optional[str] = None
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    def get_groq_key(self, role: str = "text") -> Optional[str]:
        """Resolves the appropriate Groq key based on role (text vs. builder)."""
        clean_role = (role or "text").lower().strip()
        if clean_role in ("builder", "site", "code", "frontend"):
            return self.GROQ_API_KEY_BUILDER or self.GROQ_API_KEY or os.environ.get("GROQ_API_KEY_BUILDER") or os.environ.get("GROQ_API_KEY")
        return self.GROQ_API_KEY_TEXT or self.GROQ_API_KEY or os.environ.get("GROQ_API_KEY_TEXT") or os.environ.get("GROQ_API_KEY")

    # Codex Subagent Team Settings
    CODEX_AGENT_TEAM: str = "off"  # 'on' | 'off'
    CODEX_MODEL_ARCHITECT: str = "gemini:gemini-flash-lite-latest"
    CODEX_MODEL_BACKEND: str = "groq:openai/gpt-oss-120b"
    CODEX_MODEL_FRONTEND: str = "gemini:gemini-flash-lite-latest"
    CODEX_MODEL_CRITIC: str = "gemini:gemini-flash-lite-latest"
    CODEX_MODEL_SECURITY: str = "groq:openai/gpt-oss-120b"
    CODEX_MODEL_MAPPER: str = "gemini:gemini-flash-lite-latest"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

# Sync configured keys to os.environ so all subsystems, agent teams, and providers resolve them
for _key in (
    "GEMINI_API_KEY",
    "OPENAI_API_KEY",
    "GROQ_API_KEY",
    "GROQ_API_KEY_TEXT",
    "GROQ_API_KEY_BUILDER",
    "GEMINI_MODEL",
    "GROQ_MODEL",
    "DEFAULT_MODEL_PROVIDER",
):
    _val = getattr(settings, _key, None)
    if _val and _key not in os.environ:
        os.environ[_key] = str(_val)

