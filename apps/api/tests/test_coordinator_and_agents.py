from pathlib import Path

import pytest

from engine.agents.codegen import (
    freeze_contract_and_generate_code,
    generate_typescript_client,
    generate_typescript_types,
)
from engine.agents.contracts import (
    AgentRole,
    ApiContract,
    ApiEndpointContract,
    SecurityFindings,
    WorkflowMap,
)
from engine.agents.coordinator import AgentTeamCoordinator
from engine.agents.ownership import OwnershipEnforcer
from engine.agents.security_reviewer import SecurityReviewerAgent
from engine.agents.store import get_agent_runs_for_project
from engine.agents.workflow_mapper import WorkflowMapperAgent
from engine.builder.reviewer import calculate_contrast_ratio
from engine.builder.schemas import ProjectPlan
from engine.sandbox.workspace import ProjectSandbox
from engine.tests.fixtures.fixture_provider import FixtureProvider


def test_codegen_types_and_client(tmp_path: Path):
    sandbox = ProjectSandbox(project_id="test_codegen", base_dir=str(tmp_path))
    contract = ApiContract(
        app_name="Inventory Tracker",
        version=1,
        endpoints=[
            ApiEndpointContract(
                method="GET",
                path="/api/items",
                summary="List items",
                request_schema={},
                response_schema={"total": "int", "items": "list"},
            ),
            ApiEndpointContract(
                method="POST",
                path="/api/items",
                summary="Create item",
                request_schema={"name": "str", "qty": "int"},
                response_schema={"id": "int", "success": "bool"},
            ),
        ],
    )

    types_ts = generate_typescript_types(contract)
    assert "export interface PostApiItemsRequest" in types_ts
    assert "name: string;" in types_ts
    assert "qty: number;" in types_ts
    assert "export interface PostApiItemsResponse" in types_ts

    client_ts = generate_typescript_client(contract)
    assert "export async function post_api_items(" in client_ts
    assert "method: 'POST'" in client_ts

    freeze_contract_and_generate_code(contract, sandbox)
    assert sandbox.file_exists("contracts/api.json")
    assert sandbox.file_exists("frontend/src/api/types.ts")
    assert sandbox.file_exists("frontend/src/api/client.ts")


def test_ownership_enforcement(tmp_path: Path):
    enforcer = OwnershipEnforcer()


    # Backend cannot write outside backend/
    with pytest.raises(PermissionError, match="cannot write outside"):
        enforcer.assert_can_write(AgentRole.BACKEND_ENGINEER.value, "frontend/src/App.tsx")

    # Backend cannot alter contracts/
    with pytest.raises(PermissionError, match="unauthorized modification to frozen contract"):
        enforcer.assert_can_write(AgentRole.BACKEND_ENGINEER.value, "contracts/api.json")


    # Frontend cannot write outside frontend/
    with pytest.raises(PermissionError, match="cannot write outside"):
        enforcer.assert_can_write(AgentRole.FRONTEND_ENGINEER.value, "backend/main.py")

    # Reviewers are strictly read-only
    with pytest.raises(PermissionError, match="Read-only reviewer agent"):
        enforcer.assert_can_write(AgentRole.SECURITY_REVIEWER.value, "backend/main.py")
    with pytest.raises(PermissionError, match="Read-only reviewer agent"):
        enforcer.assert_can_write(AgentRole.DESIGN_CRITIC.value, "frontend/index.html")
    with pytest.raises(PermissionError, match="Read-only reviewer agent"):
        enforcer.assert_can_write(AgentRole.WORKFLOW_MAPPER.value, "docs/SPEC.md")


    # Valid writes
    assert enforcer.can_write(AgentRole.BACKEND_ENGINEER.value, "backend/routes/api.py") is True
    assert enforcer.can_write(AgentRole.FRONTEND_ENGINEER.value, "frontend/src/components/Card.tsx") is True


def test_workflow_mapper_gap_detection(tmp_path: Path):
    sandbox = ProjectSandbox(project_id="test_wf_gap", base_dir=tmp_path)
    sandbox.write_file("backend/main.py", "def other_function(): pass\n")

    plan = ProjectPlan(
        app_name="App",
        tagline="Test",
        stack={"frontend": "React", "backend": "FastAPI"},
        entities=[],
        api_endpoints=[],
        pages=[],
        workflows=[
            {
                "id": "wf-1",
                "name": "Sync Pipeline",
                "description": "Syncs data",
                "trigger": "cron",
                "steps": [
                    {
                        "step_id": "step-sync",
                        "label": "Sync Inventory",
                        "action": "sync_inventory_batch",
                        "actor": "system",
                    }
                ],
            }
        ],
    )

    provider = FixtureProvider()
    mapper = WorkflowMapperAgent(provider=provider)
    result = mapper.run(
        sandbox=sandbox,
        input_artifacts={"plan": plan.model_dump()},
        project_id="test_wf_gap",
    )

    assert result.success is True
    wf_map = WorkflowMap.model_validate(result.output_artifact)
    assert isinstance(wf_map, WorkflowMap)
    assert len(wf_map.unmapped_steps) > 0
    assert any("step-sync" in s for s in wf_map.unmapped_steps)


def test_security_reviewer_eval_detection(tmp_path: Path):
    sandbox = ProjectSandbox(project_id="test_sec_eval", base_dir=tmp_path)
    sandbox.write_file(
        "backend/main.py",
        "def compute(user_input: str):\n"
        "    return eval(user_input)\n",
    )

    provider = FixtureProvider()
    reviewer = SecurityReviewerAgent(provider=provider)
    result = reviewer.run(
        sandbox=sandbox,
        input_artifacts={
            "plan": ProjectPlan(
                app_name="SecApp",
                tagline="Test",
                stack={},
                entities=[],
                api_endpoints=[],
                pages=[],
                workflows=[],
            ).model_dump()
        },
        project_id="test_sec_eval",
    )

    assert result.success is True
    findings = SecurityFindings.model_validate(result.output_artifact)
    assert isinstance(findings, SecurityFindings)
    assert any("eval" in f.description.lower() or "eval" in f.id.lower() for f in findings.findings)
    assert any(f.severity == "blocker" for f in findings.findings)


def test_design_critic_contrast_calculation():
    # Black on white: maximum contrast ~21.0
    ratio_high = calculate_contrast_ratio("#000000", "#FFFFFF")
    assert ratio_high > 20.0

    # Light gray on white: low contrast < 4.5
    ratio_low = calculate_contrast_ratio("#CCCCCC", "#FFFFFF")
    assert ratio_low < 4.5


def test_coordinator_end_to_end_pipeline(tmp_path: Path):
    project_id = "test_e2e_subagents"
    sandbox = ProjectSandbox(project_id=project_id, base_dir=tmp_path)
    provider = FixtureProvider()

    coordinator = AgentTeamCoordinator(
        sandbox=sandbox,
        project_id=project_id,
        provider_override=provider,
    )

    plan, verification, report, manifest = coordinator.run_pipeline(
        prompt="Build a deterministic sales auditing app",
        selected_features=["Audit Logging", "Dark Mode"],
    )

    # 1. Plan produced and contracts frozen
    assert plan.app_name == "AuditFlow Sales Engine"
    assert sandbox.file_exists("contracts/api.json")
    assert sandbox.file_exists("frontend/src/api/types.ts")
    assert sandbox.file_exists("frontend/src/api/client.ts")

    # 2. Source files produced
    assert sandbox.file_exists("backend/main.py")
    assert sandbox.file_exists("frontend/src/App.tsx")
    assert sandbox.file_exists("frontend/package.json")
    assert sandbox.file_exists("standalone_app.html")
    assert sandbox.file_exists("README.md")
    assert any(f.path == "standalone_app.html" for f in manifest.files)

    # 3. Artifacts stored
    assert (sandbox.root_path / ".codex" / "artifacts" / "v1" / "api_contract.json").exists()
    assert (sandbox.root_path / ".codex" / "artifacts" / "v1" / "ownership_map.json").exists()

    # 4. Manifest and verification
    assert manifest.project_id == project_id
    assert manifest.zip_path is not None
    assert report.app_name == "AuditFlow Sales Engine"
    assert report.look_review is not None
    assert report.look_review.score_out_of_10 >= 1

    # 5. Agent runs recorded in SQLite
    runs = get_agent_runs_for_project(project_id)
    assert len(runs) >= 6
    roles = {r.agent_role for r in runs}
    assert "architect" in roles
    assert "backend_engineer" in roles
    assert "frontend_engineer" in roles
    assert "security_reviewer" in roles
    assert "workflow_mapper" in roles
    assert "design_critic" in roles


