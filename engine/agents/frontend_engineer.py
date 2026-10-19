import json
import logging
from typing import Any, Dict, List

from engine.agents.base import BaseAgent
from engine.agents.contracts import AgentRole, EngineerReport
from engine.agents.tools import AgentToolContext
from engine.builder.errors import EmptyResponseError
from engine.builder.scaffold import emit_frontend_scaffold
from engine.builder.schemas import ProjectPlan
from engine.builder.subagents import SubagentRole, get_subagent_system_prompt
from engine.providers.base import ModelProvider

logger = logging.getLogger("codex.agents.frontend_engineer")


class FrontendEngineerAgent(BaseAgent):
    """
    Frontend Engineer Agent: Generates React 18 + TypeScript 5 single-page application,
    modular components, Tailwind styling, and Framer Motion animations.
    Scoped strictly to 'frontend/**'.
    """

    def __init__(self, provider: ModelProvider):
        super().__init__(role=AgentRole.FRONTEND_ENGINEER, provider=provider)

    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        plan_data = input_artifacts.get("plan", {})
        plan = ProjectPlan.model_validate(plan_data)

        logger.info("FrontendEngineerAgent: Synthesizing frontend code for '%s'...", plan.app_name)
        files_created: List[str] = []
        decisions: List[str] = []

        system_prompt = get_subagent_system_prompt(SubagentRole.FRONTEND_ENGINEER, plan.app_name)

        # 1. Synthesize App.tsx
        app_prompt = (
            f"Application: {plan.app_name} - {plan.tagline}\n"
            f"Pages: {json.dumps([p.model_dump() for p in plan.pages], indent=2)}\n"
            f"Workflows: {json.dumps([w.model_dump() for w in plan.workflows], indent=2)}\n"
            f"Design Brief: {json.dumps(plan.design_brief.model_dump(), indent=2)}\n"
            f"Feature Map: {json.dumps([f.model_dump() for f in plan.feature_map], indent=2)}\n\n"
            "Write 'frontend/src/App.tsx' containing the complete application:\n"
            "- Header / navigation bar with active page indicator\n"
            "- Interactive state management for core entities and workflows\n"
            "- Action forms and interactive buttons executing workflows\n"
            "- Styled strictly using Tailwind CSS and Lucide icons\n"
            "- Zero placeholder text\n"
        )

        app_tsx = self.provider.generate_text(app_prompt, system_prompt=system_prompt)
        if not app_tsx or not app_tsx.strip():
            raise EmptyResponseError(f"Frontend engineer returned empty App.tsx for '{plan.app_name}'.")

        # Emit standard build scaffolding
        emit_frontend_scaffold(tool_ctx.sandbox)

        # Write synthesized application code
        tool_ctx.write_file("frontend/src/App.tsx", app_tsx)
        files_created.append("frontend/src/App.tsx")
        decisions.append(f"Implemented React SPA with Tailwind palette matching {plan.design_brief.density} density.")

        # Update package.json name and index.html title
        if tool_ctx.file_exists("frontend/package.json"):
            try:
                pkg_data = json.loads(tool_ctx.read_file("frontend/package.json"))
                pkg_data["name"] = plan.app_name.lower().replace(" ", "-")
                tool_ctx.write_file("frontend/package.json", json.dumps(pkg_data, indent=2))
            except Exception:
                pass

        if tool_ctx.file_exists("frontend/index.html"):
            html_str = tool_ctx.read_file("frontend/index.html")
            tool_ctx.write_file(
                "frontend/index.html",
                html_str.replace("<title>Application</title>", f"<title>{plan.app_name}</title>"),
            )

        report = EngineerReport(
            agent_role=self.role.value,
            files_created=files_created,
            decisions=decisions,
        )
        return report.model_dump()
