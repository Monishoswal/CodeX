import abc
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from pydantic import BaseModel

from engine.agents.contracts import AgentBudget, AgentRole, AgentRunRecord
from engine.agents.events import AgentEvent, AgentEventType, agent_event_bus
from engine.agents.store import persist_agent_run
from engine.agents.tools import AgentToolContext
from engine.providers.base import ModelProvider
from engine.sandbox.workspace import ProjectSandbox


class AgentResult(BaseModel):
    success: bool
    agent_role: str
    output_artifact: Optional[Dict[str, Any]] = None
    files_written: list[str] = []
    error_message: Optional[str] = None
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0


class BaseAgent(abc.ABC):
    """Abstract base class for all specialized Codex agents."""

    def __init__(
        self,
        role: AgentRole,
        provider: ModelProvider,
        budget: Optional[AgentBudget] = None,
    ):
        self.role = role
        self.provider = provider
        self.budget = budget or AgentBudget()

    @abc.abstractmethod
    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        """Core execution logic implemented by each specialized agent."""
        pass

    def run(
        self,
        sandbox: ProjectSandbox,
        input_artifacts: Dict[str, Any],
        project_id: str,
        user_id: Optional[str] = None,
    ) -> AgentResult:
        """Executes the agent with telemetry tracking, budgeting, and event streaming."""
        run_id = str(uuid.uuid4())
        tool_ctx = AgentToolContext(agent_role=self.role.value, sandbox=sandbox)

        # 1. Emit Agent Started
        agent_event_bus.publish(
            AgentEvent(
                event_type=AgentEventType.AGENT_STARTED,
                agent_role=self.role.value,
                project_id=project_id,
                message=f"Agent '{self.role.value}' started.",
                payload={"provider": self.provider.model_name},
            )
        )

        record = AgentRunRecord(
            id=run_id,
            project_id=project_id,
            user_id=user_id,
            agent_role=self.role.value,
            status="running",
            provider="default",
            model=self.provider.model_name,
            input_artifacts=list(input_artifacts.keys()),
        )
        persist_agent_run(record)

        t0 = time.perf_counter()
        err_msg: Optional[str] = None

        output_art: Optional[Dict[str, Any]] = None

        try:
            output_art = self.execute(tool_ctx=tool_ctx, input_artifacts=input_artifacts)
            success = True
        except Exception as e:
            success = False
            err_msg = str(e)

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        total_tokens = getattr(self.provider, "total_tokens", 0)

        # 2. Update Run Record & Emit Final Event
        record.status = "done" if success else "failed"
        record.output_artifact = output_art
        record.error_message = err_msg
        record.latency_ms = latency_ms
        record.output_tokens = total_tokens
        record.updated_at = datetime.now(timezone.utc).isoformat()
        persist_agent_run(record)

        event_type = AgentEventType.AGENT_COMPLETED if success else AgentEventType.AGENT_FAILED
        agent_event_bus.publish(
            AgentEvent(
                event_type=event_type,
                agent_role=self.role.value,
                project_id=project_id,
                message=f"Agent '{self.role.value}' {'completed' if success else 'failed'}.",
                payload={"latency_ms": latency_ms, "error": err_msg},
            )
        )

        return AgentResult(
            success=success,
            agent_role=self.role.value,
            output_artifact=output_art,
            files_written=tool_ctx.list_files(),
            error_message=err_msg,
            latency_ms=latency_ms,
            output_tokens=total_tokens,
        )
