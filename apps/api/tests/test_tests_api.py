from fastapi.testclient import TestClient

from apps.api.main import app
from engine.compiler.pipeline import draft_workflow
from engine.compiler.schemas import ProductUnderstanding
from engine.tests.fixtures.fixture_provider import MockProvider

client = TestClient(app)


def test_api_generate_tests_endpoint() -> None:
    understanding = ProductUnderstanding(
        goal="Validate CSV and generate report",
        summary="A pipeline for monthly sales.",
        target_users=["Auditor"],
        inputs=[],
        outputs=[],
        business_rules=[],
        assumptions=[],
        clarifications=[],
    )
    workflow = draft_workflow(understanding, provider=MockProvider())

    res = client.post(
        "/api/tests/generate",
        json={"workflow": workflow.model_dump(mode="json"), "provider": "mock"},
    )
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) >= 5
    test_ids = [t["id"] for t in data]
    assert any("happy" in tid for tid in test_ids)


def test_api_run_tests_endpoint() -> None:
    understanding = ProductUnderstanding(
        goal="Validate CSV and generate report",
        summary="A pipeline for monthly sales.",
        target_users=["Auditor"],
        inputs=[],
        outputs=[],
        business_rules=[],
        assumptions=[],
        clarifications=[],
    )
    workflow = draft_workflow(understanding, provider=MockProvider())

    res = client.post(
        "/api/tests/run",
        json={"workflow": workflow.model_dump(mode="json"), "provider": "mock"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["workflow_id"] == workflow.id
    assert data["total_tests"] >= 5
    assert data["passed_tests"] > 0
    assert data["all_passed"] is True
    assert len(data["results"]) == data["total_tests"]


def test_api_fix_tests_endpoint() -> None:
    understanding = ProductUnderstanding(
        goal="Validate CSV and generate report",
        summary="A pipeline for monthly sales.",
        target_users=["Auditor"],
        inputs=[],
        outputs=[],
        business_rules=[],
        assumptions=[],
        clarifications=[],
    )
    workflow = draft_workflow(understanding, provider=MockProvider())

    # Generate tests
    gen_res = client.post(
        "/api/tests/generate",
        json={"workflow": workflow.model_dump(mode="json"), "provider": "mock"},
    )

    assert gen_res.status_code == 200
    tests = gen_res.json()

    # Call /fix
    fix_res = client.post(
        "/api/tests/fix",
        json={
            "workflow": workflow.model_dump(mode="json"),
            "tests": tests,
            "provider": "mock",
        },
    )
    assert fix_res.status_code == 200
    fix_data = fix_res.json()
    assert "repaired_workflow" in fix_data
    assert "updated_suite_result" in fix_data
    assert fix_data["updated_suite_result"]["all_passed"] is True
    assert len(fix_data["updated_suite_result"]["results"]) == len(tests)

