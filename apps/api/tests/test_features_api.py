"""
Tests for Ghostwriter's features endpoints (/api/projects/{id}/features).
"""

from fastapi.testclient import TestClient

from apps.api.main import app

client = TestClient(app)


def _create_project() -> str:
    response = client.post(
        "/api/projects",
        json={"name": "Feature Test Project", "prompt": "Test project features"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_get_features():
    project_id = _create_project()
    res = client.get(f"/api/projects/{project_id}/features")
    assert res.status_code == 200
    features = res.json()
    assert isinstance(features, list)
    assert len(features) >= 60

    # Ensure required fields are locked
    crud = next(f for f in features if f["id"] == "data.records_crud")
    assert crud["locked"] is True
    assert crud["enabled"] is True


def test_patch_features_with_dependencies():
    project_id = _create_project()
    # 1. First turn off accounts.users (which also disables accounts.roles)
    res_off = client.patch(
        f"/api/projects/{project_id}/features",
        json={"changes": [{"id": "accounts.users", "enabled": False}]},
    )
    assert res_off.status_code == 200

    # 2. Now enable accounts.roles -> should cascade auto-enable accounts.users
    patch_res = client.patch(
        f"/api/projects/{project_id}/features",
        json={"changes": [{"id": "accounts.roles", "enabled": True}]},
    )
    assert patch_res.status_code == 200
    data = patch_res.json()
    assert "accounts.roles" in data["applied"]
    assert "accounts.users" in data["auto_enabled"]

    # 3. Try disabling a locked core feature -> should not disable it
    locked_res = client.patch(
        f"/api/projects/{project_id}/features",
        json={"changes": [{"id": "data.records_crud", "enabled": False}]},
    )
    assert locked_res.status_code == 200
    features_map = {f["id"]: f for f in locked_res.json()["features"]}
    assert features_map["data.records_crud"]["enabled"] is True
