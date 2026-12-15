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
    try:
        app_tsx = provider.generate_text(app_prompt, system_prompt=system_prompt)
    except Exception as e:
        logger.warning("AI provider failed to generate frontend code (%s). Using adaptive composer.", e)
        app_tsx = None

    is_stub = (
        not app_tsx
        or len(app_tsx.strip()) < 500
        or "auditflow sales engine" in app_tsx.lower()
        or ("<div><h1>" in app_tsx and len(app_tsx.strip().splitlines()) < 20)
        or ("export default" not in app_tsx)
    )

    # Write complete standardized scaffolding (tsconfig, postcss, tailwind, vite, entrypoints)
    emit_frontend_scaffold(sandbox)

    if is_stub:
        logger.info("Frontend code for '%s' is a stub or missing. Generating complete adaptive application with UI Kit.", plan.app_name)
        from generators.blueprint.archetypes import resolve_benchmark_bundle
        from generators.frontend_composer import compose_frontend_files

        bundle = resolve_benchmark_bundle(plan.app_name)
        active_bp = bundle.blueprint
        active_bp.app_name = plan.app_name
        active_bp.product_tagline = plan.tagline
        files = compose_frontend_files(
            project_id=sandbox.project_id,
            blueprint=active_bp,
            direction=bundle.primary_direction,
            sample_seed_data=bundle.sample_seed_data,
        )
        for f in files:
            sandbox.write_file(f.path, f.content)
    else:
        assert app_tsx is not None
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


def synthesize_master_frontend_prompt(plan: ProjectPlan, architect_provider: ModelProvider) -> str:
    """
    Stage 1 (Architect / Key 1): Compiles all user inputs, business rules, workflows, features,
    and aesthetic tokens into a single hyper-targeted, high-craft specification prompt for the Site Builder.
    """
    system_prompt = (
        "You are Codex's Principal Design Architect & Creative Technologist. "
        "Your task is to synthesize all user inputs, business rules, features, workflows, and aesthetic preferences "
        "into a single, comprehensive Master Technical Specification for the Site Builder LLM.\n"
        "The Master Specification must instruct the builder to output an authentic, editorial, motion-led application "
        "inspired directly by kinetic-frontend with high craft.\n"
        "MANDATORY SPECIFICATIONS TO SYNTHESIZE:\n"
        "1. Full-bleed editorial layout with Space Grotesk headline + DM Mono data tokens + Georgia italic accents.\n"
        "2. Interactive 3D/cosmic orbital apparatus (#heroArt) with core sphere, rotating rings, coordinates, and pointer tilt.\n"
        "3. Slanted marquee principle ticker customized with 5-6 domain slogans.\n"
        "4. 3 tactile feature cards with geometric CSS art.\n"
        "5. Sensory lighting / environment 3-way switcher.\n"
        "6. Operational registry table with 6-8 authentic domain seed records (no placeholders like 'Alpha Spec' or 'Demo Data').\n"
        "7. Interactive inspection dialog (<dialog class='project-dialog'>) with tags and specifications.\n"
        "8. Count-up KPI stats, ambient SVG noise, and custom pointer cursor.\n"
        "Output ONLY the clear, exhaustive prompt instructions for the site builder LLM."
    )

    architect_input = (
        f"Synthesize the master frontend prompt for:\n"
        f"App Name: {plan.app_name}\n"
        f"Tagline: {plan.tagline}\n"
        f"Entities: {json.dumps([e.name for e in plan.entities])}\n"
        f"Workflows: {json.dumps([w.name for w in plan.workflows])}\n"
        f"Palette: {json.dumps(plan.design_brief.palette)}\n"
        f"Features: {json.dumps([getattr(f, 'name', str(f)) for f in getattr(plan, 'features', [])])}\n"
        f"Audience/Understanding: {json.dumps(getattr(plan, 'understanding', {}))}\n"
        f"Clarifications: {json.dumps(getattr(plan, 'clarifications', {}))}\n"
    )

    try:
        master_prompt = architect_provider.generate_text(architect_input, system_prompt=system_prompt)
        if master_prompt and len(master_prompt.strip()) > 200:
            return master_prompt.strip()
    except Exception as e:
        logger.warning("Architect provider failed to synthesize master prompt (%s). Using deterministic template.", e)

    return (
        f"Build an interactive single-file editorial app for: {plan.app_name}\n"
        f"Tagline: {plan.tagline}\n"
        f"Domain Entities: {json.dumps([e.name for e in plan.entities])}\n"
        f"Workflows: {json.dumps([w.name for w in plan.workflows])}\n"
        f"Palette: {json.dumps(plan.design_brief.palette)}\n"
        "Include 3D cosmic orbital stage (#heroArt), marquee ticker, 3 tactile cards, sensory lighting switcher, "
        "and a dense operational registry table pre-seeded with 6-8 authentic domain records and detail modal.\n"
    )


def _generate_standalone_preview(plan: ProjectPlan, sandbox: ProjectSandbox, provider: ModelProvider) -> None:
    """Generates the zero-dependency interactive standalone_app.html via the 2-Stage Architect -> Builder pipeline."""
    from apps.api.config import settings
    from engine.providers.groq_provider import GroqProvider

    # Resolve Key 2 (Site Builder) vs Key 1 (Architect / Text)
    builder_key = settings.get_groq_key(role="builder")
    architect_provider = provider
    if builder_key and isinstance(provider, GroqProvider) and builder_key != provider.api_key:
        logger.info("Engaging dedicated Site Builder provider (Key 2)...")
        builder_provider = GroqProvider(
            api_key=builder_key,
            base_url=provider.base_url,
            model_name=provider.model_name,
        )
    else:
        builder_provider = provider

    # Stage 1: The Architect (Key 1) synthesizes all user inputs into the Master Specification
    logger.info("Stage 1: Architect (Key 1) compiling Master Frontend Specification for '%s'...", plan.app_name)
    master_prompt = synthesize_master_frontend_prompt(plan, architect_provider)

    system_prompt = (
        "You are Codex's Principal Web Experience Architect & Creative Technologist. "
        "Create an extraordinary, production-grade, zero-dependency standalone HTML application (with embedded modern CSS and JavaScript) "
        "that runs directly in any browser with award-winning editorial kinetic UI/UX craft inspired by kinetic-frontend.\n"
        "MANDATORY KINETIC CRAFT SPECIFICATIONS:\n"
        "1. ATMOSPHERE & PHYSICALITY: High-contrast typography pairing Space Grotesk (editorial grotesque) and DM Mono (code/metrics) with Georgia italic accents. "
        "Include an ambient SVG fractal noise overlay (<div class='page-noise'></div>), top scroll-progress indicator (<div class='scroll-progress'><span></span></div>), "
        "responsive dark/light theme switching (with CSS variables: --bg, --text, --lime, --coral, --line), "
        "pointer-tracking custom cursor (.cursor-dot, .cursor-ring), and magnetic button hovers (.magnetic).\n"
        "2. MOTION WITH INTENT: Smooth viewport reveals via IntersectionObserver (.reveal.is-visible), animated count-up numbers (data-count) on all KPI metrics, "
        "and interactive item detail dialogs (<dialog class='project-dialog'>) with tag chips.\n"
        "3. ZERO AI GENERATOR ARTIFACTS: NEVER use placeholder phrases like 'Active Archetype', 'Demo Seed Data', 'Alpha Spec', or 'Beta Unit'. "
        "All text, metrics, and records must be 100% authentic to the user's specific domain (e.g. for Jewelry: real items like 18K Gold Solitaire Ring, SKUs, carats, valuation, vault vs showcase status).\n"
        "4. HIGH DATA DENSITY & FULL VIEWPORT: Below the KPI metric cards, ALWAYS render a rich, searchable, filterable Data Table / Grid with status badges and action buttons. NO empty white voids!\n"
        "5. COMMAND PALETTE & TELEMETRY: Raycast/Spotlight-style Command Palette triggered by Cmd+K / Ctrl+K and an icon button. Interactive Telemetry HUD for workflow actions.\n"
        "6. LIVING STATE & SOUND: Pre-seed 6-10 realistic, domain-specific records in client localStorage with Web Audio API tactile feedback and a mute toggle.\n"
        "7. Output MUST be ONLY valid HTML code starting with <!DOCTYPE html> and ending with </html>."
    )

    # Stage 2: The Builder (Key 2) generates the frontend from the Architect's Master Prompt
    logger.info("Stage 2: Builder (Key 2) generating application code from Master Specification...")
    try:
        html_code = builder_provider.generate_text(master_prompt, system_prompt=system_prompt)
    except Exception as e:
        logger.warning("Builder provider failed to generate standalone_app.html (%s). Using fallback composer.", e)
        html_code = None

    clean_code = ""
    if html_code and html_code.strip():
        raw = html_code.strip()
        if raw.startswith("```html"):
            raw = raw[len("```html"):].strip()
        elif raw.startswith("```"):
            raw = raw[len("```"):].strip()

        if raw.endswith("```"):
            raw = raw[:-3].strip()

        # Extract strictly between <!DOCTYPE html or <html and </html>
        lower = raw.lower()
        doc_start = lower.find("<!doctype html")
        if doc_start == -1:
            doc_start = lower.find("<html")

        doc_end = lower.rfind("</html>")
        if doc_start != -1 and doc_end != -1 and doc_end > doc_start:
            clean_code = raw[doc_start:doc_end + len("</html>")].strip()

    if not clean_code or len(clean_code) < 2500 or "<html" not in clean_code.lower() or "</html>" not in clean_code.lower():
        from generators.kinetic_engine import compose_kinetic_standalone_html

        palette = getattr(plan.design_brief, "palette", {}) or {}
        primary_col = palette.get("primary", "#D4AF37")
        secondary_col = palette.get("secondary", "#FF745C")

        clean_code = compose_kinetic_standalone_html(
            app_name=plan.app_name,
            tagline=plan.tagline,
            primary_color=primary_col,
            secondary_color=secondary_col,
        )

    sandbox.write_file("standalone_app.html", clean_code)

    # Autonomous Frontend Quality Judge & Self-Rebuild Reflex Loop (< 7.0 triggers automatic rebuild with Key 2)
    from engine.builder.evaluator import judge_and_rebuild_frontend

    judge_and_rebuild_frontend(plan=plan, sandbox=sandbox, provider=builder_provider)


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
uvicorn main:app --reload --port 8100
```

### 3. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
"""
    sandbox.write_file("README.md", readme)

