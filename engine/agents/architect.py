import logging
from typing import Any, Dict, List, Optional

from engine.agents.base import BaseAgent
from engine.agents.contracts import (
    AgentRole,
    ApiContract,
    ApiEndpointContract,
    FileOwnershipMap,
    FileOwnershipRule,
)
from engine.agents.tools import AgentToolContext
from engine.builder.planner import generate_plan, generate_understanding
from engine.builder.schemas import ProductUnderstanding, ProjectPlan
from engine.providers.base import ModelProvider

logger = logging.getLogger("codex.agents.architect")


class ArchitectAgent(BaseAgent):
    """
    Architect Agent: Responsible for domain decomposition, bespoke data modeling,
    REST API contract design, typed workflow execution graphs, and file ownership planning.
    Pure reasoning, structured output, zero templates.
    """

    def __init__(self, provider: ModelProvider):
        super().__init__(role=AgentRole.ARCHITECT, provider=provider)

    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        prompt: str = input_artifacts.get("prompt", "")
        selected_features: List[str] = input_artifacts.get("selected_features", [])
        understanding_raw = input_artifacts.get("understanding")
        understanding: Optional[ProductUnderstanding] = None
        if understanding_raw is not None:
            if isinstance(understanding_raw, ProductUnderstanding):
                understanding = understanding_raw
            elif isinstance(understanding_raw, dict):
                try:
                    understanding = ProductUnderstanding.model_validate(understanding_raw)
                except Exception:
                    pass

        logger.info("ArchitectAgent: Designing plan and API contract for '%s'...", prompt[:40])

        # 1. Product Understanding
        if understanding is None:
            understanding = generate_understanding(
                prompt=prompt,
                selected_features=selected_features,
                provider=self.provider,
            )

        # 2. Project Plan (with typed execution graphs)
        plan: ProjectPlan = generate_plan(
            understanding=understanding,
            selected_features=selected_features,
            prompt=prompt,
            provider=self.provider,
        )

        # 3. Derive ApiContract
        endpoints: List[ApiEndpointContract] = []
        for ep in plan.api_endpoints:
            endpoints.append(
                ApiEndpointContract(
                    method=ep.method.upper(),
                    path=ep.path,
                    summary=ep.summary,
                    auth_required=ep.auth_required,
                )
            )

        # Ensure health endpoint is always explicitly present in the contract
        if not any(e.path == "/api/health" for e in endpoints):
            endpoints.insert(
                0,
                ApiEndpointContract(
                    method="GET",
                    path="/api/health",
                    summary="System health status check",
                    auth_required=False,
                ),
            )

        contract = ApiContract(
            version=1,
            app_name=plan.app_name,
            endpoints=endpoints,
            frozen=False,
        )

        # 4. File Ownership Map
        ownership_map = FileOwnershipMap(
            rules=[
                FileOwnershipRule(path_pattern="backend/**", owner_role=AgentRole.BACKEND_ENGINEER.value),
                FileOwnershipRule(path_pattern="frontend/**", owner_role=AgentRole.FRONTEND_ENGINEER.value),
                FileOwnershipRule(path_pattern="contracts/**", owner_role=AgentRole.COORDINATOR.value),
            ]
        )

        return {
            "understanding": understanding.model_dump(),
            "plan": plan.model_dump(),
            "contract": contract.model_dump(),
            "ownership_map": ownership_map.model_dump(),
        }
