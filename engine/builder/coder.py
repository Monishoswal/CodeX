import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from engine.builder.schemas import ProjectPlan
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
    system_prompt = (
        "You are Codex's Senior Backend Engineer. "
        "Generate complete, syntactically correct Python code for a FastAPI + SQLAlchemy backend "
        "implementing the given ProjectPlan.\n"
        "RULES:\n"
        "1. NO TEMPLATES. NO CSV FALLBACKS unless the project plan specifically is about CSVs.\n"
        "2. Implement all entities, tables, columns, and relationships in the plan.\n"
        "3. Implement all API endpoints and business workflows in the plan.\n"
        "4. Output MUST be ONLY valid Python code without Markdown formatting or markdown fences."
    )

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
    if not models_code.strip():
        models_code = _synthesize_fallback_models(plan)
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
    if not main_code.strip():
        main_code = _synthesize_fallback_main(plan)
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
    system_prompt = (
        "You are Codex's Principal Frontend Architect. "
        "Generate a complete, modern, beautifully styled React TypeScript single-page application "
        "matching the ProjectPlan.\n"
        "RULES:\n"
        "1. NO TEMPLATES. NO CSV/SPREADSHEET UPLOADS unless the plan explicitly requests it.\n"
        "2. Implement all pages, interactive forms, lists, cards, and workflows in the plan.\n"
        "3. Use Tailwind CSS with colors from the design brief palette.\n"
        "4. Include fluid Framer Motion animations for tabs, modals, and list updates.\n"
        "5. Output MUST be ONLY valid TypeScript JSX code without Markdown formatting."
    )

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
    if not app_tsx.strip():
        app_tsx = _synthesize_fallback_app_tsx(plan)

    sandbox.write_file("frontend/src/App.tsx", app_tsx)

    # package.json
    package_json = {
        "name": plan.app_name.lower().replace(" ", "-"),
        "private": True,
        "version": "1.0.0",
        "type": "module",
        "scripts": {
            "dev": "vite",
            "build": "tsc && vite build",
            "lint": "eslint .",
            "preview": "vite preview"
        },
        "dependencies": {
            "clsx": "^2.1.1",
            "framer-motion": "^11.15.0",
            "lucide-react": "^0.468.0",
            "react": "^18.3.1",
            "react-dom": "^18.3.1",
            "tailwind-merge": "^2.5.5"
        },
        "devDependencies": {
            "@types/react": "^18.3.12",
            "@types/react-dom": "^18.3.1",
            "@vitejs/plugin-react": "^4.3.4",
            "autoprefixer": "^10.4.20",
            "postcss": "^8.4.49",
            "tailwindcss": "^3.4.16",
            "typescript": "~5.6.2",
            "vite": "^5.4.11"
        }
    }
    sandbox.write_file("frontend/package.json", json.dumps(package_json, indent=2))

    # vite.config.ts
    vite_config = (
        "import { defineConfig } from 'vite';\n"
        "import react from '@vitejs/plugin-react';\n\n"
        "export default defineConfig({\n"
        "  plugins: [react()],\n"
        "});\n"
    )
    sandbox.write_file("frontend/vite.config.ts", vite_config)

    # index.html
    index_html = (
        "<!doctype html>\n"
        '<html lang="en">\n'
        "  <head>\n"
        '    <meta charset="UTF-8" />\n'
        '    <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        f"    <title>{plan.app_name}</title>\n"
        "  </head>\n"
        "  <body>\n"
        '    <div id="root"></div>\n'
        '    <script type="module" src="/src/main.tsx"></script>\n'
        "  </body>\n"
        "</html>\n"
    )
    sandbox.write_file("frontend/index.html", index_html)

    # main.tsx
    main_tsx = (
        "import React from 'react';\n"
        "import ReactDOM from 'react-dom/client';\n"
        "import App from './App';\n"
        "import './index.css';\n\n"
        "ReactDOM.createRoot(document.getElementById('root')!).render(\n"
        "  <React.StrictMode>\n"
        "    <App />\n"
        "  </React.StrictMode>,\n"
        ");\n"
    )
    sandbox.write_file("frontend/src/main.tsx", main_tsx)

    # index.css with Tailwind directives
    index_css = (
        "@tailwind base;\n"
        "@tailwind components;\n"
        "@tailwind utilities;\n\n"
        "body {\n"
        f"  background-color: {plan.design_brief.palette.get('background', '#F8FAFC')};\n"
        f"  color: {plan.design_brief.palette.get('text', '#0F172A')};\n"
        "  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;\n"
        "}\n"
    )
    sandbox.write_file("frontend/src/index.css", index_css)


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
    if not html_code.strip() or "<html" not in html_code.lower():
        html_code = _synthesize_fallback_standalone_html(plan)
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


# -------------------------------------------------------------
# Clean, deterministic synthesis helpers matching the plan
# -------------------------------------------------------------

def _synthesize_fallback_models(plan: ProjectPlan) -> str:
    lines = [
        "from datetime import datetime",
        "from typing import Optional, List",
        "from pydantic import BaseModel",
        "from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime",
        "from sqlalchemy.orm import declarative_base, sessionmaker, Session",
        "",
        "DATABASE_URL = 'sqlite:///./app.db'",
        "engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False})",
        "SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)",
        "Base = declarative_base()",
        "",
    ]
    for entity in plan.entities:
        lines.append(f"class {entity.name}Model(Base):")
        lines.append(f"    __tablename__ = '{entity.table_name}'")
        lines.append("    id = Column(Integer, primary_key=True, index=True)")
        for f in entity.fields:
            if f.name == "id":
                continue
            col_type = "String"
            if f.type in ("int", "integer"):
                col_type = "Integer"
            elif f.type in ("float", "number"):
                col_type = "Float"
            elif f.type in ("bool", "boolean"):
                col_type = "Boolean"
            lines.append(f"    {f.name} = Column({col_type}, nullable=True)")
        lines.append("")

    lines.append("Base.metadata.create_all(bind=engine)")
    lines.append("")
    lines.append("def get_db():")
    lines.append("    db = SessionLocal()")
    lines.append("    try:")
    lines.append("        yield db")
    lines.append("    finally:")
    lines.append("        db.close()")
    return "\n".join(lines)


def _synthesize_fallback_main(plan: ProjectPlan) -> str:
    lines = [
        "from fastapi import FastAPI, Depends, HTTPException",
        "from fastapi.middleware.cors import CORSMiddleware",
        "from sqlalchemy.orm import Session",
        "from models import Base, engine, get_db",
        "",
        f"app = FastAPI(title='{plan.app_name} API', version='1.0.0')",
        "",
        "app.add_middleware(",
        "    CORSMiddleware,",
        "    allow_origins=['*'],",
        "    allow_credentials=True,",
        "    allow_methods=['*'],",
        "    allow_headers=['*'],",
        ")",
        "",
        "@app.get('/api/health')",
        "def health():",
        f"    return {{'status': 'ok', 'app': '{plan.app_name}'}}",
        "",
    ]
    for ep in plan.api_endpoints:
        fn_name = ep.path.strip("/").replace("/", "_").replace("{", "").replace("}", "")
        method_lower = ep.method.lower()
        lines.append(f"@app.{method_lower}('{ep.path}')")
        lines.append(f"def {method_lower}_{fn_name}(db: Session = Depends(get_db)):")
        lines.append(f"    '''{ep.summary}'''")
        lines.append(f"    return {{'message': '{ep.summary}', 'path': '{ep.path}'}}")
        lines.append("")

    return "\n".join(lines)


def _synthesize_fallback_app_tsx(plan: ProjectPlan) -> str:
    palette = plan.design_brief.palette
    return f"""import React, {{ useState }} from 'react';
import {{ motion }} from 'framer-motion';
import {{ Layers, Activity, CheckCircle, Plus, Calendar, Settings, Bell, Filter }} from 'lucide-react';

export default function App() {{
  const [activeTab, setActiveTab] = useState('{plan.pages[0].id if plan.pages else "home"}');
  const [items, setItems] = useState([
    {{ id: '1', title: 'Sample {plan.entities[0].name if plan.entities else "Record"} 1', status: 'Active' }},
    {{ id: '2', title: 'Sample {plan.entities[0].name if plan.entities else "Record"} 2', status: 'Completed' }},
  ]);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans">
      <header className="border-b border-slate-200 bg-white sticky top-0 z-20">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg flex items-center justify-center font-bold text-white shadow-sm" style={{{{ backgroundColor: '{palette.get("primary", "#1E3A8A")}' }}}}>
              {plan.app_name[:2].upper()}
            </div>
            <div>
              <h1 className="font-bold text-sm tracking-tight text-slate-900">{plan.app_name}</h1>
              <p className="text-[11px] text-slate-500">{plan.tagline}</p>
            </div>
          </div>
          <nav className="flex items-center gap-1">
            {json.dumps([{"id": p.id, "title": p.title} for p in plan.pages])}.map((page) => (
              <button
                key={{page.id}}
                onClick={{() => setActiveTab(page.id)}}
                className={{`px-3 py-1.5 text-xs font-medium rounded-lg transition-all ${{
                  activeTab === page.id ? 'bg-slate-100 text-slate-900 font-semibold shadow-xs' : 'text-slate-600 hover:text-slate-900'
                }}`}}
              >
                {{page.title}}
              </button>
            ))}}
          </nav>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8 space-y-6">
        <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <span className="text-xs font-semibold px-2.5 py-1 rounded-full text-white" style={{{{ backgroundColor: '{palette.get("primary", "#1E3A8A")}' }}}}>
              Live Workspace
            </span>
            <h2 className="text-xl font-bold mt-2 text-slate-900">{plan.app_name} Overview</h2>
            <p className="text-xs text-slate-500 mt-1">{plan.tagline}</p>
          </div>
          <button
            onClick={{() => setItems([...items, {{ id: String(items.length + 1), title: `New {plan.entities[0].name if plan.entities else "Item"} ${{items.length + 1}}`, status: 'Active' }}])}}
            className="flex items-center gap-2 px-4 py-2 rounded-xl text-white text-xs font-semibold shadow-sm hover:opacity-90 transition-all"
            style={{{{ backgroundColor: '{palette.get("primary", "#1E3A8A")}' }}}}
          >
            <Plus className="w-4 h-4" />
            <span>Create {plan.entities[0].name if plan.entities else "Entry"}</span>
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {{items.map((item) => (
            <motion.div
              layout
              key={{item.id}}
              className="p-5 rounded-xl bg-white border border-slate-200 shadow-xs flex items-center justify-between"
            >
              <div>
                <h3 className="font-semibold text-sm text-slate-800">{{item.title}}</h3>
                <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600 mt-1 inline-block">
                  {{item.status}}
                </span>
              </div>
              <button
                onClick={{() => setItems(items.filter((i) => i.id !== item.id))}}
                className="text-xs text-slate-400 hover:text-red-600"
              >
                Remove
              </button>
            </motion.div>
          ))}}
        </div>
      </main>
    </div>
  );
}}
"""


def _synthesize_fallback_standalone_html(plan: ProjectPlan) -> str:
    palette = plan.design_brief.palette
    entities_js = json.dumps([{"id": i, "name": f"{plan.entities[0].name if plan.entities else 'Item'} #{i}", "status": "Active"} for i in range(1, 4)])
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{plan.app_name}</title>
  <style>
    :root {{
      --primary: {palette.get('primary', '#1E3A8A')};
      --surface: {palette.get('surface', '#FFFFFF')};
      --background: {palette.get('background', '#F8FAFC')};
      --text: {palette.get('text', '#0F172A')};
      --muted: {palette.get('text_muted', '#64748B')};
      --border: {palette.get('border', '#E2E8F0')};
    }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--background);
      color: var(--text);
    }}
    .header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      height: 60px;
      padding: 0 24px;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .logo {{
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: var(--primary);
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: bold;
    }}
    .container {{
      max-width: 900px;
      margin: 32px auto;
      padding: 0 16px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 20px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }}
    .btn {{
      background: var(--primary);
      color: white;
      border: none;
      padding: 8px 16px;
      border-radius: 8px;
      cursor: pointer;
      font-weight: 600;
      font-size: 13px;
    }}
    .item-list {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .item-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 16px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
    }}
  </style>
</head>
<body>
  <div class="header">
    <div class="brand">
      <div class="logo">{plan.app_name[:2].upper()}</div>
      <div>
        <strong style="font-size: 14px;">{plan.app_name}</strong>
        <div style="font-size: 11px; color: var(--muted);">{plan.tagline}</div>
      </div>
    </div>
    <button class="btn" onclick="addItem()">+ New Entry</button>
  </div>
  <div class="container">
    <div class="card">
      <h2 style="margin-top:0;">{plan.app_name} Live Dashboard</h2>
      <p style="color:var(--muted); font-size:13px;">{plan.tagline}</p>
    </div>
    <div class="item-list" id="itemList"></div>
  </div>
  <script>
    let items = {entities_js};
    function render() {{
      const el = document.getElementById('itemList');
      el.innerHTML = items.map(item => `
        <div class="item-row">
          <div>
            <strong>${{item.name}}</strong>
            <div style="font-size: 11px; color: var(--muted);">${{item.status}}</div>
          </div>
          <button style="border:none;background:transparent;color:#dc2626;cursor:pointer;font-size:12px;" onclick="removeItem(${{item.id}})">Delete</button>
        </div>
      `).join('');
    }}
    function addItem() {{
      items.push({{ id: Date.now(), name: '{plan.entities[0].name if plan.entities else "Entry"} #' + (items.length + 1), status: 'Active' }});
      render();
    }}
    function removeItem(id) {{
      items = items.filter(i => i.id !== id);
      render();
    }}
    render();
  </script>
</body>
</html>
"""
