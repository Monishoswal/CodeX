import json
import logging
import os
from typing import Any, Type, TypeVar

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel

from engine.providers.base import ModelProvider, ProviderCapability
from engine.providers.gemini_provider import GeminiProvider

__all__ = [
    "ModelProvider",
    "ProviderCapability",
    "GeminiProvider",
    "verify_gemini_model_available",
]

load_dotenv()

logger = logging.getLogger("codex.providers")
T = TypeVar("T", bound=BaseModel)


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
        model = model_name or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        key = api_key or os.environ.get("OPENAI_API_KEY", "")
        super().__init__(model_name=model, api_key=key)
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
