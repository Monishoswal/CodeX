import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from engine.builder.coder import build_software_files
from engine.builder.orchestrator import run_autonomous_build
from engine.builder.planner import generate_plan, generate_understanding
from engine.builder.repairer import run_repair_loop
from engine.builder.reporter import generate_build_report
from engine.builder.schemas import (
    DataEntity,
    DesignBrief,
    EntityField,
    FeatureMapItem,
    PageSpec,
    ProductUnderstanding,
    ProjectPlan,
    UnderstandingItem,
    VerificationResult,
    WorkflowDefinition,
    WorkflowStep,
)
from engine.builder.verifier import verify_build
from engine.providers.base import ModelProvider, ProviderCapability
from engine.sandbox.workspace import ProjectSandbox


class DummyHabitProvider(ModelProvider):
    def __init__(self):
        super().__init__(model_name="test-model", api_key="dummy-key")

    def generate_structured(self, prompt: str, system_prompt: str, schema_class):
        if schema_class == ProductUnderstanding:
            return ProductUnderstanding(
                goal="Help users build daily habits and maintain streaks",
                summary="A personal habit tracking and streak maintenance application",
                target_users=["Individuals building positive routines"],
                context_of_use="Daily mobile and desktop check-ins",
                primary_objects=["Habit", "CheckIn", "StreakRecord"],
                business_rules=[
                    UnderstandingItem(title="Streak Increment", description="Completing a habit on consecutive days increases streak count by 1")
                ],
                inputs=[UnderstandingItem(title="Habit Creation", description="Habit name, frequency, target")],
                outputs=[UnderstandingItem(title="Streak Calendar", description="Monthly visual heatmap of check-ins")],
            )
        elif schema_class == ProjectPlan:
            return ProjectPlan(
                app_name="HabitPulse",
                tagline="Build consistent habits with daily momentum",
                entities=[
                    DataEntity(
                        name="Habit",
                        table_name="habits",
                        fields=[
                            EntityField(name="id", type="integer"),
                            EntityField(name="title", type="string"),
                            EntityField(name="frequency", type="string"),
                        ],
                        description="User-defined daily habit goals",
                    ),
                    DataEntity(
                        name="CheckIn",
                        table_name="check_ins",
                        fields=[
                            EntityField(name="id", type="integer"),
                            EntityField(name="habit_id", type="integer"),
                            EntityField(name="completed_at", type="datetime"),
                        ],
                        description="Daily record of habit execution",
                    ),
                ],
                api_endpoints=[],
                pages=[
                    PageSpec(id="today", title="Today's Habits", route="/today", primary_job="Log daily check-ins"),
                    PageSpec(id="streaks", title="Streaks & Insights", route="/streaks", primary_job="View habit streaks"),
                ],
                workflows=[
                    WorkflowDefinition(
                        id="wf-checkin",
                        name="Habit Check-In Workflow",
                        description="Records completion and calculates current streak",
                        trigger="user_check_in",
                        steps=[
                            WorkflowStep(step_id="s1", label="Record Check-In", action="create_record"),
                            WorkflowStep(step_id="s2", label="Update Streak", action="compute_streak"),
                        ],
                    )
                ],
                design_brief=DesignBrief(
                    palette={
                        "primary": "#059669",
                        "accent": "#10B981",
                        "surface": "#FFFFFF",
                        "background": "#F0FDF4",
                        "text": "#064E3B",
                        "border": "#A7F3D0",
                    }
                ),
                feature_map=[
                    FeatureMapItem(
                        feature_id="streak_tracking",
                        feature_name="Streak Tracking",
                        acceptance_criteria=["Daily check-in increments streak counter"],
                    )
                ],
            )
        raise ValueError(f"Unknown schema: {schema_class}")

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        # Return valid python / html / tsx matching prompt
        if "backend/models.py" in prompt or "SQLAlchemy" in prompt:
            return (
                "from sqlalchemy import Column, Integer, String, create_engine\n"
                "from sqlalchemy.orm import declarative_base, sessionmaker\n\n"
                "Base = declarative_base()\n"
                "class HabitModel(Base):\n"
                "    __tablename__ = 'habits'\n"
                "    id = Column(Integer, primary_key=True)\n"
                "    title = Column(String)\n\n"
                "class CheckInModel(Base):\n"
                "    __tablename__ = 'check_ins'\n"
                "    id = Column(Integer, primary_key=True)\n"
                "    habit_id = Column(Integer)\n\n"
                "engine = create_engine('sqlite:///./habits.db')\n"
                "SessionLocal = sessionmaker(bind=engine)\n"
                "Base.metadata.create_all(bind=engine)\n"
                "def get_db():\n"
                "    db = SessionLocal()\n"
                "    try:\n"
                "        yield db\n"
                "    finally:\n"
                "        db.close()\n"
            )
        elif "backend/main.py" in prompt or "FastAPI" in prompt:
            return (
                "from fastapi import FastAPI, Depends\n"
                "from models import Base, engine, get_db\n\n"
                "app = FastAPI(title='HabitPulse API')\n\n"
                "@app.get('/api/health')\n"
                "def health():\n"
                "    return {'status': 'ok', 'app': 'HabitPulse'}\n\n"
                "@app.post('/api/habits/check-in')\n"
                "def check_in():\n"
                "    return {'status': 'checked_in', 'streak': 5}\n"
            )
        elif "App.tsx" in prompt or "React" in prompt:
            return (
                "import React from 'react';\n"
                "export default function App() {\n"
                "  return <div>HabitPulse Daily Streaks</div>;\n"
                "}\n"
            )
        elif "<!DOCTYPE html>" in prompt or "standalone" in prompt:
            return (
                "<!doctype html><html><head><title>HabitPulse</title></head><body><h1>HabitPulse Streaks</h1></body></html>"
            )
        return ""

    def chat_with_tools(self, messages, tools, system_prompt=""):
        return {"role": "assistant", "content": "Done"}

    def repair_structured(self, original_prompt, previous_output, errors, schema_class):
        return self.generate_structured(original_prompt, "", schema_class)

    def test_capabilities(self):
        return ProviderCapability(name="dummy", model="test-model")


def test_stage_1_understanding_is_domain_tailored():
    provider = DummyHabitProvider()
    understanding = generate_understanding(
        prompt="Build a habit tracker that keeps track of daily streaks",
        provider=provider,
    )
    assert "habit" in understanding.goal.lower()
    assert "Habit" in understanding.primary_objects
    assert "StreakRecord" in understanding.primary_objects
    assert "csv" not in understanding.summary.lower()


def test_stage_2_plan_contains_no_templates():
    provider = DummyHabitProvider()
    understanding = generate_understanding("Build a habit tracker", provider=provider)
    plan = generate_plan(understanding, selected_features=["Streak Tracking"], provider=provider)

    assert plan.app_name == "HabitPulse"
    entity_names = [e.name for e in plan.entities]
    assert "Habit" in entity_names
    assert "CheckIn" in entity_names
    assert "SalesRecord" not in entity_names
    assert "AuditRow" not in entity_names
    assert len(plan.workflows) > 0
    assert "check-in" in plan.workflows[0].name.lower()
    assert plan.feature_map[0].feature_id == "streak_tracking"


def test_stage_3_and_4_build_and_verify(tmp_path: Path):
    provider = DummyHabitProvider()
    sandbox = ProjectSandbox("habit-test", base_dir=tmp_path)
    understanding = generate_understanding("Build a habit tracker", provider=provider)
    plan = generate_plan(understanding, selected_features=["Streak Tracking"], provider=provider)

    files = build_software_files(plan=plan, sandbox=sandbox, provider=provider)
    assert "backend/main.py" in files
    assert "backend/models.py" in files
    assert "frontend/src/App.tsx" in files
    assert "standalone_app.html" in files
    assert "README.md" in files

    # Verify build
    verification = verify_build(plan=plan, sandbox=sandbox)
    assert verification.all_passed is True
    assert len(verification.missing_files) == 0
    assert len(verification.typecheck_errors) == 0
    assert len(verification.feature_contract_violations) == 0


def test_stage_7_build_report(tmp_path: Path):
    provider = DummyHabitProvider()
    sandbox = ProjectSandbox("habit-test-report", base_dir=tmp_path)
    understanding = generate_understanding("Build a habit tracker", provider=provider)
    plan = generate_plan(understanding, selected_features=["Streak Tracking"], provider=provider)
    build_software_files(plan=plan, sandbox=sandbox, provider=provider)
    verification = verify_build(plan=plan, sandbox=sandbox)

    report = generate_build_report(plan, sandbox, verification)
    assert report.app_name == "HabitPulse"
    assert report.build_passed is True
    assert len(report.files_created) >= 5
    assert "streak_tracking" in report.features_verified
