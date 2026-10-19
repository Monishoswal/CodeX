import logging
from typing import List, Optional

from engine.agents.ownership import OwnershipEnforcer
from engine.sandbox.runner import AllowlistedRunner, CommandResult
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.agents.tools")


class AgentToolContext:
    """Provides scoped file and execution tools to an active agent, enforcing boundary ownership."""

    def __init__(
        self,
        agent_role: str,
        sandbox: ProjectSandbox,
        enforcer: Optional[OwnershipEnforcer] = None,
        runner: Optional[AllowlistedRunner] = None,
    ):
        self.agent_role = agent_role
        self.sandbox = sandbox
        self.enforcer = enforcer or OwnershipEnforcer()
        self.runner = runner or AllowlistedRunner(sandbox)

    def write_file(self, rel_path: str, content: str) -> None:
        """Writes content to rel_path after validating caller ownership permissions."""
        self.enforcer.assert_can_write(self.agent_role, rel_path)
        self.sandbox.write_file(rel_path, content)
        logger.info("Agent '%s' wrote file '%s' (%d bytes)", self.agent_role, rel_path, len(content.encode("utf-8")))

    def read_file(self, rel_path: str) -> str:
        """Reads content of rel_path from sandbox."""
        if not self.sandbox.file_exists(rel_path):
            raise FileNotFoundError(f"File '{rel_path}' does not exist in sandbox.")
        return self.sandbox.read_file(rel_path)

    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """Lists files in the sandbox, optionally filtered by prefix."""
        all_files = self.sandbox.list_files()
        if prefix:
            norm_prefix = prefix.replace("\\", "/").strip("/") + "/"
            return [f for f in all_files if f.startswith(norm_prefix)]
        return all_files

    def file_exists(self, rel_path: str) -> bool:
        """Checks if a file exists in the sandbox."""
        return self.sandbox.file_exists(rel_path)

    def run_command(self, name: str, extra_args: Optional[List[str]] = None) -> CommandResult:
        """Runs an allowlisted command in the sanitized sandbox environment."""
        # Only allow Backend and Frontend engineers and Coordinator to run commands
        if self.agent_role not in ("backend_engineer", "frontend_engineer", "coordinator"):
            raise PermissionError(f"Agent '{self.agent_role}' does not have command execution privileges.")
        return self.runner.run_command(name, extra_args=extra_args)
