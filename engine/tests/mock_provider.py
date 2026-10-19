"""
MockProvider for test suites ONLY.
Replays scripted fixtures or recorded test responses from engine/tests/fixtures/.
STRICTLY FORBIDDEN in runtime production code.
"""

import json
from pathlib import Path
from typing import Any, Optional, Type, TypeVar
from pydantic import BaseModel

from engine.compiler.providers import ModelProvider

T = TypeVar("T", bound=BaseModel)

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


class MockProvider(ModelProvider):
    """Test double replaying recorded fixture responses. Zero keyword guessing."""

    def __init__(
        self,
        scripted_workflows: Optional[list[dict[str, Any]]] = None,
        repair_sequence: Optional[list[dict[str, Any]]] = None,
        fixture_responses: Optional[dict[str, Any]] = None,
    ) -> None:
        self.scripted_workflows = scripted_workflows or []
        self.repair_sequence = repair_sequence or []
        self.fixture_responses = fixture_responses or {}
        self.workflow_index = 0
        self.repair_index = 0
        self.last_prompt = ""
        self.telemetry_log: list[dict[str, Any]] = []

        # Load standard recorded fixtures if not overridden
        self._load_default_fixtures()

    def _load_default_fixtures(self) -> None:
        if "ProductUnderstanding" not in self.fixture_responses:
            u_path = FIXTURES_DIR / "understanding_fixture.json"
            if u_path.exists():
                try:
                    self.fixture_responses["ProductUnderstanding"] = json.loads(u_path.read_text(encoding="utf-8"))
                except Exception:
                    pass

        if "WorkflowSpec" not in self.fixture_responses and not self.scripted_workflows:
            w_path = FIXTURES_DIR / "workflow_fixture.json"
            if w_path.exists():
                try:
                    self.fixture_responses["WorkflowSpec"] = json.loads(w_path.read_text(encoding="utf-8"))
                except Exception:
                    pass

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        return self.fixture_responses.get("text", "")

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

        raise ValueError(
            f"MockProvider has no recorded fixture for schema '{schema_name}'. "
            "Please provide explicit test fixture data."
        )

    def repair_structured(
        self,
        original_prompt: str,
        previous_output: dict[str, Any],
        errors: list[str],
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
            f"MockProvider has no recorded repair fixture for schema '{schema_name}'."
        )
