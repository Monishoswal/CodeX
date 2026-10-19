import os
import re
from typing import Any, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from apps.api.config import SERVER_INSTANCE_ID, settings
from engine.compiler.evolver import WorkflowEvolver
from engine.compiler.pipeline import clarify, compile_prompt_to_workflow, interpret
from engine.compiler.providers import (
    GeminiProvider,
    MockProvider,
    ModelProvider,
)
from engine.compiler.schemas import CompilationResult, ProductUnderstanding
from engine.spec import WorkflowSpec
from engine.versioning.diff import WorkflowDiff


def _get_provider(provider_name: str = "gemini", req_api_key: Optional[str] = None) -> ModelProvider:
    name = (provider_name or settings.DEFAULT_MODEL_PROVIDER or "gemini").lower().strip()
    if name == "mock":
        # Retained strictly for automated internal test suites
        return MockProvider()

    if name in ("openai", "ollama"):
        from engine.compiler.providers import OpenAICompatibleProvider

        openai_key = req_api_key or settings.OPENAI_API_KEY or os.environ.get("OPENAI_API_KEY", "")
        base_url = settings.OPENAI_BASE_URL or os.environ.get("OPENAI_BASE_URL", "")
        if not openai_key:
            raise HTTPException(
                status_code=400,
                detail="OpenAI API Key is not configured. Please set OPENAI_API_KEY in your .env or configure it in the studio.",
            )
        return OpenAICompatibleProvider(
            api_key=openai_key,
            base_url=base_url,
            model_name="gpt-4o-mini",
        )

    if name == "groq":
        from engine.compiler.providers import OpenAICompatibleProvider

        groq_key = req_api_key or settings.GROQ_API_KEY or os.environ.get("GROQ_API_KEY", "")
        base_url = settings.GROQ_BASE_URL or os.environ.get("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
        model = settings.GROQ_MODEL or os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
        if not groq_key:
            raise HTTPException(
                status_code=400,
                detail="Groq API Key is not configured. Please set GROQ_API_KEY in your .env or configure it in the studio.",
            )
        return OpenAICompatibleProvider(
            api_key=groq_key,
            base_url=base_url,
            model_name=model,
        )

    # Google Gemini Provider
    api_key = req_api_key or settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="Gemini API Key is not configured. Please set GEMINI_API_KEY in your .env or configure it in the studio.",
        )
    model_name = settings.GEMINI_MODEL or os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite")
    return GeminiProvider(api_key=api_key, model_name=model_name)


router = APIRouter(prefix="/compiler", tags=["compiler"])


class ApiKeyUpdateRequest(BaseModel):
    api_key: str = Field(..., min_length=10)
    provider: str = "gemini"


class InterpretRequest(BaseModel):
    prompt: str = Field(..., min_length=3)
    provider: str = "gemini"
    api_key: Optional[str] = None


class ClarifyRequest(BaseModel):
    understanding: ProductUnderstanding
    answers: dict[str, str]


class CompileRequest(BaseModel):
    prompt: str = Field(..., min_length=3)
    answers: Optional[dict[str, str]] = None
    understanding: Optional[ProductUnderstanding] = None
    provider: str = "gemini"
    max_repairs: int = 3
    api_key: Optional[str] = None


class EvolveRequest(BaseModel):
    workflow: WorkflowSpec
    instruction: str = Field(..., min_length=2)
    provider: str = "gemini"
    api_key: Optional[str] = None


class EvolveResponse(BaseModel):
    evolved_workflow: WorkflowSpec
    diff: WorkflowDiff
    validation_errors: list[str]


@router.get("/status")
def api_compiler_status() -> dict[str, Any]:
    api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY", "")
    has_key = bool(api_key and len(api_key) > 8)
    masked = f"{api_key[:4]}...{api_key[-4:]}" if has_key else None

    openai_key = settings.OPENAI_API_KEY or os.environ.get("OPENAI_API_KEY", "")
    has_openai = bool(openai_key and len(openai_key) > 8)
    masked_openai = f"{openai_key[:4]}...{openai_key[-4:]}" if has_openai else None

    groq_key = settings.GROQ_API_KEY or os.environ.get("GROQ_API_KEY", "")
    has_groq = bool(groq_key and len(groq_key) > 8)
    masked_groq = f"{groq_key[:4]}...{groq_key[-4:]}" if has_groq else None

    return {
        "server_instance_id": SERVER_INSTANCE_ID,
        "engine": "gemini",
        "model": settings.GEMINI_MODEL,
        "has_api_key": has_key,
        "masked_key": masked,
        "has_openai_key": has_openai,
        "masked_openai_key": masked_openai,
        "openai_model": "gpt-4o-mini",
        "has_groq_key": has_groq,
        "masked_groq_key": masked_groq,
        "groq_model": settings.GROQ_MODEL,
    }



@router.post("/key")
def api_update_key(req: ApiKeyUpdateRequest) -> dict[str, Any]:
    new_key = req.api_key.strip()
    provider_name = (req.provider or "gemini").lower().strip()

    if provider_name == "openai":
        settings.OPENAI_API_KEY = new_key
        os.environ["OPENAI_API_KEY"] = new_key
        env_var = "OPENAI_API_KEY"
        model_name = "gpt-4o-mini"
    elif provider_name == "groq":
        settings.GROQ_API_KEY = new_key
        os.environ["GROQ_API_KEY"] = new_key
        env_var = "GROQ_API_KEY"
        model_name = settings.GROQ_MODEL
    else:
        settings.GEMINI_API_KEY = new_key
        os.environ["GEMINI_API_KEY"] = new_key
        env_var = "GEMINI_API_KEY"
        model_name = settings.GEMINI_MODEL

    env_path = ".env"
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                content = f.read()
            if re.search(rf"^{env_var}=.*$", content, re.MULTILINE):
                content = re.sub(rf"^{env_var}=.*$", f"{env_var}={new_key}", content, flags=re.MULTILINE)
            else:
                content += f"\n{env_var}={new_key}\n"
            with open(env_path, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception:
            pass

    return {
        "success": True,
        "engine": provider_name,
        "model": model_name,
        "masked_key": f"{new_key[:4]}...{new_key[-4:]}",
    }


@router.post("/interpret", response_model=ProductUnderstanding)
def api_interpret(req: InterpretRequest) -> ProductUnderstanding:
    try:
        provider = _get_provider(req.provider, req.api_key)
        return interpret(req.prompt, provider)
    except HTTPException:
        raise
    except Exception as e:
        if req.provider == "mock":
            from engine.compiler.domain_profiles import build_domain_understanding
            return build_domain_understanding(req.prompt)
        pname = (req.provider or "AI").capitalize()
        raise HTTPException(status_code=500, detail=f"{pname} API Error: {str(e)}") from e


@router.post("/clarify", response_model=ProductUnderstanding)
def api_clarify(req: ClarifyRequest) -> ProductUnderstanding:
    try:
        return clarify(req.understanding, req.answers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.post("/compile", response_model=CompilationResult)
def api_compile(req: CompileRequest) -> CompilationResult:
    try:
        provider = _get_provider(req.provider, req.api_key)
        return compile_prompt_to_workflow(
            prompt=req.prompt,
            answers=req.answers,
            provider=provider,
            max_repairs=req.max_repairs,
            understanding=req.understanding,
        )
    except HTTPException:
        raise
    except Exception as e:
        if req.provider == "mock":
            mock_p = MockProvider()
            return compile_prompt_to_workflow(
                prompt=req.prompt,
                answers=req.answers,
                provider=mock_p,
                max_repairs=req.max_repairs,
                understanding=req.understanding,
            )
        pname = (req.provider or "AI").capitalize()
        raise HTTPException(status_code=500, detail=f"{pname} Compilation Error: {str(e)}") from e


@router.post("/evolve", response_model=EvolveResponse)
def api_evolve(req: EvolveRequest) -> EvolveResponse:
    try:
        provider = _get_provider(req.provider, req.api_key)
        evolved_wf, diff, errors = WorkflowEvolver.evolve(
            current_wf=req.workflow,
            instruction=req.instruction,
            provider=provider,
        )
        return EvolveResponse(
            evolved_workflow=evolved_wf,
            diff=diff,
            validation_errors=errors,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini Evolution Error: {str(e)}") from e
