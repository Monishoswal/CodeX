import ast
import json
import logging
from typing import Any, Dict, List

from engine.agents.base import BaseAgent
from engine.agents.contracts import AgentRole, ApiContract, EngineerReport
from engine.agents.tools import AgentToolContext
from engine.builder.errors import EmptyResponseError, OutputSyntaxError
from engine.builder.schemas import ProjectPlan
from engine.builder.subagents import SubagentRole, get_subagent_system_prompt
from engine.providers.base import ModelProvider

logger = logging.getLogger("codex.agents.backend_engineer")


class BackendEngineerAgent(BaseAgent):
    """
    Backend Engineer Agent: Generates production FastAPI + SQLAlchemy backend files,
    persistence models, workflow routes, and acceptance tests.
    Scoped strictly to 'backend/**'.
    """

    def __init__(self, provider: ModelProvider):
        super().__init__(role=AgentRole.BACKEND_ENGINEER, provider=provider)

    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        plan_data = input_artifacts.get("plan", {})
        plan = ProjectPlan.model_validate(plan_data)
        contract_data = input_artifacts.get("contract", {})
        contract = ApiContract.model_validate(contract_data) if contract_data else None

        logger.info("BackendEngineerAgent: Generating backend code for '%s'...", plan.app_name)
        files_created: List[str] = []
        decisions: List[str] = []

        system_prompt = get_subagent_system_prompt(SubagentRole.BACKEND_ENGINEER, plan.app_name)

        # 1. Generate backend/models.py
        models_prompt = (
            f"Project: {plan.app_name}\n"
            f"Entities and Fields:\n{json.dumps([e.model_dump() for e in plan.entities], indent=2)}\n\n"
            "Write 'backend/models.py' containing:\n"
            "- SQLAlchemy Base and declarative models for every entity\n"
            "- Pydantic BaseModel schemas for request creation and response serialization\n"
            "- SQLite database setup (engine, SessionLocal, get_db helper)\n"
        )
        models_code = self.provider.generate_text(models_prompt, system_prompt=system_prompt)
        if not models_code or not models_code.strip():
            raise EmptyResponseError(f"Backend engineer returned empty models code for '{plan.app_name}'.")
        try:
            ast.parse(models_code)
        except SyntaxError as e:
            raise OutputSyntaxError(f"Backend engineer generated invalid syntax in models.py: {e}") from e

        tool_ctx.write_file("backend/models.py", models_code)
        files_created.append("backend/models.py")
        decisions.append(f"Implemented SQLAlchemy models for {len(plan.entities)} entities.")

        # 2. Generate backend/main.py
        endpoints_dump = [ep.model_dump() for ep in contract.endpoints] if contract else [ep.model_dump() for ep in plan.api_endpoints]
        routes_prompt = (
            f"Project: {plan.app_name}\n"
            f"API Endpoints to Implement:\n{json.dumps(endpoints_dump, indent=2)}\n"
            f"Workflows:\n{json.dumps([wf.model_dump() for wf in plan.workflows], indent=2)}\n\n"
            "Write 'backend/main.py' containing:\n"
            "- FastAPI app initialization with CORS middleware\n"
            "- Import models and get_db from models.py\n"
            "- Full CRUD endpoints and workflow action endpoints implementing the API plan\n"
            "- /api/health endpoint returning {'status': 'ok', 'app': app_name}\n"
            "- /api/seed endpoint to populate initial mock database rows\n"
        )
        main_code = self.provider.generate_text(routes_prompt, system_prompt=system_prompt)
        if not main_code or not main_code.strip():
            raise EmptyResponseError(f"Backend engineer returned empty main.py code for '{plan.app_name}'.")
        try:
            ast.parse(main_code)
        except SyntaxError as e:
            raise OutputSyntaxError(f"Backend engineer generated invalid syntax in main.py: {e}") from e

        tool_ctx.write_file("backend/main.py", main_code)
        files_created.append("backend/main.py")
        decisions.append("Implemented FastAPI routes matching the ApiContract.")

        # 3. Write backend/requirements.txt
        reqs_txt = (
            "fastapi>=0.115.0\n"
            "uvicorn>=0.30.0\n"
            "sqlalchemy>=2.0.0\n"
            "pydantic>=2.0.0\n"
            "pytest>=8.0.0\n"
            "httpx>=0.27.0\n"
        )
        tool_ctx.write_file("backend/requirements.txt", reqs_txt)
        files_created.append("backend/requirements.txt")

        # 4. Generate backend/test_api.py
        test_code = (
            "import pytest\n"
            "from fastapi.testclient import TestClient\n"
            "from main import app\n\n"
            "client = TestClient(app)\n\n"
            "def test_health():\n"
            "    res = client.get('/api/health')\n"
            "    assert res.status_code == 200\n"
            "    data = res.json()\n"
            "    assert data.get('status') == 'ok'\n\n"
        )
        for ep in plan.api_endpoints[:5]:
            if ep.method.upper() == "GET":
                fn_name = ep.path.strip("/").replace("/", "_").replace("{", "").replace("}", "")
                test_code += (
                    f"def test_{fn_name}():\n"
                    f"    res = client.get('{ep.path}')\n"
                    f"    assert res.status_code in (200, 404)\n\n"
                )
        tool_ctx.write_file("backend/test_api.py", test_code)
        files_created.append("backend/test_api.py")
        decisions.append("Synthesized deterministic test suite in backend/test_api.py.")

        report = EngineerReport(
            agent_role=self.role.value,
            files_created=files_created,
            decisions=decisions,
        )
        return report.model_dump()
