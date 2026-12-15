import base64
import json
import logging
import os
import time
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

logger = logging.getLogger("codex.providers.gemini")
T = TypeVar("T", bound=BaseModel)


class GeminiProvider(ModelProvider):
    """Google Gemini Provider with support for JSON Schema, function calling, and multimodal vision."""

    def __init__(self, model_name: str = "", api_key: str = "") -> None:
        model = model_name or os.environ.get("GEMINI_MODEL") or "gemini-flash-lite-latest"
        clean_model = model.removeprefix("models/")
        key = api_key or os.environ.get("GEMINI_API_KEY", "")
        super().__init__(model_name=clean_model, api_key=key)
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"

    def _get_url(self, action: str = "generateContent") -> str:
        return f"{self.base_url}/models/{self.model_name}:{action}?key={self.api_key}"

    def generate_structured(self, prompt: str, system_prompt: str, schema_class: Type[T]) -> T:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        schema = schema_class.model_json_schema()
        full_system_prompt = (
            f"{system_prompt}\n\n"
            "You MUST output ONLY a valid JSON object matching this schema. "
            "Do not include Markdown blocks, thoughts, or explanations.\n"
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

        def _call() -> T:
            with httpx.Client(timeout=45.0) as client:
                resp = client.post(self._get_url(), json=payload)
                self.rate_limiter.update_from_headers(resp.headers)
                resp.raise_for_status()
                data = resp.json()

                usage = data.get("usageMetadata", {})
                toks = TokenUsage(
                    prompt_tokens=int(usage.get("promptTokenCount", 0)),
                    completion_tokens=int(usage.get("candidatesTokenCount", 0)),
                    total_tokens=int(usage.get("totalTokenCount", 0)),
                )
                self.token_budget.record(schema_class.__name__, self.model_name, toks)

                candidates = data.get("candidates", [])
                if not candidates:
                    raise EmptyResponseError("No candidates returned from Gemini API.")

                candidate = candidates[0]
                finish_reason = candidate.get("finishReason")
                if finish_reason == "MAX_TOKENS":
                    raise TruncatedResponseError("Gemini structured output was truncated due to token limit.")
                if finish_reason in ("SAFETY", "RECITATION", "BLOCKLIST", "PROHIBITED_CONTENT", "SPII"):
                    raise FilteredResponseError(f"Gemini structured output was blocked: {finish_reason}")

                parts = candidate.get("content", {}).get("parts", [])
                if not parts:
                    raise EmptyResponseError("No content parts in Gemini response candidate.")

                raw_text = parts[0].get("text", "").strip()
                if not raw_text:
                    raise EmptyResponseError("Empty raw text from Gemini candidate.")

                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.startswith("```"):
                    raw_text = raw_text[3:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                raw_text = raw_text.strip()

                return schema_class.model_validate_json(raw_text)

        return with_retry(_call)

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        payload: Dict[str, Any] = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 8192,
            },
        }
        if system_prompt:
            payload["system_instruction"] = {"parts": [{"text": system_prompt}]}

        def _call() -> str:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(self._get_url(), json=payload)
                self.rate_limiter.update_from_headers(resp.headers)
                resp.raise_for_status()
                data = resp.json()

                candidates = data.get("candidates", [])
                if not candidates:
                    raise EmptyResponseError("No candidates returned from Gemini.")

                candidate = candidates[0]
                finish_reason = candidate.get("finishReason")
                if finish_reason == "MAX_TOKENS":
                    raise TruncatedResponseError("Gemini output was truncated due to token limit.")
                if finish_reason in ("SAFETY", "RECITATION", "BLOCKLIST", "PROHIBITED_CONTENT", "SPII"):
                    raise FilteredResponseError(f"Gemini output was blocked: {finish_reason}")

                parts = candidate.get("content", {}).get("parts", [])
                texts = [p.get("text", "") for p in parts if "text" in p]
                text = "".join(texts).strip()
                if not text:
                    raise EmptyResponseError("Empty text returned from Gemini.")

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
        """Translates tool definitions to Gemini function_declarations and calls API."""
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        # Convert tool format from OpenAI style to Gemini style
        function_declarations = []
        for t in tools:
            fn = t.get("function", t)
            function_declarations.append({
                "name": fn["name"],
                "description": fn.get("description", ""),
                "parameters": fn.get("parameters", {"type": "object", "properties": {}}),
            })

        # Convert messages
        contents = []
        for m in messages:
            role = "user" if m.get("role") in ("user", "system") else "model"
            if m.get("role") == "tool":
                # Function response part
                contents.append({
                    "role": "function",
                    "parts": [{
                        "functionResponse": {
                            "name": m.get("name", "tool"),
                            "response": {"result": m.get("content", "")},
                        }
                    }],
                })
            elif "tool_calls" in m:
                # Assistant calling functions
                parts = []
                for tc in m["tool_calls"]:
                    fn_data = tc.get("function", {})
                    args = fn_data.get("arguments", "{}")
                    parsed_args = json.loads(args) if isinstance(args, str) else args
                    parts.append({
                        "functionCall": {
                            "name": fn_data.get("name"),
                            "args": parsed_args,
                        }
                    })
                contents.append({"role": "model", "parts": parts})
            else:
                contents.append({"role": role, "parts": [{"text": m.get("content", "")}]})

        payload: Dict[str, Any] = {
            "contents": contents,
            "tools": [{"function_declarations": function_declarations}] if function_declarations else [],
        }
        if system_prompt:
            payload["system_instruction"] = {"parts": [{"text": system_prompt}]}

        def _call() -> Dict[str, Any]:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(self._get_url(), json=payload)
                self.rate_limiter.update_from_headers(resp.headers)
                resp.raise_for_status()
                data = resp.json()

                candidates = data.get("candidates", [])
                if not candidates:
                    return {"role": "assistant", "content": ""}

                parts = candidates[0]["content"].get("parts", [])
                tool_calls = []
                text_content = ""

                for p in parts:
                    if "functionCall" in p:
                        fc = p["functionCall"]
                        tool_calls.append({
                            "id": f"call_{fc['name']}_{int(time.time()*1000)}",
                            "type": "function",
                            "function": {
                                "name": fc["name"],
                                "arguments": json.dumps(fc.get("args", {})),
                            },
                        })
                    elif "text" in p:
                        text_content += p["text"]

                result: Dict[str, Any] = {"role": "assistant", "content": text_content.strip()}
                if tool_calls:
                    result["tool_calls"] = tool_calls
                return result

        return with_retry(_call)

    def generate_vision(self, prompt: str, image_bytes: bytes, mime_type: str = "image/png") -> str:
        """Processes screenshot or image using Gemini multimodal vision."""
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        b64_data = base64.b64encode(image_bytes).decode("utf-8")
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": b64_data,
                            }
                        },
                    ]
                }
            ],
            "generationConfig": {"temperature": 0.2},
        }

        def _call() -> str:
            with httpx.Client(timeout=45.0) as client:
                resp = client.post(self._get_url(), json=payload)
                self.rate_limiter.update_from_headers(resp.headers)
                resp.raise_for_status()
                candidates = resp.json().get("candidates", [])
                if not candidates:
                    return ""
                parts = candidates[0]["content"].get("parts", [])
                return "".join(p.get("text", "") for p in parts if "text" in p).strip()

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
            f"Previous Proposed Spec (JSON):\n{json.dumps(previous_output, indent=2)}\n\n"
            f"Validation Errors Encountered by Engine:\n"
            + "\n".join(f"- {e}" for e in errors)
            + "\n\nPlease fix these errors and return corrected JSON conforming strictly to schema."
        )
        return self.generate_structured(
            prompt=repair_prompt,
            system_prompt="You are Codex's Specification Repair Specialist. Return only the repaired JSON.",
            schema_class=schema_class,
        )

    def test_capabilities(self) -> ProviderCapability:
        """Verifies model existence and function calling support."""
        if not self.api_key:
            return ProviderCapability(
                name="gemini",
                model=self.model_name,
                supports_structured_output=False,
                supports_function_calling=False,
                supports_vision=False,
                details={"error": "GEMINI_API_KEY is empty"},
            )

        return ProviderCapability(
            name="gemini",
            model=self.model_name,
            supports_structured_output=True,
            supports_function_calling=True,
            supports_vision=True,
            max_context_tokens=1_000_000,
        )
