"""
Typed Error Taxonomy for Codex Autonomous Software Builder and Providers.
Replaces all silent canned fallbacks with explicit, actionable typed exceptions.
"""


class CodexBuilderError(Exception):
    """Base exception for all Codex autonomous build failures."""

    def __init__(self, message: str, details: str = ""):
        super().__init__(message)
        self.message = message
        self.details = details


class EmptyResponseError(CodexBuilderError):
    """Raised when an AI model provider returns an empty string or 0 choices."""


class TruncatedResponseError(CodexBuilderError):
    """Raised when an AI provider response was truncated due to max_tokens (finish_reason='length')."""


class FilteredResponseError(CodexBuilderError):
    """Raised when an AI provider response was blocked by safety or content filters."""


class OutputSyntaxError(CodexBuilderError):
    """Raised when AI-generated code fails pre-write AST syntax or JSON validation."""


class VerificationFailedError(CodexBuilderError):
    """Raised when deterministic sandbox build, test, or contract verification fails."""
