import logging
from typing import Optional

from engine.agents.contracts import AgentRole, FileOwnershipMap, FileOwnershipRule

logger = logging.getLogger("codex.agents.ownership")


class OwnershipEnforcer:
    """Enforces strict file write boundaries between specialized engineering agents."""

    def __init__(self, ownership_map: Optional[FileOwnershipMap] = None):
        if ownership_map is None:
            # Default production boundary rules
            self.ownership_map = FileOwnershipMap(
                rules=[
                    FileOwnershipRule(path_pattern="backend/**", owner_role=AgentRole.BACKEND_ENGINEER.value),
                    FileOwnershipRule(path_pattern="frontend/**", owner_role=AgentRole.FRONTEND_ENGINEER.value),
                    FileOwnershipRule(path_pattern="contracts/**", owner_role=AgentRole.COORDINATOR.value),
                    FileOwnershipRule(path_pattern="*", owner_role=AgentRole.COORDINATOR.value),
                ]
            )
        else:
            self.ownership_map = ownership_map

    def can_write(self, agent_role: str, file_path: str) -> bool:
        """Determines if the specified agent has permission to write or modify file_path."""
        norm_path = file_path.replace("\\", "/").lstrip("/")

        # Reviewer agents are strictly read-only
        if agent_role in (
            AgentRole.DESIGN_CRITIC.value,
            AgentRole.SECURITY_REVIEWER.value,
            AgentRole.WORKFLOW_MAPPER.value,
        ):
            return False

        # Contracts belong exclusively to Coordinator and Architect
        if norm_path.startswith("contracts/"):
            return agent_role in (AgentRole.COORDINATOR.value, AgentRole.ARCHITECT.value)

        # Scoped directories
        if agent_role == AgentRole.BACKEND_ENGINEER.value:
            return norm_path.startswith("backend/")

        if agent_role == AgentRole.FRONTEND_ENGINEER.value:
            return norm_path.startswith("frontend/")

        if agent_role in (AgentRole.COORDINATOR.value, AgentRole.ARCHITECT.value):
            return True

        return False

    def assert_can_write(self, agent_role: str, file_path: str) -> None:
        """Raises PermissionError if the specified agent attempts an unauthorized write."""
        norm_path = file_path.replace("\\", "/").lstrip("/")
        if not self.can_write(agent_role, file_path):
            if agent_role in (
                AgentRole.DESIGN_CRITIC.value,
                AgentRole.SECURITY_REVIEWER.value,
                AgentRole.WORKFLOW_MAPPER.value,
            ):
                msg = (
                    f"Read-only reviewer agent '{agent_role}' attempted unauthorized write to '{norm_path}'. "
                    f"Reviewers may only output structured findings, never edit source code directly."
                )
            elif norm_path.startswith("contracts/"):
                msg = (
                    f"Agent '{agent_role}' attempted unauthorized modification to frozen contract '{norm_path}'. "
                    f"Contracts can only be revised via a formal ContractChangeRequest to the Architect."
                )
            elif agent_role == AgentRole.BACKEND_ENGINEER.value:
                msg = (
                    f"Boundary Violation: Backend Engineer cannot write outside 'backend/'. Attempted path: '{norm_path}'."
                )
            elif agent_role == AgentRole.FRONTEND_ENGINEER.value:
                msg = (
                    f"Boundary Violation: Frontend Engineer cannot write outside 'frontend/'. Attempted path: '{norm_path}'."
                )
            else:
                msg = f"Unauthorized write attempt by '{agent_role}' to '{norm_path}'."

            logger.warning("Ownership Violation: %s", msg)
            raise PermissionError(msg)
