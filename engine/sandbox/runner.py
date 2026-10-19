import os
import subprocess
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from engine.sandbox.workspace import ProjectSandbox

ALLOWLISTED_COMMANDS: Dict[str, Dict[str, Any]] = {
    "npm_install": {
        "cwd_rel": "frontend",
        "cmd_windows": "cmd /c npm install",
        "cmd_posix": "npm install",
        "timeout": 180,
    },
    "npm_build": {
        "cwd_rel": "frontend",
        "cmd_windows": "cmd /c npm run build",
        "cmd_posix": "npm run build",
        "timeout": 120,
    },
    "typecheck": {
        "cwd_rel": "frontend",
        "cmd_windows": "cmd /c npx tsc --noEmit",
        "cmd_posix": "npx tsc --noEmit",
        "timeout": 60,
    },
    "lint": {
        "cwd_rel": "frontend",
        "cmd_windows": "cmd /c npm run lint",
        "cmd_posix": "npm run lint",
        "timeout": 60,
    },
    "pytest": {
        "cwd_rel": "backend",
        "cmd_windows": "python -m pytest",
        "cmd_posix": "python3 -m pytest",
        "timeout": 60,
    },
    "playwright_run": {
        "cwd_rel": "frontend",
        "cmd_windows": "cmd /c npx playwright test",
        "cmd_posix": "npx playwright test",
        "timeout": 90,
    },
}


@dataclass
class CommandResult:
    command_name: str
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: float
    success: bool


SAFE_ENV_KEYS = {
    "PATH",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
    "PATHEXT",
    "APPDATA",
    "LOCALAPPDATA",
    "HOME",
    "USERPROFILE",
    "COMSPEC",
    "WINDIR",
}

BLOCKED_SECRET_SUBSTRINGS = (
    "KEY",
    "SECRET",
    "TOKEN",
    "PASSWORD",
    "CREDENTIAL",
    "AUTH",
    "GROQ",
    "GEMINI",
    "OPENAI",
    "JWT",
)


def get_sanitized_environment() -> Dict[str, str]:
    """Builds a minimal clean environment stripping all API keys and secrets."""
    clean_env: Dict[str, str] = {}
    for k, v in os.environ.items():
        k_upper = k.upper()
        if k_upper in SAFE_ENV_KEYS:
            if not any(b in k_upper for b in ("KEY", "SECRET", "TOKEN", "AUTH")):
                clean_env[k] = v
    for k in list(clean_env.keys()):
        if any(b in k.upper() for b in BLOCKED_SECRET_SUBSTRINGS):
            clean_env.pop(k, None)
    return clean_env


class AllowlistedRunner:
    """Executes only allowlisted build, test, and verification commands in the sandbox."""

    def __init__(self, sandbox: ProjectSandbox):
        self.sandbox = sandbox

    def run_command(self, name: str, extra_args: Optional[List[str]] = None) -> CommandResult:
        if name not in ALLOWLISTED_COMMANDS:
            raise ValueError(
                f"Command '{name}' is not in the allowlist. Allowed commands: {list(ALLOWLISTED_COMMANDS.keys())}"
            )

        spec = ALLOWLISTED_COMMANDS[name]
        is_win = os.name == "nt"
        base_cmd = spec["cmd_windows"] if is_win else spec["cmd_posix"]
        cmd_str = base_cmd + (" " + " ".join(extra_args) if extra_args else "")

        cwd_path = self.sandbox.root_path / spec["cwd_rel"]
        # If cwd doesn't exist yet, run at sandbox root
        if not cwd_path.exists():
            cwd_path = self.sandbox.root_path

        sanitized_env = get_sanitized_environment()

        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                cmd_str,
                shell=True,
                cwd=str(cwd_path),
                env=sanitized_env,
                capture_output=True,
                text=True,
                timeout=float(spec["timeout"]),
            )
            duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            return CommandResult(
                command_name=name,
                exit_code=proc.returncode,
                stdout=proc.stdout,
                stderr=proc.stderr,
                duration_ms=duration_ms,
                success=proc.returncode == 0,
            )
        except subprocess.TimeoutExpired as e:
            duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            return CommandResult(
                command_name=name,
                exit_code=-1,
                stdout=(e.stdout.decode("utf-8", errors="ignore") if isinstance(e.stdout, bytes) else (e.stdout or "")),
                stderr=f"Command timed out after {spec['timeout']}s",
                duration_ms=duration_ms,
                success=False,
            )
        except Exception as e:
            duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            return CommandResult(
                command_name=name,
                exit_code=-1,
                stdout="",
                stderr=f"Execution error: {str(e)}",
                duration_ms=duration_ms,
                success=False,
            )
