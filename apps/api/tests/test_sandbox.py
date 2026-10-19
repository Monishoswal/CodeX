import os
import pytest
from pathlib import Path

from engine.sandbox.workspace import ProjectSandbox
from engine.sandbox.runner import AllowlistedRunner, ALLOWLISTED_COMMANDS


def test_sandbox_path_containment(tmp_path: Path):
    sandbox = ProjectSandbox(project_id="test-proj-1", base_dir=tmp_path)

    # Valid write
    res = sandbox.write_file("backend/main.py", "print('hello')")
    assert res["status"] == "written"
    assert sandbox.file_exists("backend/main.py")
    assert sandbox.read_file("backend/main.py") == "print('hello')"

    # Escape attempt via parent traversal
    with pytest.raises(PermissionError):
        sandbox.write_file("../../../evil.py", "malicious")

    with pytest.raises(PermissionError):
        sandbox.read_file("../../../secret.txt")


def test_sandbox_file_listing_and_zip(tmp_path: Path):
    sandbox = ProjectSandbox(project_id="test-proj-2", base_dir=tmp_path)
    sandbox.write_file("src/App.tsx", "export default () => <div>App</div>;")
    sandbox.write_file("src/main.tsx", "import App from './App';")
    sandbox.write_file("backend/app.py", "from fastapi import FastAPI")

    files = sandbox.list_files()
    assert "src/App.tsx" in files
    assert "backend/app.py" in files

    zip_path = sandbox.export_zip()
    assert zip_path.exists()
    assert zip_path.stat().st_size > 0


def test_allowlisted_runner_blocks_arbitrary_commands(tmp_path: Path):
    sandbox = ProjectSandbox(project_id="test-proj-3", base_dir=tmp_path)
    runner = AllowlistedRunner(sandbox)

    # Disallowed commands must raise ValueError immediately without shell execution
    with pytest.raises(ValueError, match="not in the allowlist"):
        runner.run_command("curl")

    with pytest.raises(ValueError, match="not in the allowlist"):
        runner.run_command("rm_rf")

    with pytest.raises(ValueError, match="not in the allowlist"):
        runner.run_command("cat")
