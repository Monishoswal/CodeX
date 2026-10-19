import os

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app

client = TestClient(app)

def test_mock_provider_not_importable_from_runtime() -> None:
    """Verify MockProvider is not exported or importable from runtime packages."""
    with pytest.raises(ImportError):
        from engine.compiler.providers import MockProvider  # type: ignore # noqa: F401

    with pytest.raises(ImportError):
        from engine.providers import MockProvider  # type: ignore # noqa: F401


def test_no_canned_csv_sequence_in_compiler_prompts():
    """Verify no prompt in engine/compiler forces the legacy 8-stage CSV pipeline."""
    compiler_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "engine", "compiler")
    assert os.path.isdir(compiler_dir)

    forbidden_patterns = [
        "1. ingest.read_csv",
        "2. validate.required_fields",
        "3. validate.type_check",
        "4. transform.filter",
        "5. aggregate.monthly_totals",
    ]

    for root, _, files in os.walk(compiler_dir):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file)
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    for pattern in forbidden_patterns:
                        assert pattern not in content, f"Forbidden canned CSV pattern found in {path}: {pattern}"


def test_no_legacy_ghostwriter_in_runtime_code():
    """Verify legacy product name is not present in runtime python files (exempting compatibility fallback)."""
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    runtime_dirs = [
        os.path.join(root_dir, "apps", "api"),
        os.path.join(root_dir, "engine"),
        os.path.join(root_dir, "generators"),
    ]

    for search_dir in runtime_dirs:
        for root, _, files in os.walk(search_dir):
            if "tests" in root or "__pycache__" in root:
                continue
            for file in files:
                if file.endswith(".py"):
                    path = os.path.join(root, file)
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        for idx, line in enumerate(f, 1):
                            # Allow explicit backward compatibility fallback checks and forbidden brand guards
                            if any(k in line for k in ("ghostwriter_refresh", "GHOSTWRITER_JWT_SECRET", "ghostwriter.db", "FORBIDDEN_PLATFORM_MONOGRAMS", "brand_name")):
                                continue
                            if "ghostwriter" in line.lower():
                                pytest.fail(f"Legacy product name found in {path}:{idx} -> {line.strip()}")


def test_compiler_requires_key_and_never_invents_output():
    """Verify compiler endpoints return error when provider has no credentials and do not invent mock workflows."""
    from apps.api.config import settings

    saved_gemini = os.environ.pop("GEMINI_API_KEY", None)
    saved_groq = os.environ.pop("GROQ_API_KEY", None)
    saved_provider = os.environ.pop("CODEX_LLM_PROVIDER", None)
    saved_settings_gemini = settings.GEMINI_API_KEY
    saved_settings_groq = settings.GROQ_API_KEY
    settings.GEMINI_API_KEY = None
    settings.GROQ_API_KEY = None

    try:
        res = client.post(
            "/api/compiler/interpret",
            json={"prompt": "Build a court booking app for squash clubs", "provider": "gemini"},
        )
        assert res.status_code in [400, 500]
        data = res.json()
        assert "detail" in data
        assert "Gemini API Key is not configured" in data["detail"] or "API key" in data["detail"]

        res2 = client.post(
            "/api/compiler/compile",
            json={"prompt": "Build a habit streak tracker", "provider": "gemini"},
        )
        assert res2.status_code in [400, 500]
        data2 = res2.json()
        assert "detail" in data2
    finally:
        settings.GEMINI_API_KEY = saved_settings_gemini
        settings.GROQ_API_KEY = saved_settings_groq
        if saved_gemini:
            os.environ["GEMINI_API_KEY"] = saved_gemini
        if saved_groq:
            os.environ["GROQ_API_KEY"] = saved_groq
        if saved_provider:
            os.environ["CODEX_LLM_PROVIDER"] = saved_provider
