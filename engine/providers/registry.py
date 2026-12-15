import os
from typing import Any, Dict, List, Optional

from engine.providers.base import ModelProvider
from engine.providers.gemini_provider import GeminiProvider
from engine.providers.groq_provider import GroqProvider

STAGE_ENV_KEYS: Dict[str, str] = {
    "understand": "CODEX_MODEL_UNDERSTAND",
    "plan": "CODEX_MODEL_PLAN",
    "build": "CODEX_MODEL_CODE",
    "look": "CODEX_MODEL_VISION",
    "repair": "CODEX_MODEL_REPAIR",
    "report": "CODEX_MODEL_REPORT",
}

STAGE_DEFAULTS: Dict[str, Dict[str, str]] = {
    "understand": {"provider": "gemini", "model": "gemini-flash-lite-latest"},
    "plan": {"provider": "gemini", "model": "gemini-flash-lite-latest"},
    "build": {"provider": "gemini", "model": "gemini-flash-lite-latest"},
    "look": {"provider": "gemini", "model": "gemini-flash-lite-latest"},
    "repair": {"provider": "gemini", "model": "gemini-flash-lite-latest"},
    "report": {"provider": "gemini", "model": "gemini-flash-lite-latest"},
}


def create_provider(
    provider_name: str,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
) -> ModelProvider:
    """Factory creating a configured ModelProvider instance."""
    name = (provider_name or "").lower().strip()
    if name in ("fixture", "mock_fixture"):
        from engine.tests.fixtures.fixture_provider import FixtureProvider

        return FixtureProvider()
    elif name == "groq":
        return GroqProvider(model_name=model_name or "", api_key=api_key or "")
    elif name == "gemini":
        return GeminiProvider(model_name=model_name or "", api_key=api_key or "")
    else:
        # Default to Gemini if key available, else Groq
        if os.environ.get("GEMINI_API_KEY"):
            return GeminiProvider(model_name=model_name or "", api_key=api_key or "")
        elif os.environ.get("GROQ_API_KEY"):
            return GroqProvider(model_name=model_name or "", api_key=api_key or "")
        return GeminiProvider(model_name=model_name or "", api_key=api_key or "")


def get_provider_for_stage(
    stage: str,
    preferred_provider: Optional[str] = None,
    api_key: Optional[str] = None,
) -> ModelProvider:
    """
    Resolves the provider for a given build pipeline stage based on per-stage environment
    routing variables and provider capability requirements.
    """
    clean_stage = stage.lower().strip()
    selected = (preferred_provider or os.environ.get("CODEX_LLM_PROVIDER") or "").lower().strip()

    if selected in ("fixture", "mock_fixture"):
        from engine.tests.fixtures.fixture_provider import FixtureProvider

        return FixtureProvider()

    env_var = STAGE_ENV_KEYS.get(clean_stage)
    env_model = os.environ.get(env_var, "").strip() if env_var else ""

    # Stage 5 (look) requires vision capability
    if clean_stage == "look":
        # Always route to vision capable provider (Gemini)
        return GeminiProvider(
            model_name=env_model or "gemini-flash-lite-latest",
            api_key=api_key or "",
        )

    provider: ModelProvider
    if selected == "groq":
        provider = GroqProvider(
            model_name=env_model or os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b"),
            api_key=api_key or "",
        )
    elif selected == "gemini":
        provider = GeminiProvider(
            model_name=env_model or os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest"),
            api_key=api_key or "",
        )
    else:
        # Resolve by available keys
        if os.environ.get("GROQ_API_KEY") and not os.environ.get("GEMINI_API_KEY"):
            provider = GroqProvider(
                model_name=env_model or os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b"),
                api_key=api_key or "",
            )
        else:
            provider = GeminiProvider(
                model_name=env_model or os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest"),
                api_key=api_key or "",
            )

    # If this is Stage 3 Build, verify function calling capability
    if clean_stage == "build":
        cap = provider.test_capabilities()
        if not cap.supports_function_calling:
            raise RuntimeError(
                f"Configured model '{provider.model_name}' on provider '{cap.name}' "
                "does not support function calling required for autonomous code generation."
            )

    return provider


def list_configured_providers() -> List[Dict[str, Any]]:
    """Returns metadata for all configured providers in the current environment."""
    providers = []
    if os.environ.get("GEMINI_API_KEY"):
        providers.append({
            "name": "gemini",
            "model": os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest"),
            "has_key": True,
            "supports_vision": True,
        })
    if os.environ.get("GROQ_API_KEY"):
        providers.append({
            "name": "groq",
            "model": os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b"),
            "has_key": True,
            "supports_vision": False,
        })
    return providers
