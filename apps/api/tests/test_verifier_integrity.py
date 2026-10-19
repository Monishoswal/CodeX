"""
Regression tests for Milestone R4: Deterministic Verifier Integrity.
Verifies real syntax validation, feature contract checks, and environment security.
"""

from pathlib import Path

from engine.builder.scaffold import emit_frontend_scaffold
from engine.builder.schemas import FeatureMapItem, ProjectPlan
from engine.builder.verifier import verify_build
from engine.sandbox.runner import get_sanitized_environment
from engine.sandbox.workspace import ProjectSandbox


def _make_sample_plan() -> ProjectPlan:
    return ProjectPlan(
        app_name="Verification Sample App",
        tagline="Sample for verifier tests",
        feature_map=[
            FeatureMapItem(
                feature_id="feat-core",
                feature_name="Core Data Management",
                implemented_in_entities=["TaskItem"],
                implemented_in_endpoints=["/api/tasks"],
                implemented_in_pages=["dashboard"],
            )
        ],
    )


def test_verifier_passes_on_complete_valid_software(tmp_path: Path) -> None:
    sandbox = ProjectSandbox(project_id="test_verify_pass", base_dir=tmp_path)
    emit_frontend_scaffold(sandbox)

    # Write valid backend files
    sandbox.write_file(
        "backend/models.py",
        "from pydantic import BaseModel\nclass TaskItem(BaseModel):\n    id: int\n    title: str\n",
    )
    sandbox.write_file(
        "backend/main.py",
        "from fastapi import FastAPI\napp = FastAPI()\n@app.get('/api/tasks')\ndef list_tasks(): return []\n",
    )
    sandbox.write_file("backend/requirements.txt", "fastapi>=0.100.0\n")
    sandbox.write_file("backend/test_api.py", "def test_tasks(): assert True\n")
    sandbox.write_file("frontend/src/App.tsx", "export default function App() { return <div>dashboard</div>; }")
    sandbox.write_file("standalone_app.html", "<!DOCTYPE html><html><body>App</body></html>")
    sandbox.write_file("README.md", "# Verification Sample App\n")

    plan = _make_sample_plan()
    res = verify_build(plan=plan, sandbox=sandbox)

    assert res.all_passed is True
    assert len(res.missing_files) == 0
    assert len(res.typecheck_errors) == 0
    assert len(res.feature_contract_violations) == 0


def test_verifier_detects_missing_scaffold_file(tmp_path: Path) -> None:
    sandbox = ProjectSandbox(project_id="test_verify_missing", base_dir=tmp_path)
    emit_frontend_scaffold(sandbox)

    # Remove tsconfig.json
    (sandbox.root_path / "frontend" / "tsconfig.json").unlink()

    sandbox.write_file("backend/models.py", "class TaskItem: pass\n")
    sandbox.write_file("backend/main.py", "from fastapi import FastAPI\napp = FastAPI()\n@app.get('/api/tasks')\ndef t(): pass\n")
    sandbox.write_file("backend/requirements.txt", "fastapi\n")
    sandbox.write_file("backend/test_api.py", "def test(): pass\n")
    sandbox.write_file("frontend/src/App.tsx", "export default function App() { return <div>dashboard</div>; }")
    sandbox.write_file("standalone_app.html", "<html></html>")
    sandbox.write_file("README.md", "# App")

    plan = _make_sample_plan()
    res = verify_build(plan=plan, sandbox=sandbox)

    assert res.all_passed is False
    assert "frontend/tsconfig.json" in res.missing_files


def test_verifier_detects_backend_syntax_error(tmp_path: Path) -> None:
    sandbox = ProjectSandbox(project_id="test_verify_syntax", base_dir=tmp_path)
    emit_frontend_scaffold(sandbox)

    # Introduce invalid Python syntax in main.py
    sandbox.write_file("backend/models.py", "class TaskItem: pass\n")
    sandbox.write_file("backend/main.py", "def broken_syntax(:\n    pass\n")
    sandbox.write_file("backend/requirements.txt", "fastapi\n")
    sandbox.write_file("backend/test_api.py", "def test(): pass\n")
    sandbox.write_file("frontend/src/App.tsx", "export default function App() { return <div>dashboard</div>; }")
    sandbox.write_file("standalone_app.html", "<html></html>")
    sandbox.write_file("README.md", "# App")

    plan = _make_sample_plan()
    res = verify_build(plan=plan, sandbox=sandbox)

    assert res.all_passed is False
    assert any("SyntaxError" in err for err in res.typecheck_errors)


def test_verifier_rejects_missing_feature_contract(tmp_path: Path) -> None:
    sandbox = ProjectSandbox(project_id="test_verify_feat", base_dir=tmp_path)
    emit_frontend_scaffold(sandbox)

    # Models does not define TaskItem, main does not define /api/tasks
    sandbox.write_file("backend/models.py", "class OtherItem: pass\n")
    sandbox.write_file("backend/main.py", "from fastapi import FastAPI\napp = FastAPI()\n@app.get('/api/other')\ndef o(): pass\n")
    sandbox.write_file("backend/requirements.txt", "fastapi\n")
    sandbox.write_file("backend/test_api.py", "def test(): pass\n")
    sandbox.write_file("frontend/src/App.tsx", "export default function App() { return <div>dashboard</div>; }")
    sandbox.write_file("standalone_app.html", "<html></html>")
    sandbox.write_file("README.md", "# App")

    plan = _make_sample_plan()
    res = verify_build(plan=plan, sandbox=sandbox)

    assert res.all_passed is False
    assert len(res.feature_contract_violations) > 0
    assert any("TaskItem" in v for v in res.feature_contract_violations)


def test_runner_environment_strips_api_keys_and_secrets(monkeypatch) -> None:
    """Verifies that AllowlistedRunner strips sensitive API keys from child subprocess env."""
    monkeypatch.setenv("GROQ_API_KEY", "gsk_fake_secret_key_12345")
    monkeypatch.setenv("GEMINI_API_KEY", "AIzaSyFakeSecretKey67890")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-fakeopenai1234")
    monkeypatch.setenv("JWT_SECRET", "super-secret-jwt-token")

    env = get_sanitized_environment()
    assert "GROQ_API_KEY" not in env
    assert "GEMINI_API_KEY" not in env
    assert "OPENAI_API_KEY" not in env
    assert "JWT_SECRET" not in env

    # Ensure no environment variable contains sensitive keywords
    for k in env:
        assert "KEY" not in k.upper()
        assert "SECRET" not in k.upper()
        assert "TOKEN" not in k.upper()
