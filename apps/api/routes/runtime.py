"""Sandboxed Process Runner for Generated Full-Stack Applications.

Starts, monitors, and stops generated FastAPI + React/Vite apps on isolated
ports (backend 8100-8199, frontend 5200-5299) so they never collide with
CodeX Studio (:8000 / :5173).
"""

import logging
import os
import re
import socket
import subprocess
import sys
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException

from apps.api.auth import get_current_user_optional
from apps.api.models import UserModel

logger = logging.getLogger("codex.api.runtime")

router = APIRouter(prefix="/runtime", tags=["runtime"])

GENERATED_ROOT = Path(__file__).resolve().parents[2] / "generated"


def _validate_project_id(project_id: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", project_id):
        raise HTTPException(status_code=400, detail="Invalid project_id format.")
    return project_id


def _find_free_port(start: int, end: int) -> int:
    for port in range(start, end + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.2)
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError(f"No free port available in range {start}-{end}")


@dataclass
class SandboxProcessGroup:
    project_id: str
    project_dir: Path
    backend_port: int
    frontend_port: int
    backend_proc: Optional[subprocess.Popen[str]] = None
    frontend_proc: Optional[subprocess.Popen[str]] = None
    mode: str = "fullstack"
    started_at: float = field(default_factory=time.time)
    logs: deque[str] = field(default_factory=lambda: deque(maxlen=80))

    def is_backend_alive(self) -> bool:
        return self.backend_proc is not None and self.backend_proc.poll() is None

    def is_frontend_alive(self) -> bool:
        return self.frontend_proc is not None and self.frontend_proc.poll() is None

    def to_dict(self) -> dict[str, Any]:
        backend_healthy = False
        if self.is_backend_alive():
            try:
                r = httpx.get(f"http://127.0.0.1:{self.backend_port}/api/health", timeout=0.6)
                backend_healthy = r.status_code < 500
            except Exception:
                try:
                    r = httpx.get(f"http://127.0.0.1:{self.backend_port}/", timeout=0.6)
                    backend_healthy = r.status_code < 500
                except Exception:
                    backend_healthy = False

        return {
            "project_id": self.project_id,
            "status": "running" if (self.is_backend_alive() or self.is_frontend_alive()) else "stopped",
            "mode": self.mode,
            "backend_port": self.backend_port,
            "frontend_port": self.frontend_port,
            "backend_url": f"http://127.0.0.1:{self.backend_port}",
            "frontend_url": f"http://127.0.0.1:{self.frontend_port}",
            "backend_alive": self.is_backend_alive(),
            "frontend_alive": self.is_frontend_alive(),
            "backend_healthy": backend_healthy,
            "uptime_seconds": round(max(0.0, time.time() - self.started_at), 1),
            "logs": list(self.logs),
        }


_ACTIVE_SANDBOXES: dict[str, SandboxProcessGroup] = {}


def _terminate_proc(proc: Optional[subprocess.Popen[str]]) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/PID", str(proc.pid), "/T"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
        else:
            proc.terminate()
            proc.wait(timeout=3)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def stop_all_sandboxes() -> None:
    for pid in list(_ACTIVE_SANDBOXES.keys()):
        sb = _ACTIVE_SANDBOXES.pop(pid, None)
        if sb:
            _terminate_proc(sb.frontend_proc)
            _terminate_proc(sb.backend_proc)


@router.get("/list")
def api_list_sandboxes() -> dict[str, Any]:
    return {
        "sandboxes": [sb.to_dict() for sb in _ACTIVE_SANDBOXES.values()],
    }


@router.get("/status/{project_id}")
def api_sandbox_status(
    project_id: str,
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> dict[str, Any]:
    _validate_project_id(project_id)
    sb = _ACTIVE_SANDBOXES.get(project_id)
    if not sb:
        return {
            "project_id": project_id,
            "status": "stopped",
            "backend_alive": False,
            "frontend_alive": False,
            "backend_healthy": False,
            "logs": [],
        }
    return sb.to_dict()


@router.post("/stop/{project_id}")
def api_stop_sandbox(
    project_id: str,
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> dict[str, Any]:
    _validate_project_id(project_id)
    sb = _ACTIVE_SANDBOXES.pop(project_id, None)
    if not sb:
        return {"project_id": project_id, "status": "stopped"}
    _terminate_proc(sb.frontend_proc)
    _terminate_proc(sb.backend_proc)
    return {"project_id": project_id, "status": "stopped"}


@router.post("/start/{project_id}")
def api_start_sandbox(
    project_id: str,
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> dict[str, Any]:
    _validate_project_id(project_id)
    project_dir = GENERATED_ROOT / project_id
    if not project_dir.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Generated app directory for '{project_id}' not found. Build the app first.",
        )

    # Return existing live sandbox if still running
    existing = _ACTIVE_SANDBOXES.get(project_id)
    if existing and (existing.is_backend_alive() or existing.is_frontend_alive()):
        return existing.to_dict()

    backend_port = _find_free_port(8100, 8199)
    frontend_port = _find_free_port(5200, 5299)

    sb = SandboxProcessGroup(
        project_id=project_id,
        project_dir=project_dir,
        backend_port=backend_port,
        frontend_port=frontend_port,
    )

    backend_dir = project_dir / "backend"
    frontend_dir = project_dir / "frontend"

    # 1. Start FastAPI Backend
    if (backend_dir / "main.py").exists():
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        sb.backend_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(backend_port),
            ],
            cwd=str(backend_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        sb.logs.append(f"Started backend uvicorn on 127.0.0.1:{backend_port}")

        # Wait up to 6s for backend readiness
        deadline = time.time() + 6.0
        while time.time() < deadline:
            if sb.backend_proc.poll() is not None:
                break
            try:
                resp = httpx.get(f"http://127.0.0.1:{backend_port}/api/health", timeout=0.4)
                if resp.status_code < 500:
                    sb.logs.append("Backend /api/health ready.")
                    break
            except Exception:
                try:
                    resp = httpx.get(f"http://127.0.0.1:{backend_port}/", timeout=0.4)
                    if resp.status_code < 500:
                        sb.logs.append("Backend root endpoint ready.")
                        break
                except Exception:
                    pass
            time.sleep(0.25)

    # 2. Start Frontend (Vite dev server if package.json + node_modules/npm, else standalone HTTP server)
    started_vite = False
    npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
    if (frontend_dir / "package.json").exists():
        node_modules_dir = frontend_dir / "node_modules"
        if not node_modules_dir.exists():
            sb.logs.append("Installing frontend dependencies (first run)...")
            try:
                install_res = subprocess.run(
                    [npm_cmd, "install", "--no-audit", "--no-fund"],
                    cwd=str(frontend_dir),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=90,
                )
                if install_res.returncode != 0:
                    sb.logs.append(f"npm install exited with {install_res.returncode}; falling back to standalone server.")
            except Exception as e:
                sb.logs.append(f"npm install failed ({e}); falling back to standalone server.")

        if node_modules_dir.exists():
            fe_env = os.environ.copy()
            fe_env["VITE_API_URL"] = f"http://127.0.0.1:{backend_port}"
            sb.frontend_proc = subprocess.Popen(
                [npm_cmd, "run", "dev", "--", "--host", "127.0.0.1", "--port", str(frontend_port)],
                cwd=str(frontend_dir),
                env=fe_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            sb.mode = "fullstack"
            sb.logs.append(f"Started Vite frontend on 127.0.0.1:{frontend_port}")
            deadline = time.time() + 10.0
            while time.time() < deadline:
                if sb.frontend_proc.poll() is not None:
                    break
                try:
                    r = httpx.get(f"http://127.0.0.1:{frontend_port}/", timeout=0.4)
                    if r.status_code == 200:
                        started_vite = True
                        sb.logs.append("Vite frontend server ready.")
                        break
                except Exception:
                    pass
                time.sleep(0.3)

    if not started_vite:
        _terminate_proc(sb.frontend_proc)
        sb.frontend_proc = None
        standalone = project_dir / "standalone_app.html"
        if standalone.exists():
            sb.mode = "backend_plus_standalone"
            sb.frontend_proc = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "http.server",
                    str(frontend_port),
                    "--bind",
                    "127.0.0.1",
                ],
                cwd=str(project_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            sb.logs.append(f"Serving standalone_app.html on http://127.0.0.1:{frontend_port}/standalone_app.html")
            time.sleep(0.6)

    _ACTIVE_SANDBOXES[project_id] = sb
    result = sb.to_dict()
    if sb.mode == "backend_plus_standalone":
        result["frontend_url"] = f"http://127.0.0.1:{frontend_port}/standalone_app.html"
    return result


@router.post("/smoke-test/{project_id}")
def api_run_smoke_test(
    project_id: str,
    current_user: Optional[UserModel] = Depends(get_current_user_optional),
) -> dict[str, Any]:
    """Runs a real headless Chrome/Edge CDP smoke test against the live sandbox or standalone HTML."""
    from engine.builder.evaluator import run_headless_smoke_test

    _validate_project_id(project_id)
    sb = _ACTIVE_SANDBOXES.get(project_id)
    if sb and (sb.is_backend_alive() or sb.is_frontend_alive()):
        info = sb.to_dict()
        url = (
            f"http://127.0.0.1:{sb.frontend_port}/standalone_app.html"
            if sb.mode == "backend_plus_standalone"
            else info["frontend_url"]
        )
        smoke = run_headless_smoke_test(url=url)
        return smoke.model_dump()

    html_path = GENERATED_ROOT / project_id / "standalone_app.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail=f"No generated app or HTML found for '{project_id}'.")
    smoke = run_headless_smoke_test(html_content=html_path.read_text(encoding="utf-8", errors="ignore"))
    return smoke.model_dump()
