import pytest
from engine.builder.subagents import (
    ROLE_DESCRIPTIONS,
    SYSTEM_PROMPTS,
    SubagentRole,
    get_subagent_system_prompt,
)


def test_subagent_roles_completeness():
    """Verifies that all subagent roles have comprehensive descriptions and system prompts."""
    expected_roles = [
        SubagentRole.ARCHITECT,
        SubagentRole.BACKEND_ENGINEER,
        SubagentRole.FRONTEND_ENGINEER,
        SubagentRole.QA_ENGINEER,
        SubagentRole.DESIGN_CRITIC,
        SubagentRole.REPAIR_ENGINEER,
    ]

    for role in expected_roles:
        assert role in ROLE_DESCRIPTIONS, f"Missing description for subagent role {role}"
        assert role in SYSTEM_PROMPTS, f"Missing system prompt for subagent role {role}"
        assert len(ROLE_DESCRIPTIONS[role]) > 20
        assert len(SYSTEM_PROMPTS[role]) > 50


def test_subagent_prompts_forbid_templates_and_csv_fallbacks():
    """Ensures subagent system prompts strictly enforce zero templates and authentic domain code."""
    for role, prompt in SYSTEM_PROMPTS.items():
        assert "NO TEMPLATES" in prompt or "Strictly" in prompt or "zero" in prompt.lower() or "production" in prompt.lower()
        # Ensure no subagent encourages canned CSV fallbacks
        assert "monthly_sales.csv" not in prompt
        assert "canned" not in prompt.lower() or "no canned" in prompt.lower()


def test_get_subagent_system_prompt_customization():
    """Verifies that get_subagent_system_prompt includes app context when provided."""
    prompt = get_subagent_system_prompt(SubagentRole.ARCHITECT, app_name="CourtBooker")
    assert "[Target Application: CourtBooker]" in prompt
    assert "Chief Software Architect" in prompt
