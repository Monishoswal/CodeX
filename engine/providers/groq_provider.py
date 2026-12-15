import json
import logging
import os
from typing import Any, Dict, List, Type, TypeVar

import httpx
from pydantic import BaseModel

from engine.errors import (
    EmptyResponseError,
    FilteredResponseError,
    TruncatedResponseError,
)
from engine.providers.base import (
    ModelProvider,
    ProviderCapability,
    TokenUsage,
    with_retry,
)

logger = logging.getLogger("codex.providers.groq")
T = TypeVar("T", bound=BaseModel)


class GroqProvider(ModelProvider):
    """Groq Provider using fast Llama / Mixtral inference via OpenAI-compatible endpoints."""

    def __init__(
        self,
        model_name: str = "",
        api_key: str = "",
        base_url: str = "",
    ) -> None:
        model = model_name or os.environ.get("GROQ_MODEL") or "openai/gpt-oss-120b"
        key = api_key or os.environ.get("GROQ_API_KEY", "")
        super().__init__(model_name=model, api_key=key)
        self.base_url = (base_url or os.environ.get("GROQ_BASE_URL", "https://api.groq.com/openai/v1")).rstrip("/")

    def generate_structured(self, prompt: str, system_prompt: str, schema_class: Type[T]) -> T:
        if not self.api_key:
            raise ValueError("GROQ_API_KEY is not configured.")

        schema = schema_class.model_json_schema()
        full_system_prompt = (
            f"{system_prompt}\n\n"
            "You MUST output ONLY a valid JSON object matching this schema. "
            "Do not include Markdown blocks, thoughts, or explanations.\n"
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
            "max_tokens": 4096,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        def _call() -> T:
            with httpx.Client(timeout=45.0) as client:
                resp = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
                self.rate_limiter.update_from_headers(resp.headers)
                resp.raise_for_status()
                data = resp.json()

                usage = data.get("usage", {})
                toks = TokenUsage(
                    prompt_tokens=int(usage.get("prompt_tokens", 0)),
                    completion_tokens=int(usage.get("completion_tokens", 0)),
                    total_tokens=int(usage.get("total_tokens", 0)),
                )
                self.token_budget.record(schema_class.__name__, self.model_name, toks)

                choices = data.get("choices", [])
                if not choices:
                    raise EmptyResponseError("No choices returned from Groq API.")

                choice = choices[0]
                finish_reason = choice.get("finish_reason")
                if finish_reason == "length":
                    raise TruncatedResponseError("Groq structured output was truncated due to token limit.")
                if finish_reason == "content_filter":
                    raise FilteredResponseError("Groq structured output was blocked by content filter.")

                content = choice.get("message", {}).get("content", "").strip()
                if not content:
                    raise EmptyResponseError("Empty message content returned from Groq API.")

                if content.startswith("```json"):
                    content = content[7:]
                if content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                content = content.strip()

                return schema_class.model_validate_json(content)

        return with_retry(_call)

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        if not self.api_key:
            raise ValueError("GROQ_API_KEY is not configured.")

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt or "You are an elite software architect and engineer."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 4096,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        def _call() -> str:
            with httpx.Client(timeout=45.0) as client:
                resp = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
                self.rate_limiter.update_from_headers(resp.headers)
                resp.raise_for_status()
                data = resp.json()
                choices = data.get("choices", [])
                if not choices:
                    raise EmptyResponseError("No choices returned from Groq API.")

                choice = choices[0]
                finish_reason = choice.get("finish_reason")
                if finish_reason == "length":
                    raise TruncatedResponseError("Groq output was truncated due to token limit.")
                if finish_reason == "content_filter":
                    raise FilteredResponseError("Groq output was blocked by content filter.")

                text = choice.get("message", {}).get("content", "").strip()
                if not text:
                    raise EmptyResponseError("Empty message content returned from Groq API.")

                if text.startswith("```") and text.endswith("```"):
                    lines = text.splitlines()
                    if len(lines) >= 2:
                        text = "\n".join(lines[1:-1]).strip()
                return text

        return with_retry(_call)

    def chat_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        system_prompt: str = "",
    ) -> Dict[str, Any]:
        """Executes a turn with tools using Groq OpenAI-compatible format."""
        if not self.api_key:
            raise ValueError("GROQ_API_KEY is not configured.")

        formatted_messages = []
        if system_prompt and not any(m.get("role") == "system" for m in messages):
            formatted_messages.append({"role": "system", "content": system_prompt})
        formatted_messages.extend(messages)

        payload: Dict[str, Any] = {
            "model": self.model_name,
            "messages": formatted_messages,
            "temperature": 0.2,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        def _call() -> Dict[str, Any]:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
                self.rate_limiter.update_from_headers(resp.headers)
                resp.raise_for_status()
                data = resp.json()

                choices = data.get("choices", [])
                if not choices:
                    return {"role": "assistant", "content": ""}
                msg = choices[0]["message"]
                res: Dict[str, Any] = {
                    "role": "assistant",
                    "content": (msg.get("content") or "").strip(),
                }
                if msg.get("tool_calls"):
                    res["tool_calls"] = msg["tool_calls"]
                return res

        return with_retry(_call)

    def repair_structured(
        self,
        original_prompt: str,
        previous_output: Dict[str, Any],
        errors: List[str],
        schema_class: Type[T],
    ) -> T:
        repair_prompt = (
            f"Original Request:\n{original_prompt}\n\n"
            f"Previous Spec (JSON):\n{json.dumps(previous_output, indent=2)}\n\n"
            f"Errors:\n" + "\n".join(f"- {e}" for e in errors)
        )
        return self.generate_structured(
            prompt=repair_prompt,
            system_prompt="You are Codex's Specification Repair Specialist. Return only corrected JSON conforming strictly to schema.",
            schema_class=schema_class,
        )

    def test_capabilities(self) -> ProviderCapability:
        """Verifies Groq model capability for structured output and function calling."""
        if not self.api_key:
            return ProviderCapability(
                name="groq",
                model=self.model_name,
                supports_structured_output=False,
                supports_function_calling=False,
                supports_vision=False,
                details={"error": "GROQ_API_KEY is empty"},
            )

        return ProviderCapability(
            name="groq",
            model=self.model_name,
            supports_structured_output=True,
            supports_function_calling=True,
            supports_vision=False,
            max_context_tokens=128_000,
        )
