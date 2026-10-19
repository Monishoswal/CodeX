import ast
import json
import logging
from typing import List, Optional

from engine.builder.errors import EmptyResponseError, OutputSyntaxError
from engine.builder.scaffold import emit_frontend_scaffold
from engine.builder.schemas import ProjectPlan
from engine.builder.subagents import SubagentRole, get_subagent_system_prompt
from engine.providers.base import ModelProvider
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.builder.coder")


def build_software_files(
    plan: ProjectPlan,
    sandbox: ProjectSandbox,
    provider: Optional[ModelProvider] = None,
) -> List[str]:
    """
    Stage 3: Generates the real, production-ready backend, frontend, and tests
    tailored specifically to the ProjectPlan and writes them directly into the sandbox.
    """
    if provider is None:
        from engine.providers.registry import get_provider_for_stage
        provider = get_provider_for_stage("build")

    logger.info("Executing Stage 3: Autonomous Code Generation for '%s'...", plan.app_name)

    # 1. Generate Backend Files
    _generate_backend_code(plan, sandbox, provider)

    # 2. Generate Frontend Code
    _generate_frontend_code(plan, sandbox, provider)

    # 3. Generate Standalone HTML Application
    _generate_standalone_preview(plan, sandbox, provider)

    # 4. Generate README.md
    _generate_readme(plan, sandbox)

    return sandbox.list_files()


def _generate_backend_code(plan: ProjectPlan, sandbox: ProjectSandbox, provider: ModelProvider) -> None:
    """Prompts the AI to synthesize SQLAlchemy models, FastAPI routes, and seed data."""
    system_prompt = get_subagent_system_prompt(SubagentRole.BACKEND_ENGINEER, plan.app_name)

    # Models prompt
    models_prompt = (
        f"Project Name: {plan.app_name}\n"
        f"Entities and Fields:\n{json.dumps([e.model_dump() for e in plan.entities], indent=2)}\n\n"
        "Write 'backend/models.py' containing:\n"
        "- SQLAlchemy Base and declarative models for every entity\n"
        "- Pydantic BaseModel schemas for request creation and response serialization\n"
        "- SQLite database setup (engine, SessionLocal, get_db helper)\n"
    )
    models_code = provider.generate_text(models_prompt, system_prompt=system_prompt)
    if not models_code or not models_code.strip():
        raise EmptyResponseError(f"AI provider returned empty response when generating models for '{plan.app_name}'.")
    try:
        ast.parse(models_code)
    except SyntaxError as e:
        raise OutputSyntaxError(f"AI generated invalid Python syntax for backend models in '{plan.app_name}': {e}") from e
    sandbox.write_file("backend/models.py", models_code)

    # Main FastAPI app prompt
    routes_prompt = (
        f"Project Name: {plan.app_name}\n"
        f"API Endpoints:\n{json.dumps([ep.model_dump() for ep in plan.api_endpoints], indent=2)}\n"
        f"Workflows:\n{json.dumps([wf.model_dump() for wf in plan.workflows], indent=2)}\n\n"
        "Write 'backend/main.py' containing:\n"
        "- FastAPI app initialization with CORS middleware\n"
        "- Import models from models.py\n"
        "- Full CRUD endpoints and workflow action endpoints implementing the API plan\n"
        "- /api/health endpoint\n"
        "- /api/seed endpoint to populate initial mock database rows\n"
    )
    main_code = provider.generate_text(routes_prompt, system_prompt=system_prompt)
    if not main_code or not main_code.strip():
        raise EmptyResponseError(f"AI provider returned empty response when generating main.py for '{plan.app_name}'.")
    try:
        ast.parse(main_code)
    except SyntaxError as e:
        raise OutputSyntaxError(f"AI generated invalid Python syntax for backend main in '{plan.app_name}': {e}") from e
    sandbox.write_file("backend/main.py", main_code)

    # Requirements
    requirements_txt = (
        "fastapi>=0.115.0\n"
        "uvicorn>=0.30.0\n"
        "sqlalchemy>=2.0.0\n"
        "pydantic>=2.0.0\n"
        "pytest>=8.0.0\n"
        "httpx>=0.27.0\n"
    )
    sandbox.write_file("backend/requirements.txt", requirements_txt)

    # Tests
    test_code = (
        "import pytest\n"
        "from fastapi.testclient import TestClient\n"
        "from main import app\n\n"
        "client = TestClient(app)\n\n"
        "def test_health():\n"
        "    res = client.get('/api/health')\n"
        "    assert res.status_code == 200\n\n"
    )
    for ep in plan.api_endpoints[:4]:
        if ep.method.upper() == "GET":
            fn_name = ep.path.strip("/").replace("/", "_").replace("{", "").replace("}", "")
            test_code += (
                f"def test_{fn_name}():\n"
                f"    res = client.get('{ep.path}')\n"
                f"    assert res.status_code in (200, 404)\n\n"
            )
    sandbox.write_file("backend/test_api.py", test_code)


def _generate_frontend_code(plan: ProjectPlan, sandbox: ProjectSandbox, provider: ModelProvider) -> None:
    """Synthesizes React + TypeScript + Tailwind + Framer Motion components and pages."""
    system_prompt = get_subagent_system_prompt(SubagentRole.FRONTEND_ENGINEER, plan.app_name)

    app_prompt = (
        f"Application: {plan.app_name} - {plan.tagline}\n"
        f"Pages: {json.dumps([p.model_dump() for p in plan.pages], indent=2)}\n"
        f"Workflows: {json.dumps([w.model_dump() for w in plan.workflows], indent=2)}\n"
        f"Design Brief: {json.dumps(plan.design_brief.model_dump(), indent=2)}\n"
        f"Feature Map: {json.dumps([f.model_dump() for f in plan.feature_map], indent=2)}\n\n"
        "Write 'frontend/src/App.tsx' containing the complete application:\n"
        "- Header / navigation bar with active page indicator\n"
        "- Interactive state management for the core entities and workflows\n"
        "- Tab/page routing switching between all pages\n"
        "- Action forms and interactive buttons executing workflows (check-in, create, edit, filter)\n"
        "- Styled strictly using Tailwind CSS and Lucide icons\n"
    )
    app_tsx = provider.generate_text(app_prompt, system_prompt=system_prompt)
    if not app_tsx or not app_tsx.strip():
        raise EmptyResponseError(f"AI provider returned empty response when generating App.tsx for '{plan.app_name}'.")

    # Write complete standardized scaffolding (tsconfig, postcss, tailwind, vite, entrypoints)
    emit_frontend_scaffold(sandbox)

    # Write AI-synthesized React Application
    sandbox.write_file("frontend/src/App.tsx", app_tsx)

    # Personalize package.json and HTML title
    pkg_str = sandbox.read_file("frontend/package.json")
    try:
        pkg_data = json.loads(pkg_str)
        pkg_data["name"] = plan.app_name.lower().replace(" ", "-")
        sandbox.write_file("frontend/package.json", json.dumps(pkg_data, indent=2))
    except Exception:
        pass

    html_str = sandbox.read_file("frontend/index.html")
    sandbox.write_file("frontend/index.html", html_str.replace("<title>Application</title>", f"<title>{plan.app_name}</title>"))


def _generate_standalone_preview(plan: ProjectPlan, sandbox: ProjectSandbox, provider: ModelProvider) -> None:
    """Generates the zero-dependency interactive standalone_app.html."""
    system_prompt = (
        "You are Codex's Single-File Web Application Engineer. "
        "Create a zero-dependency, complete, production-ready standalone HTML file with CSS and JavaScript "
        "that runs directly in any browser without build tools or external servers.\n"
        "RULES:\n"
        "1. NO TEMPLATES. Style and components must match the ProjectPlan and DesignBrief.\n"
        "2. Include full client-side mock storage and interactivity (creating, editing, filtering, workflow execution).\n"
        "3. Output MUST be ONLY valid HTML code starting with <!DOCTYPE html> and ending with </html>."
    )

    prompt = (
        f"Build an interactive single-file app for: {plan.app_name}\n"
        f"Tagline: {plan.tagline}\n"
        f"Entities: {json.dumps([e.name for e in plan.entities])}\n"
        f"Pages: {json.dumps([p.title for p in plan.pages])}\n"
        f"Workflows: {json.dumps([w.name for w in plan.workflows])}\n"
        f"Palette: {json.dumps(plan.design_brief.palette)}\n"
    )

    html_code = provider.generate_text(prompt, system_prompt=system_prompt)
    if not html_code or not html_code.strip() or "<html" not in html_code.lower():
        raise EmptyResponseError(f"AI provider returned empty/invalid response when generating standalone_app.html for '{plan.app_name}'.")
    sandbox.write_file("standalone_app.html", html_code)


def _generate_readme(plan: ProjectPlan, sandbox: ProjectSandbox) -> None:
    """Creates README.md describing the project, entities, endpoints, and running instructions."""
    entities_md = "\n".join(f"- **{e.name}** (`{e.table_name}`): {e.description}" for e in plan.entities)
    endpoints_md = "\n".join(f"- `{ep.method} {ep.path}`: {ep.summary}" for ep in plan.api_endpoints)
    workflows_md = "\n".join(f"- **{w.name}**: {w.description}" for w in plan.workflows)

    readme = f"""# {plan.app_name}

> {plan.tagline}

Built autonomously by Codex.

## Domain Model
{entities_md}

## API Endpoints
{endpoints_md}

## Workflows
{workflows_md}

## Running the Application

### 1. Instant Browser Preview
Open `standalone_app.html` directly in any web browser.

### 2. Backend (FastAPI + SQLite)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
"""
    sandbox.write_file("README.md", readme)

