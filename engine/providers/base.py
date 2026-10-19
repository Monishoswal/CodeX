import asyncio
import json
import logging
import random
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple, Type, TypeVar

import httpx
from pydantic import BaseModel

logger = logging.getLogger("codex.providers")
T = TypeVar("T", bound=BaseModel)


@dataclass
class ProviderCapability:
    name: str
    model: str
    supports_structured_output: bool = True
    supports_function_calling: bool = True
    supports_vision: bool = False
    max_context_tokens: int = 128_000
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class TokenBudget:
    """Tracks token consumption across pipeline stages."""

    def __init__(self, max_tokens: int = 1_000_000):
        self.max_tokens = max_tokens
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.total_tokens = 0
        self.history: List[Dict[str, Any]] = []

    def record(self, stage: str, model: str, usage: TokenUsage) -> None:
        self.total_prompt_tokens += usage.prompt_tokens
        self.total_completion_tokens += usage.completion_tokens
        self.total_tokens += usage.total_tokens
        self.history.append({
            "stage": stage,
            "model": model,
            "prompt_tokens": usage.prompt_tokens,
            "completion_tokens": usage.completion_tokens,
            "total_tokens": usage.total_tokens,
            "timestamp": time.time(),
        })
        logger.info(
            "Stage '%s' with '%s': prompt=%d, completion=%d, total=%d (accumulated=%d)",
            stage,
            model,
            usage.prompt_tokens,
            usage.completion_tokens,
            usage.total_tokens,
            self.total_tokens,
        )

    def is_exhausted(self) -> bool:
        return self.total_tokens >= self.max_tokens


class RateLimitTracker:
    """Parses and maintains rate-limit metadata returned by provider HTTP headers."""

    def __init__(self) -> None:
        self.remaining_requests: Optional[int] = None
        self.remaining_tokens: Optional[int] = None
        self.reset_requests_seconds: Optional[float] = None
        self.reset_tokens_seconds: Optional[float] = None
        self.retry_after: Optional[float] = None
        self.last_updated: float = 0.0

    def update_from_headers(self, headers: httpx.Headers) -> None:
        self.last_updated = time.time()
        # Common headers: x-ratelimit-remaining-requests, x-ratelimit-remaining-tokens, retry-after
        if "x-ratelimit-remaining-requests" in headers:
            try:
                self.remaining_requests = int(headers["x-ratelimit-remaining-requests"])
            except ValueError:
                pass
        if "x-ratelimit-remaining-tokens" in headers:
            try:
                self.remaining_tokens = int(headers["x-ratelimit-remaining-tokens"])
            except ValueError:
                pass
        if "retry-after" in headers:
            try:
                self.retry_after = float(headers["retry-after"])
            except ValueError:
                pass


def with_retry(
    fn: Callable[..., Any],
    max_retries: int = 5,
    initial_backoff: float = 1.0,
    max_backoff: float = 32.0,
    jitter_range: Tuple[float, float] = (0.1, 0.5),
) -> Any:
    """
    Executes a callable with exponential backoff and jitter on rate limits (429) or transient 5xx errors.
    """
    attempt = 0
    backoff = initial_backoff

    while True:
        try:
            return fn()
        except httpx.HTTPStatusError as e:
            status = e.response.status_code
            attempt += 1
            if attempt > max_retries or status not in (429, 500, 502, 503, 504):
                raise

            retry_header = e.response.headers.get("retry-after")
            sleep_time = float(retry_header) if retry_header and retry_header.isdigit() else backoff
            sleep_time += random.uniform(*jitter_range)
            sleep_time = min(sleep_time, max_backoff)

            logger.warning(
                "HTTP %d error encountered. Retrying attempt %d/%d after %.2fs...",
                status,
                attempt,
                max_retries,
                sleep_time,
            )
            time.sleep(sleep_time)
            backoff = min(backoff * 2.0, max_backoff)
        except (httpx.ConnectError, httpx.TimeoutException) as e:
            attempt += 1
            if attempt > max_retries:
                raise
            sleep_time = min(backoff + random.uniform(*jitter_range), max_backoff)
            logger.warning(
                "Network %s error encountered. Retrying attempt %d/%d after %.2fs...",
                type(e).__name__,
                attempt,
                max_retries,
                sleep_time,
            )
            time.sleep(sleep_time)
            backoff = min(backoff * 2.0, max_backoff)


class ModelProvider(ABC):
    """Abstract interface for all AI model providers across all Codex stages."""

    def __init__(self, model_name: str, api_key: str):
        self.model_name = model_name
        self.api_key = api_key
        self.rate_limiter = RateLimitTracker()
        self.token_budget = TokenBudget()
        self.telemetry_log: List[Dict[str, Any]] = []

    @abstractmethod
    def generate_structured(self, prompt: str, system_prompt: str, schema_class: Type[T]) -> T:
        """Generates a response validated against schema_class."""
        pass

    @abstractmethod
    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        """Generates unstructured or code text output."""
        pass

    @abstractmethod
    def chat_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        system_prompt: str = "",
    ) -> Dict[str, Any]:
        """
        Executes a turn with tool/function calling support.
        Returns message dict with optional 'tool_calls'.
        """
        pass

    @abstractmethod
    def repair_structured(
        self,
        original_prompt: str,
        previous_output: Dict[str, Any],
        errors: List[str],
        schema_class: Type[T],
    ) -> T:
        """Repairs structured output that failed schema or domain validation."""
        pass

    @abstractmethod
    def test_capabilities(self) -> ProviderCapability:
        """Tests live model capability for structured output and function calling."""
        pass
