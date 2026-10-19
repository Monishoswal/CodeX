import json
import logging
import os
import time
from abc import ABC, abstractmethod
from typing import Any, Optional, Type, TypeVar

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel

from engine.compiler.schemas import ProductUnderstanding
from engine.spec import WorkflowSpec

load_dotenv()

logger = logging.getLogger("codex.providers")

T = TypeVar("T", bound=BaseModel)


from engine.providers.base import ModelProvider, ProviderCapability
from engine.providers.gemini_provider import GeminiProvider
from engine.providers.groq_provider import GroqProvider


def verify_gemini_model_available(model_name: str, api_key: str) -> bool:
    """
    Verifies that the configured Gemini model exists on the live Gemini API endpoint.
    Fails fast with a clear ValueError if the model is unavailable or key is invalid.
    """
    if not api_key:
        raise ValueError("Cannot verify Gemini model: GEMINI_API_KEY is empty.")
    clean_model = model_name.removeprefix("models/")
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    with httpx.Client(timeout=15.0) as client:
        resp = client.get(url)
        resp.raise_for_status()
        models_payload = resp.json().get("models", [])
        available_names = {
            m.get("name", "").removeprefix("models/") for m in models_payload if m.get("name")
        }
        if clean_model not in available_names:
            sample = sorted(n for n in available_names if "gemini" in n)[:8]
            raise ValueError(
                f"Configured GEMINI_MODEL '{clean_model}' does not exist on the Gemini API "
                f"endpoint. Available flash/pro models: {sample}"
            )
    return True


class GeminiProvider(ModelProvider):
    """
    Google Gemini Provider using standard REST endpoint and structured JSON schemas.
    Reads GEMINI_API_KEY and GEMINI_MODEL from environment variables.
    """

    def __init__(self, model_name: str = "", api_key: str = "") -> None:
        self.model_name = (
            model_name or os.environ.get("GEMINI_MODEL") or "gemini-3.1-flash-lite"
        ).removeprefix("models/")
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        self.telemetry_log: list[dict[str, Any]] = []
        self._verified_models: set[str] = set()
        self.quota_exhausted: bool = False

    def ensure_model_verified(self) -> bool:
        if self.model_name in self._verified_models:
            return True
        if verify_gemini_model_available(self.model_name, self.api_key):
            self._verified_models.add(self.model_name)
            return True
        return False

    def generate_structured(self, prompt: str, system_prompt: str, schema_class: Type[T]) -> T:
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is not set in environment. Switch to MockProvider or provide key."
            )
        if self.quota_exhausted:
            raise RuntimeError("Gemini API quota is exhausted for this key (HTTP 429).")

        schema = schema_class.model_json_schema()
        full_system_prompt = (
            f"{system_prompt}\n\n"
            "You MUST output ONLY a valid JSON object matching this JSON Schema "
            "(do not output explanation or markdown):\n"
            f"{json.dumps(schema, indent=2)}"
        )

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "system_instruction": {"parts": [{"text": full_system_prompt}]},
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.2,
            },
        }

        models_to_try = [self.model_name]
        for fm in (
            "gemini-3.1-flash-lite",
            "gemini-3.5-flash-lite",
            "gemini-flash-lite-latest",
            "gemini-3-flash-preview",
            "gemini-3.5-flash",
            "gemini-3.8-flash",
        ):
            if fm not in models_to_try:
                models_to_try.append(fm)

        last_error: Optional[Exception] = None
        for model in models_to_try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.api_key}"
            t0 = time.perf_counter()
            try:
                with httpx.Client(timeout=15.0) as client:
                    resp = client.post(url, json=payload)
                    resp.raise_for_status()
                    res_json = resp.json()
                    usage = res_json.get("usageMetadata", {})
                    in_tokens = int(usage.get("promptTokenCount", 0))
                    out_tokens = int(usage.get("candidatesTokenCount", 0))
                    candidates = res_json.get("candidates", [])
                    if not candidates:
                        raise ValueError("No candidates returned by Gemini.")
                    raw_text = candidates[0]["content"]["parts"][0]["text"].strip()
                    if raw_text.startswith("```json"):
                        raw_text = raw_text[7:]
                    if raw_text.startswith("```"):
                        raw_text = raw_text[3:]
                    if raw_text.endswith("```"):
                        raw_text = raw_text[:-3]
                    raw_text = raw_text.strip()
                    validated = schema_class.model_validate_json(raw_text)
                    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                    telemetry_entry = {
                        "stage": schema_class.__name__,
                        "provider": "gemini",
                        "model": model,
                        "latency_ms": latency_ms,
                        "input_tokens": in_tokens,
                        "output_tokens": out_tokens,
                        "validation_outcome": "valid",
                    }
                    self.telemetry_log.append(telemetry_entry)
                    logger.info(
                        "Gemini stage=%s model=%s latency_ms=%.2f in=%d out=%d outcome=valid",
                        schema_class.__name__,
                        model,
                        latency_ms,
                        in_tokens,
                        out_tokens,
                    )
                    return validated
            except Exception as e:
                latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                self.telemetry_log.append(
                    {
                        "stage": schema_class.__name__,
                        "provider": "gemini",
                        "model": model,
                        "latency_ms": latency_ms,
                        "input_tokens": 0,
                        "output_tokens": 0,
                        "validation_outcome": f"error:{type(e).__name__}",
                    }
                )
                last_error = e
                # Quota or key validity errors affect the entire account, so do not hang in model fallback loops
                if isinstance(e, httpx.HTTPStatusError) and e.response.status_code in (400, 401, 403, 429):
                    logger.warning(
                        "Gemini API returned HTTP %d (%s). Aborting model fallback loop.",
                        e.response.status_code,
                        e.response.text[:200],
                    )
                    break
                continue

        if last_error:
            raise last_error
        raise RuntimeError("Failed to generate structured output from Gemini provider.")

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not set in environment.")

        payload: dict[str, Any] = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 8192,
            },
        }
        if system_prompt:
            payload["system_instruction"] = {"parts": [{"text": system_prompt}]}

        models_to_try = [self.model_name]
        for fm in (
            "gemini-3.1-flash-lite",
            "gemini-3.5-flash-lite",
            "gemini-flash-lite-latest",
            "gemini-3-flash-preview",
            "gemini-3.5-flash",
            "gemini-3.8-flash",
        ):
            if fm not in models_to_try:
                models_to_try.append(fm)

        last_error: Optional[Exception] = None
        for model in models_to_try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.api_key}"
            try:
                with httpx.Client(timeout=15.0) as client:
                    resp = client.post(url, json=payload)
                    resp.raise_for_status()
                    res_json = resp.json()
                    candidates = res_json.get("candidates", [])
                    if not candidates:
                        raise ValueError(f"No candidates returned by Gemini model {model}.")
                    text = candidates[0]["content"]["parts"][0]["text"].strip()
                    if text.startswith("```html") and text.endswith("```"):
                        text = text[7:-3].strip()
                    elif text.startswith("```") and text.endswith("```"):
                        text = text[3:-3].strip()
                    return text.strip()
            except Exception as e:
                logger.warning("Gemini model %s error in generate_text: %s", model, e)
                last_error = e
                # Quota or key validity errors affect the entire account, so do not hang in model fallback loops
                if isinstance(e, httpx.HTTPStatusError) and e.response.status_code in (400, 401, 403, 429):
                    logger.warning(
                        "Gemini API returned HTTP %d (%s). Aborting model fallback loop.",
                        e.response.status_code,
                        e.response.text[:200],
                    )
                    break
                continue

        if last_error:
            raise last_error
        raise RuntimeError("Failed to generate text from Gemini.")

    def repair_structured(
        self,
        original_prompt: str,
        previous_output: dict[str, Any],
        errors: list[str],
        schema_class: Type[T],
    ) -> T:
        repair_prompt = (
            f"Original Request:\n{original_prompt}\n\n"
            f"Previous Proposed Spec (JSON):\n{json.dumps(previous_output, indent=2)}\n\n"
            f"Validation Errors Encountered by Engine:\n"
            + "\n".join(f"- {e}" for e in errors)
            + "\n\nPlease fix these errors and return corrected JSON conforming to the schema."
        )
        return self.generate_structured(
            prompt=repair_prompt,
            system_prompt=(
                "You are CodeX's Specification Repair Specialist. Return only the repaired JSON."
            ),
            schema_class=schema_class,
        )


class OpenAICompatibleProvider(ModelProvider):
    """
    OpenAI-Compatible Provider supporting Ollama, vLLM, and OpenAI API endpoints.
    Reads OPENAI_API_KEY and OPENAI_BASE_URL from environment variables.
    """

    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        api_key: str = "",
        base_url: str = "",
    ) -> None:
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        default_base_url = "https://api.openai.com/v1" if self.api_key.startswith("sk-") else "http://localhost:11434/v1"
        self.base_url = base_url or os.environ.get("OPENAI_BASE_URL", default_base_url)

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}"}

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt or "You are an elite AI engineer."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.3,
        }

        with httpx.Client(timeout=45.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"]["content"].strip()
            if text.startswith("```html") and text.endswith("```"):
                text = text[7:-3].strip()
            elif text.startswith("```") and text.endswith("```"):
                text = text[3:-3].strip()
            return text.strip()

    def generate_structured(self, prompt: str, system_prompt: str, schema_class: Type[T]) -> T:
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}"}

        schema = schema_class.model_json_schema()
        full_system_prompt = (
            f"{system_prompt}\n\n"
            "You MUST output ONLY a valid JSON object matching this JSON Schema (do not output explanation or markdown):\n"
            f"{json.dumps(schema, indent=2)}"
        )

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": full_system_prompt},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }

        with httpx.Client(timeout=45.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"].strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            return schema_class.model_validate_json(content)

    def repair_structured(
        self,
        original_prompt: str,
        previous_output: dict[str, Any],
        errors: list[str],
        schema_class: Type[T],
    ) -> T:
        repair_prompt = (
            f"Previous Spec:\n{json.dumps(previous_output, indent=2)}\n\n"
            f"Errors:\n" + "\n".join(f"- {e}" for e in errors)
        )
        return self.generate_structured(
            prompt=repair_prompt,
            system_prompt="Repair the invalid workflow JSON based on errors.",
            schema_class=schema_class,
        )

    def chat_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        system_prompt: str = "",
    ) -> dict[str, Any]:
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        formatted = []
        if system_prompt:
            formatted.append({"role": "system", "content": system_prompt})
        formatted.extend(messages)
        payload: dict[str, Any] = {
            "model": self.model_name,
            "messages": formatted,
            "temperature": 0.2,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        with httpx.Client(timeout=45.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            choices = resp.json().get("choices", [])
            if not choices:
                return {"role": "assistant", "content": ""}
            msg = choices[0]["message"]
            res: dict[str, Any] = {"role": "assistant", "content": (msg.get("content") or "").strip()}
            if msg.get("tool_calls"):
                res["tool_calls"] = msg["tool_calls"]
            return res

    def test_capabilities(self) -> ProviderCapability:
        return ProviderCapability(
            name="openai_compatible",
            model=self.model_name,
            supports_structured_output=True,
            supports_function_calling=True,
            supports_vision=False,
        )
