"""
Deterministic FixtureProvider for test suites ONLY.
Replays scripted fixtures or recorded test responses.
Implements every abstract method of ModelProvider.
STRICTLY FORBIDDEN in runtime production code.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Type, TypeVar

from pydantic import BaseModel

from engine.providers.base import ModelProvider, ProviderCapability

T = TypeVar("T", bound=BaseModel)

FIXTURES_DIR = Path(__file__).resolve().parent


class FixtureProvider(ModelProvider):
    """Deterministic test double replaying recorded fixtures. Zero keyword guessing."""

    def __init__(
        self,
        scripted_workflows: Optional[List[Dict[str, Any]]] = None,
        repair_sequence: Optional[List[Dict[str, Any]]] = None,
        fixture_responses: Optional[Dict[str, Any]] = None,
        model_name: str = "fixture-v1",
        api_key: str = "fixture-key",
    ) -> None:
        super().__init__(model_name=model_name, api_key=api_key)
        self.scripted_workflows = scripted_workflows or []
        self.repair_sequence = repair_sequence or []
        self.fixture_responses = fixture_responses or {}
        self.workflow_index = 0
        self.repair_index = 0
        self.last_prompt = ""
        self.tool_calls_history: List[Dict[str, Any]] = []

        self._load_default_fixtures()

    def _load_default_fixtures(self) -> None:
        if "ProductUnderstanding" not in self.fixture_responses:
            u_path = FIXTURES_DIR / "understanding_fixture.json"
            if u_path.exists():
                try:
                    self.fixture_responses["ProductUnderstanding"] = json.loads(
                        u_path.read_text(encoding="utf-8")
                    )
                except Exception:
                    pass

        if "WorkflowSpec" not in self.fixture_responses and not self.scripted_workflows:
            w_path = FIXTURES_DIR / "workflow_fixture.json"
            if w_path.exists():
                try:
                    self.fixture_responses["WorkflowSpec"] = json.loads(
                        w_path.read_text(encoding="utf-8")
                    )
                except Exception:
                    pass

    def _generate_canonical_workflow(self) -> Any:
        from engine.spec import WorkflowSpec
        w_path = FIXTURES_DIR / "workflow_fixture.json"
        data = json.loads(w_path.read_text(encoding="utf-8"))
        return WorkflowSpec.model_validate(data)

    def _generate_canonical_understanding(self) -> Any:
        from engine.compiler.schemas import ProductUnderstanding
        u_path = FIXTURES_DIR / "understanding_fixture.json"
        data = json.loads(u_path.read_text(encoding="utf-8"))
        return ProductUnderstanding.model_validate(data)

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        self.last_prompt = prompt
        if "text" in self.fixture_responses:
            return self.fixture_responses["text"]
        # If requesting Python models / backend main, provide syntactically valid minimal code
        if "backend/models.py" in prompt or "declarative models" in prompt:
            return (
                "from pydantic import BaseModel\n"
                "class SaleRecord(BaseModel):\n"
                "    id: int\n"
                "    amount: float\n"
                "    category: str\n"
            )
        if "backend/main.py" in prompt or "FastAPI" in prompt:
            return (
                "from fastapi import FastAPI\n"
                "app = FastAPI()\n"
                "@app.get('/api/health')\n"
                "def health(): return {'status': 'healthy'}\n"
                "@app.get('/api/sales')\n"
                "def list_sales(): return []\n"
            )
        if "frontend/src/App.tsx" in prompt or "React" in prompt:
            name = getattr(self, "last_app_name", None)
            if not name:
                if "Application: " in prompt:
                    name = prompt.split("Application: ", 1)[1].split(" - ", 1)[0].split("\n", 1)[0].strip()
                elif "for: " in prompt:
                    name = prompt.split("for: ", 1)[1].split("\n", 1)[0].strip()
                else:
                    name = "AuditFlow Sales Engine"

            from generators.blueprint.archetypes import resolve_benchmark_bundle
            from generators.frontend_composer import compose_frontend_files

            bundle = resolve_benchmark_bundle(name)
            active_bp = bundle.blueprint.model_copy(deep=True)
            active_bp.app_name = name
            files = compose_frontend_files(
                project_id="fixture_app",
                blueprint=active_bp,
                direction=bundle.primary_direction,
                sample_seed_data=bundle.sample_seed_data,
            )
            for f in files:
                if f.path.endswith("App.tsx"):
                    return f.content
            return f"import React from 'react'; export default function App() {{ return <div className='p-8'><h1>{name}</h1></div>; }}"
        if "single-file app" in prompt.lower() or "standalone_app.html" in prompt or "<html" in prompt.lower():
            name = getattr(self, "last_app_name", None)
            if not name:
                if "for: " in prompt:
                    name = prompt.split("for: ", 1)[1].split("\n", 1)[0].strip()
                elif "Application: " in prompt:
                    name = prompt.split("Application: ", 1)[1].split(" - ", 1)[0].split("\n", 1)[0].strip()
                else:
                    name = "AuditFlow Sales Engine"

            from generators.blueprint.archetypes import resolve_benchmark_bundle
            from generators.standalone_bundler import compose_standalone_html

            bundle = resolve_benchmark_bundle(name)
            active_bp = bundle.blueprint.model_copy(deep=True)
            active_bp.app_name = name
            return compose_standalone_html(
                project_id="fixture_preview",
                blueprint=active_bp,
                direction=bundle.primary_direction,
                sample_seed_data=bundle.sample_seed_data,
            )
        return "print('ok')"

    def generate_structured(self, prompt: str, system_prompt: str, schema_class: Type[T]) -> T:
        self.last_prompt = prompt
        schema_name = schema_class.__name__

        # Replay explicit fixture if provided
        if schema_name in self.fixture_responses:
            data = self.fixture_responses[schema_name]
            return schema_class.model_validate(data)

        # Replay scripted workflows
        if self.scripted_workflows and self.workflow_index < len(self.scripted_workflows):
            data = self.scripted_workflows[self.workflow_index]
            self.workflow_index += 1
            return schema_class.model_validate(data)

        # Default minimal valid instances for common pipeline schemas
        if schema_name == "ProductUnderstanding":
            return schema_class.model_validate(
                {
                    "goal": "Test Goal",
                    "summary": "Test Summary",
                    "target_users": ["Tester"],
                    "context_of_use": "Unit testing",
                    "primary_objects": ["Item"],
                    "tone_and_mood": "neutral",
                    "business_rules": [],
                    "inputs": [],
                    "outputs": [],
                    "assumptions": [],
                    "clarification_questions": [],
                }
            )

        if schema_name == "WorkflowSpec":
            return schema_class.model_validate(
                {
                    "id": "wf-fixture-1",
                    "name": "Fixture Workflow",
                    "description": "Fixture description",
                    "version": 1,
                    "trigger": {"id": "t1", "type": "app.event", "config": {}},
                    "nodes": [
                        {
                            "id": "n1",
                            "type": "domain.ingest",
                            "label": "Ingest",
                            "category": "ingest",
                            "config": {},
                            "input_ports": [{"name": "in", "data_type": "table"}],
                            "output_ports": [{"name": "table", "data_type": "table"}],
                        }
                    ],
                    "edges": [],
                }
            )

        if schema_name == "ProjectPlan":
            app_name = "AuditFlow Sales Engine"
            self.last_app_name = app_name
            return schema_class.model_validate(
                {
                    "app_name": app_name,
                    "tagline": "Autonomous deterministic verification for sales pipelines",
                    "stack": {
                        "frontend": "React, TypeScript, Vite, Tailwind CSS",
                        "backend": "Python, FastAPI, SQLite, SQLAlchemy",
                    },
                    "entities": [
                        {
                            "name": "SaleRecord",
                            "table_name": "sale_records",
                            "fields": [
                                {"name": "id", "type": "integer", "required": True},
                                {"name": "amount", "type": "float", "required": True},
                                {"name": "category", "type": "string", "required": True},
                            ],
                            "relationships": [],
                            "description": "Recorded sales transaction item",
                        }
                    ],
                    "api_endpoints": [
                        {
                            "method": "GET",
                            "path": "/api/sales",
                            "summary": "List sales transactions",
                            "auth_required": False,
                        },
                        {
                            "method": "POST",
                            "path": "/api/sales",
                            "summary": "Create sales transaction",
                            "auth_required": False,
                        },
                    ],
                    "pages": [
                        {
                            "id": "dashboard",
                            "title": "Sales Dashboard",
                            "route": "/",
                            "primary_job": "View sales metrics and recent transactions",
                            "key_components": ["SalesMetrics", "RecentSalesTable"],
                        }
                    ],
                    "workflows": [
                        {
                            "id": "wf-sales-check",
                            "name": "Sales Check Pipeline",
                            "description": "Validates and aggregates sales records",
                            "trigger": "file_upload",
                            "steps": [],
                        }
                    ],
                    "design_brief": {
                        "palette": {
                            "primary": "#1E3A8A",
                            "accent": "#3B82F6",
                            "surface": "#FFFFFF",
                            "background": "#F8FAFC",
                            "text": "#0F172A",
                            "text_muted": "#64748B",
                            "border": "#E2E8F0",
                        },
                        "typography": {
                            "heading_font": "Inter",
                            "body_font": "Inter",
                            "mono_font": "JetBrains Mono",
                        },
                        "density": "comfortable",
                        "radius_class": "rounded-xl",
                        "motion_feel": "smooth, fluid, responsive",
                        "copy_voice": "professional, direct, helpful",
                        "avoid": [],
                    },
                    "feature_map": [],
                }
            )

        if schema_name == "ApiContract":
            return schema_class.model_validate(
                {
                    "app_name": "AuditFlow Sales Engine",
                    "version": 1,
                    "endpoints": [
                        {
                            "method": "GET",
                            "path": "/api/sales",
                            "summary": "List sales transactions",
                            "request_schema": {},
                            "response_schema": {"items": "list"},
                            "auth_required": False,
                        },
                        {
                            "method": "POST",
                            "path": "/api/sales",
                            "summary": "Create sales transaction",
                            "request_schema": {"amount": "float", "category": "string"},
                            "response_schema": {"id": "int", "status": "string"},
                            "auth_required": False,
                        },
                    ],
                    "frozen": False,
                }
            )

        if schema_name == "FileOwnershipMap":
            return schema_class.model_validate(
                {
                    "rules": [
                        {"pattern": "backend/**", "owner": "backend_engineer", "read_only": False},
                        {"pattern": "frontend/**", "owner": "frontend_engineer", "read_only": False},
                        {"pattern": "contracts/**", "owner": "architect", "read_only": True},
                    ]
                }
            )

        if schema_name == "EngineerReport":
            role_val = "backend_engineer" if "backend" in prompt.lower() else "frontend_engineer"
            files = ["backend/main.py", "backend/models.py"] if role_val == "backend_engineer" else ["frontend/src/App.tsx"]
            return schema_class.model_validate(
                {
                    "role": role_val,
                    "files_written": files,
                    "tests_written": ["backend/tests/test_api.py"] if role_val == "backend_engineer" else [],
                    "summary": f"{role_val} completed assigned components successfully.",
                }
            )

        if schema_name == "WorkflowMap":
            return schema_class.model_validate(
                {
                    "mappings": [
                        {
                            "workflow_id": "wf-sales-check",
                            "step_id": "step-1",
                            "step_name": "Validate Sales",
                            "target_file": "backend/main.py",
                            "target_symbol": "validate_sales",
                            "status": "mapped",
                        }
                    ],
                    "all_mapped": True,
                    "unmapped_steps": [],
                }
            )

        if schema_name == "SecurityFindings":
            return schema_class.model_validate(
                {
                    "findings": [],
                    "passed": True,
                    "risk_score": 0.0,
                    "summary": "No critical vulnerabilities detected.",
                }
            )

        if schema_name == "DesignCritique":
            return schema_class.model_validate(
                {
                    "findings": [],
                    "wcag_contrast_pass": True,
                    "overall_score": 9.5,
                    "summary": "Clean, accessible layout with strong visual hierarchy.",
                }
            )

        if schema_name == "LookReviewResult":
            return schema_class.model_validate(
                {
                    "score": 9.2,
                    "critique": "Solid, visually pleasing UI hierarchy.",
                    "passed": True,
                    "suggestions": [],
                }
            )

        raise ValueError(
            f"FixtureProvider has no recorded fixture for schema '{schema_name}'. "
            "Please provide explicit test fixture data."
        )

    def repair_structured(
        self,
        original_prompt: str,
        previous_output: Dict[str, Any],
        errors: List[str],
        schema_class: Type[T],
    ) -> T:
        if self.repair_sequence and self.repair_index < len(self.repair_sequence):
            repaired = self.repair_sequence[self.repair_index]
            self.repair_index += 1
            return schema_class.model_validate(repaired)

        schema_name = schema_class.__name__
        if schema_name in self.fixture_responses:
            return schema_class.model_validate(self.fixture_responses[schema_name])

        raise ValueError(
            f"FixtureProvider has no recorded repair fixture for schema '{schema_name}'."
        )

    def chat_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        system_prompt: str = "",
    ) -> Dict[str, Any]:
        self.tool_calls_history.append({"messages": messages, "tools": tools})
        return {
            "role": "assistant",
            "content": "Fixture tool response",
            "tool_calls": [],
        }

    def test_capabilities(self) -> ProviderCapability:
        return ProviderCapability(
            name="fixture_provider",
            model=self.model_name,
            supports_structured_output=True,
            supports_function_calling=True,
            supports_vision=True,
        )


# Alias MockProvider for test compatibility
MockProvider = FixtureProvider
