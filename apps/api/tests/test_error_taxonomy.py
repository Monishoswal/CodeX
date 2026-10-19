import pytest

from engine.builder.coder import _generate_backend_code
from engine.builder.errors import (
    EmptyResponseError,
    OutputSyntaxError,
)
from engine.builder.schemas import (
    DataEntity,
    DesignBrief,
    PageSpec,
    ProjectPlan,
    WorkflowDefinition,
)
from engine.providers.base import ModelProvider
from engine.sandbox.runner import ProjectSandbox


class EmptyProvider(ModelProvider):
    def __init__(self):
        super().__init__(model_name="test-empty", api_key="dummy")

    def generate_structured(self, prompt: str, system_prompt: str, schema_class):
        raise EmptyResponseError("No choices returned from API.")

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        return ""

    def chat_with_tools(self, messages, tools, system_prompt: str = ""):
        return {}

    def repair_structured(self, bad_json: str, schema_class, errors: list):
        raise EmptyResponseError("Cannot repair")

    def test_capabilities(self):
        return {}


class SyntaxErrorProvider(ModelProvider):
    def __init__(self):
        super().__init__(model_name="test-syntax", api_key="dummy")

    def generate_structured(self, prompt: str, system_prompt: str, schema_class):
        raise EmptyResponseError("Empty")

    def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        return "def broken_code(:\n    pass"

    def chat_with_tools(self, messages, tools, system_prompt: str = ""):
        return {}

    def repair_structured(self, bad_json: str, schema_class, errors: list):
        raise EmptyResponseError("Cannot repair")

    def test_capabilities(self):
        return {}


def _sample_plan():
    return ProjectPlan(
        app_name="Taxonomy Test App",
        tagline="Testing typed errors without fallbacks",
        entities=[DataEntity(name="Item", table_name="items", description="Test item", fields=[])],
        pages=[PageSpec(id="home", title="Home", route="/", primary_job="dashboard", key_components=[])],
        workflows=[WorkflowDefinition(id="wf1", name="Add", description="Add item", trigger="button", steps=[])],
        design_brief=DesignBrief(),
    )


def test_empty_response_raises_typed_error(tmp_path):
    sandbox = ProjectSandbox(str(tmp_path / "sandbox_empty"))
    provider = EmptyProvider()
    plan = _sample_plan()

    with pytest.raises(EmptyResponseError) as exc_info:
        _generate_backend_code(plan, sandbox, provider)

    assert "empty response" in str(exc_info.value).lower()


def test_syntax_error_raises_typed_error(tmp_path):
    sandbox = ProjectSandbox(str(tmp_path / "sandbox_syntax"))
    provider = SyntaxErrorProvider()
    plan = _sample_plan()

    with pytest.raises(OutputSyntaxError) as exc_info:
        _generate_backend_code(plan, sandbox, provider)

    assert "invalid python syntax" in str(exc_info.value).lower()

