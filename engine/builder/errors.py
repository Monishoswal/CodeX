"""
Typed Error Taxonomy for Codex Autonomous Software Builder.
Re-exports errors from engine.errors for backward compatibility.
"""

from engine.errors import (
    CodexBuilderError,
    EmptyResponseError,
    FilteredResponseError,
    OutputSyntaxError,
    TruncatedResponseError,
    VerificationFailedError,
)

__all__ = [
    "CodexBuilderError",
    "EmptyResponseError",
    "TruncatedResponseError",
    "FilteredResponseError",
    "OutputSyntaxError",
    "VerificationFailedError",
]
