import os
import time
from unittest.mock import MagicMock, patch
import httpx
import pytest

from engine.providers.base import (
    ProviderCapability,
    RateLimitTracker,
    TokenBudget,
    TokenUsage,
    with_retry,
)
from engine.providers.gemini_provider import GeminiProvider
from engine.providers.groq_provider import GroqProvider
from engine.providers.registry import (
    get_provider_for_stage,
    list_configured_providers,
)


def test_token_budget_tracking():
    budget = TokenBudget(max_tokens=1000)
    assert not budget.is_exhausted()

    budget.record("understand", "gemini-2.5-flash", TokenUsage(prompt_tokens=400, completion_tokens=200, total_tokens=600))
    assert budget.total_tokens == 600
    assert not budget.is_exhausted()

    budget.record("plan", "gemini-2.5-flash", TokenUsage(prompt_tokens=300, completion_tokens=200, total_tokens=500))
    assert budget.total_tokens == 1100
    assert budget.is_exhausted()


def test_rate_limit_tracker_parses_headers():
    tracker = RateLimitTracker()
    headers = httpx.Headers({
        "x-ratelimit-remaining-requests": "14",
        "x-ratelimit-remaining-tokens": "29900",
        "retry-after": "2.5",
    })
    tracker.update_from_headers(headers)
    assert tracker.remaining_requests == 14
    assert tracker.remaining_tokens == 29900
    assert tracker.retry_after == 2.5


def test_with_retry_succeeds_after_transient_error():
    calls = 0

    def mock_fn():
        nonlocal calls
        calls += 1
        if calls < 3:
            req = httpx.Request("POST", "https://api.test/v1")
            resp = httpx.Response(429, request=req, headers={"retry-after": "0.01"})
            raise httpx.HTTPStatusError("Rate limited", request=req, response=resp)
        return "success"

    result = with_retry(mock_fn, max_retries=3, initial_backoff=0.01, max_backoff=0.05, jitter_range=(0.001, 0.005))
    assert result == "success"
    assert calls == 3


def test_per_stage_routing_respects_stage_env_vars():
    with patch.dict(os.environ, {
        "CODEX_MODEL_UNDERSTAND": "gemini-special-understand",
        "CODEX_MODEL_PLAN": "llama-3.3-plan",
        "CODEX_LLM_PROVIDER": "gemini",
        "GEMINI_API_KEY": "test-gemini-key",
        "GROQ_API_KEY": "test-groq-key",
    }):
        p_understand = get_provider_for_stage("understand")
        assert p_understand.model_name == "gemini-special-understand"

        # Stage 'look' must always return a vision capable provider
        p_look = get_provider_for_stage("look")
        assert isinstance(p_look, GeminiProvider)

        # Stage 'plan' when user asks for groq
        p_plan_groq = get_provider_for_stage("plan", preferred_provider="groq")
        assert isinstance(p_plan_groq, GroqProvider)
        assert p_plan_groq.model_name == "llama-3.3-plan"


def test_stage_build_verifies_function_calling_support():
    with patch.dict(os.environ, {
        "GEMINI_API_KEY": "test-key",
        "CODEX_LLM_PROVIDER": "gemini",
    }):
        provider = get_provider_for_stage("build")
        assert provider.test_capabilities().supports_function_calling is True

        # If capability returns supports_function_calling = False, it must raise
        with patch.object(GeminiProvider, "test_capabilities", return_value=ProviderCapability(
            name="gemini",
            model="gemini-fake",
            supports_function_calling=False,
        )):
            with pytest.raises(RuntimeError, match="does not support function calling"):
                get_provider_for_stage("build")
