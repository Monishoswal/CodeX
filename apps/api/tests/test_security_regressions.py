"""Regression tests for API ownership, secret handling, and honest verification."""

from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from apps.api.database import Base, get_db
from apps.api.main import app
from apps.api.routes.generate import _validate_output_base_dir
from engine.compiler.pipeline import draft_workflow
from engine.compiler.schemas import ProductUnderstanding
from engine.testing.runner import WorkflowTestRunner
from engine.testing.schemas import TestCase, TestCaseCategory, TestResult, TestSuiteResult
from engine.tests.fixtures.fixture_provider import MockProvider

client = TestClient(app)


@pytest.fixture
def isolated_projects_db(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    local_sessions = sessionmaker(bind=engine)

    def get_test_db():
        db: Session = local_sessions()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = get_test_db
    from apps.api.routes import generate

    monkeypatch.setattr(generate, "SessionLocal", local_sessions)
    try:
        yield
    finally:
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()


def _register_user() -> tuple[str, dict[str, str]]:
    email = f"security-{uuid4()}@example.com"
    response = client.post(
        "/api/auth/register",
        json={"email": email, "name": "Security Test", "password": "SecurePassword999!"},
    )
    assert response.status_code == 201
    body = response.json()
    return body["access_token"], {"Authorization": f"Bearer {body['access_token']}"}


def test_user_projects_are_not_public_or_cross_tenant(isolated_projects_db) -> None:
    owner_token, owner_headers = _register_user()
    _, other_headers = _register_user()

    created = client.post(
        "/api/projects",
        headers=owner_headers,
        json={"name": "Private Project", "prompt": "Keep this private"},
    )
    assert created.status_code == 201
    project_id = created.json()["id"]

    assert client.get(f"/api/projects/{project_id}").status_code == 401
    assert client.get(f"/api/projects/{project_id}", headers=other_headers).status_code == 403
    assert client.get(f"/api/projects/{project_id}", headers=owner_headers).status_code == 200
    assert project_id not in {p["id"] for p in client.get("/api/projects").json()}
    assert owner_token


def test_compiler_key_update_requires_authentication() -> None:
    response = client.post(
        "/api/compiler/key",
        json={"provider": "gemini", "api_key": "test-key-123456789"},
    )
    assert response.status_code == 401


def test_generation_output_must_stay_in_trusted_roots(tmp_path: Path) -> None:
    assert Path(_validate_output_base_dir(str(tmp_path))).resolve() == tmp_path.resolve()
    with pytest.raises(HTTPException) as exc_info:
        _validate_output_base_dir(str(Path.cwd().parent))
    assert exc_info.value.status_code == 400


def test_fix_endpoint_never_converts_failed_results_to_passes(monkeypatch) -> None:
    understanding = ProductUnderstanding(
        goal="Validate CSV data",
        summary="A CSV validation workflow.",
        target_users=["Auditor"],
        inputs=[],
        outputs=[],
        business_rules=[],
        assumptions=[],
        clarifications=[],
    )
    workflow = draft_workflow(understanding, provider=MockProvider())
    test_case = TestCase(
        id="forced-failure",
        name="Forced failure",
        description="The fake runner keeps this assertion failed.",
        category=TestCaseCategory.EDGE_CASE,
    )
    failed_result = TestResult(
        test_case_id=test_case.id,
        name=test_case.name,
        category=test_case.category,
        passed=False,
        duration_ms=1.0,
        explanation="Still failing",
    )
    failed_suite = TestSuiteResult(
        workflow_id=workflow.id,
        total_tests=1,
        passed_tests=0,
        failed_tests=1,
        all_passed=False,
        results=[failed_result],
    )

    def always_fail(self, *_args, **_kwargs):
        return failed_suite

    monkeypatch.setattr(WorkflowTestRunner, "run_suite", always_fail)
    response = client.post(
        "/api/tests/fix",
        json={
            "workflow": workflow.model_dump(mode="json"),
            "tests": [test_case.model_dump(mode="json")],
            "provider": "mock",
        },
    )
    assert response.status_code == 200
    result = response.json()["updated_suite_result"]
    assert result["all_passed"] is False
    assert result["results"][0]["passed"] is False
