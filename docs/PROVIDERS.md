# Codex Multi-Provider Layer Architecture (`engine/providers`)

## 1. Overview
Codex implements an autonomous multi-provider LLM orchestration layer that decouples pipeline execution from any single vendor. Both **Google Gemini** and **Groq** (via OpenAI-compatible specification) are first-class providers with live capability verification, rate limit tracking, exponential backoff, and per-stage routing.

## 2. Supported Providers

| Provider | Default Model | Structured JSON | Function Calling | Vision / Screenshots | Context Window |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Google Gemini** | `gemini-2.5-flash` | Yes (`response_mime_type: "application/json"`) | Yes (`function_declarations`) | Yes (Multimodal inline_data) | 1,000,000 tokens |
| **Groq** | `llama-3.3-70b-versatile` | Yes (`json_object` mode) | Yes (`tools` / OpenAI format) | No (Text & Code only) | 128,000 tokens |

## 3. Per-Stage Routing Configuration

Each stage of the autonomous pipeline can be routed independently via environment variables:

| Stage | Name | Router Env Variable | Default Provider | Default Model | Requirements |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1** | Understand | `CODEX_MODEL_UNDERSTAND` | Gemini / Groq | `gemini-2.5-flash` | Structured Output |
| **Stage 2** | Plan | `CODEX_MODEL_PLAN` | Gemini / Groq | `gemini-2.5-flash` | Structured Output |
| **Stage 3** | Build | `CODEX_MODEL_CODE` | Gemini / Groq | `gemini-2.5-flash` | **Tool/Function Calling** |
| **Stage 4** | Verify | *(Deterministic)* | None | None | Node/Python runtime |
| **Stage 5** | Look | `CODEX_MODEL_VISION` | Gemini | `gemini-2.5-flash` | **Multimodal Vision** |
| **Stage 6** | Repair | `CODEX_MODEL_REPAIR` | Gemini / Groq | `gemini-2.5-flash` | Structured Output / Code |
| **Stage 7** | Report | `CODEX_MODEL_REPORT` | Gemini / Groq | `gemini-2.5-flash` | Markdown Generation |

> [!NOTE]
> If a provider configured for Stage 3 (`Build`) does not support function calling, Codex will fail fast with a clear descriptive error rather than falling back to canned code.
> Stage 5 (`Look`) automatically routes to a vision-capable provider (Gemini) when screenshot evaluation is required.

## 4. Rate Limit & Transient Fault Handling
- **Header Tracking**: Provider responses continuously update `RateLimitTracker`, parsing `x-ratelimit-remaining-requests`, `x-ratelimit-remaining-tokens`, and `retry-after`.
- **Exponential Backoff with Jitter**:
  - Maximum retries: 5 attempts
  - Initial backoff: 1.0s (doubling up to 32.0s maximum)
  - Jitter range: 0.1s to 0.5s to prevent thundering herds on rate limit recovery
- **Token Budget Accounting**: `TokenBudget` tracks prompt, completion, and total tokens per stage and cumulatively per project.
