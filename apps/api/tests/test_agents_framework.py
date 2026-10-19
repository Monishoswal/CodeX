import uuid
from pathlib import Path
from typing import Any, Dict

import pytest

from engine.agents.base import BaseAgent
from engine.agents.contracts import (
    AgentRole,
    AgentRunRecord,
    ApiContract,
    ApiEndpointContract,
)
from engine.agents.events import AgentEvent, AgentEventType, agent_event_bus
from engine.agents.ownership import OwnershipEnforcer
from engine.agents.store import ArtifactStore, get_agent_runs_for_project, persist_agent_run
from engine.agents.tools import AgentToolContext
from engine.sandbox.workspace import ProjectSandbox
from engine.tests.fixtures.fixture_provider import FixtureProvider


def test_ownership_enforcer_boundaries():
    """Verifies that OwnershipEnforcer strictly blocks cross-folder writes and contract alterations."""
    enforcer = OwnershipEnforcer()

    # Backend Engineer Permissions
    assert enforcer.can_write(AgentRole.BACKEND_ENGINEER.value, "backend/main.py") is True
    assert enforcer.can_write(AgentRole.BACKEND_ENGINEER.value, "backend/models.py") is True
    assert enforcer.can_write(AgentRole.BACKEND_ENGINEER.value, "frontend/src/App.tsx") is False
    assert enforcer.can_write(AgentRole.BACKEND_ENGINEER.value, "contracts/api.json") is False

    with pytest.raises(PermissionError) as exc_be:
        enforcer.assert_can_write(AgentRole.BACKEND_ENGINEER.value, "frontend/src/App.tsx")
    assert "Boundary Violation: Backend Engineer cannot write outside 'backend/'" in str(exc_be.value)

    # Frontend Engineer Permissions
    assert enforcer.can_write(AgentRole.FRONTEND_ENGINEER.value, "frontend/src/App.tsx") is True
    assert enforcer.can_write(AgentRole.FRONTEND_ENGINEER.value, "backend/models.py") is False

    with pytest.raises(PermissionError) as exc_fe:
        enforcer.assert_can_write(AgentRole.FRONTEND_ENGINEER.value, "backend/models.py")
    assert "Boundary Violation: Frontend Engineer cannot write outside 'frontend/'" in str(exc_fe.value)

    # Contract protection against engineers
    with pytest.raises(PermissionError) as exc_contract:
        enforcer.assert_can_write(AgentRole.FRONTEND_ENGINEER.value, "contracts/api.json")
    assert "frozen contract" in str(exc_contract.value)

    # Reviewers are strictly read-only
    for reviewer_role in (AgentRole.DESIGN_CRITIC.value, AgentRole.SECURITY_REVIEWER.value, AgentRole.WORKFLOW_MAPPER.value):
        assert enforcer.can_write(reviewer_role, "backend/main.py") is False
        with pytest.raises(PermissionError) as exc_rev:
            enforcer.assert_can_write(reviewer_role, "backend/main.py")
        assert "Read-only reviewer agent" in str(exc_rev.value)


def test_artifact_store_versioning(tmp_path: Path):
    """Verifies versioned storage of structured Pydantic artifacts."""
    sandbox = ProjectSandbox(project_id="test_store_proj", base_dir=tmp_path)
    store = ArtifactStore(sandbox)

    contract_v1 = ApiContract(
        version=1,
        app_name="HabitPulse",
        endpoints=[ApiEndpointContract(method="GET", path="/api/habits", summary="List habits")],
        frozen=False,
    )

    p1 = store.save_artifact("api", contract_v1, version=1)
    assert p1.exists()

    loaded_v1 = store.load_artifact("api", ApiContract, version=1)
    assert loaded_v1 is not None
    assert loaded_v1.version == 1
    assert loaded_v1.app_name == "HabitPulse"
    assert len(loaded_v1.endpoints) == 1

    contract_v2 = ApiContract(
        version=2,
        app_name="HabitPulse",
        endpoints=[
            ApiEndpointContract(method="GET", path="/api/habits", summary="List habits"),
            ApiEndpointContract(method="POST", path="/api/habits", summary="Create habit"),
        ],
        frozen=True,
    )
    p2 = store.save_artifact("api", contract_v2, version=2)
    assert p2.exists()

    loaded_v2 = store.load_artifact("api", ApiContract, version=2)
    assert loaded_v2 is not None
    assert loaded_v2.version == 2
    assert len(loaded_v2.endpoints) == 2


def test_agent_runs_persistence_and_user_scoping():
    """Verifies agent_runs table recording, updating, and user-scoped retrieval."""
    test_proj = f"proj_{uuid.uuid4().hex[:8]}"
    user_a = f"user_a_{uuid.uuid4().hex[:6]}"
    user_b = f"user_b_{uuid.uuid4().hex[:6]}"

    run_1 = AgentRunRecord(
        id=str(uuid.uuid4()),
        project_id=test_proj,
        user_id=user_a,
        agent_role="architect",
        status="done",
        provider="fixture",
        model="fixture-v1",
        input_tokens=100,
        output_tokens=250,
        latency_ms=120.5,
    )
    persist_agent_run(run_1)

    run_2 = AgentRunRecord(
        id=str(uuid.uuid4()),
        project_id=test_proj,
        user_id=user_b,
        agent_role="backend_engineer",
        status="done",
        provider="fixture",
        model="fixture-v1",
        input_tokens=300,
        output_tokens=800,
        latency_ms=450.0,
    )
    persist_agent_run(run_2)

    # Scoped retrieval for user_a returns only user_a's run
    runs_a = get_agent_runs_for_project(test_proj, user_id=user_a)
    assert len(runs_a) == 1
    assert runs_a[0].agent_role == "architect"

    # Scoped retrieval for user_b returns only user_b's run
    runs_b = get_agent_runs_for_project(test_proj, user_id=user_b)
    assert len(runs_b) == 1
    assert runs_b[0].agent_role == "backend_engineer"


def test_agent_event_bus():
    """Verifies that AgentEventBus dispatches events to registered subscribers."""
    agent_event_bus.clear()
    events_received: list[AgentEvent] = []

    def subscriber(ev: AgentEvent):
        events_received.append(ev)

    agent_event_bus.subscribe(subscriber)

    agent_event_bus.publish(
        AgentEvent(
            event_type=AgentEventType.AGENT_STARTED,
            agent_role="architect",
            project_id="test_proj_ev",
            message="Planning system architecture...",
        )
    )

    assert len(events_received) == 1
    assert events_received[0].agent_role == "architect"
    assert events_received[0].event_type == AgentEventType.AGENT_STARTED


class DummyBackendAgent(BaseAgent):
    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        tool_ctx.write_file("backend/dummy.py", "def test_dummy(): pass\n")
        return {"files": ["backend/dummy.py"]}


def test_base_agent_execution_lifecycle(tmp_path: Path):
    """Verifies BaseAgent lifecycle: runs tool actions, tracks tokens/latency, and emits events."""
    sandbox = ProjectSandbox(project_id="test_agent_life", base_dir=tmp_path)
    sandbox.clean()

    provider = FixtureProvider()
    agent = DummyBackendAgent(role=AgentRole.BACKEND_ENGINEER, provider=provider)

    result = agent.run(sandbox=sandbox, input_artifacts={}, project_id="test_agent_life")

    assert result.success is True
    assert result.agent_role == "backend_engineer"
    assert sandbox.file_exists("backend/dummy.py")
    assert sandbox.read_file("backend/dummy.py") == "def test_dummy(): pass\n"
