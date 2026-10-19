import logging
from typing import Any, Dict, List

from engine.agents.base import BaseAgent
from engine.agents.contracts import AgentRole, DesignCriticFinding, DesignCritique
from engine.agents.tools import AgentToolContext
from engine.builder.reviewer import evaluate_visual_look
from engine.builder.schemas import ProjectPlan
from engine.providers.base import ModelProvider

logger = logging.getLogger("codex.agents.design_critic")


class DesignCriticAgent(BaseAgent):
    """
    Design Critic Agent: Audits generated UI for WCAG AA contrast, responsive layout,
    placeholder anti-patterns, and reviews screenshots with a vision model if available.
    Never edits source code directly.
    """

    def __init__(self, provider: ModelProvider):
        super().__init__(role=AgentRole.DESIGN_CRITIC, provider=provider)

    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        plan_data = input_artifacts.get("plan", {})
        plan = ProjectPlan.model_validate(plan_data)

        logger.info("DesignCriticAgent: Reviewing UI design and accessibility for '%s'...", plan.app_name)
        findings: List[DesignCriticFinding] = []

        # 1. Deterministic visual review
        look_res = evaluate_visual_look(plan=plan, sandbox=tool_ctx.sandbox, provider=self.provider)

        # 2. Check Contrast
        if not look_res.wcag_aa_compliant:
            findings.append(
                DesignCriticFinding(
                    page_id="global",
                    region="theme",
                    issue=f"Text-to-background contrast ratio is {look_res.contrast_ratio}:1 (below WCAG AA 4.5:1).",
                    severity="major",
                    evidence=f"Colors: {plan.design_brief.palette.get('text')} on {plan.design_brief.palette.get('background')}.",
                    suggested_fix="Darken text color or lighten background to achieve at least 4.5:1 ratio.",
                )
            )

        # 3. Check Placeholders
        if look_res.has_placeholders:
            findings.append(
                DesignCriticFinding(
                    page_id="App.tsx",
                    region="content",
                    issue="Detected placeholder anti-patterns (lorem ipsum / TODO / dummy text).",
                    severity="blocker",
                    evidence="Placeholder words found in component JSX.",
                    suggested_fix="Replace placeholder text with bespoke domain-specific labels and realistic sample entities.",
                )
            )

        # 4. Check Vision Capability
        has_vision = False
        try:
            caps = self.provider.test_capabilities()
            has_vision = getattr(caps, "vision", False)
        except Exception:
            has_vision = False

        if not has_vision:
            logger.info("DesignCriticAgent: Vision model not configured; screenshot review skipped visibly.")
            findings.append(
                DesignCriticFinding(
                    page_id="global",
                    region="screenshots",
                    issue="Visual screenshot review skipped: configured provider lacks multimodal vision capability.",
                    severity="minor",
                    evidence="Provider capability report: vision=False",
                    suggested_fix="Configure a vision-capable model (e.g. Gemini 3.8 Flash) via CODEX_MODEL_CRITIC for automated screenshot critique.",
                )
            )

        screenshots: Dict[str, str] = {}
        if look_res.screenshot_desktop_path:
            screenshots["desktop"] = look_res.screenshot_desktop_path
        if look_res.screenshot_mobile_path:
            screenshots["mobile"] = look_res.screenshot_mobile_path

        critique = DesignCritique(
            score_out_of_10=look_res.score_out_of_10,
            findings=findings,
            contrast_passed=look_res.wcag_aa_compliant,
            screenshots=screenshots,
        )
        return critique.model_dump()
