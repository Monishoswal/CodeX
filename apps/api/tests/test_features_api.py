"""
Tests for Ghostwriter's features endpoints (/api/projects/{id}/features).
"""

from fastapi.testclient import TestClient

from apps.api.main import app

client = TestClient(app)


def test_get_features():
    res = client.get("/api/projects/proj-test-1/features")
    assert res.status_code == 200
    features = res.json()
    assert isinstance(features, list)
    assert len(features) >= 60

    # Ensure required fields are locked
    crud = next(f for f in features if f["id"] == "data.records_crud")
    assert crud["locked"] is True
    assert crud["enabled"] is True


def test_patch_features_with_dependencies():
    # 1. First turn off accounts.users (which also disables accounts.roles)
    res_off = client.patch(
        "/api/projects/proj-test-2/features",
        json={"changes": [{"id": "accounts.users", "enabled": False}]},
    )
    assert res_off.status_code == 200

    # 2. Now enable accounts.roles -> should cascade auto-enable accounts.users
    patch_res = client.patch(
        "/api/projects/proj-test-2/features",
        json={"changes": [{"id": "accounts.roles", "enabled": True}]},
    )
    assert patch_res.status_code == 200
    data = patch_res.json()
    assert "accounts.roles" in data["applied"]
    assert "accounts.users" in data["auto_enabled"]

    # 3. Try disabling a locked core feature -> should not disable it
    locked_res = client.patch(
        "/api/projects/proj-test-2/features",
        json={"changes": [{"id": "data.records_crud", "enabled": False}]},
    )
    assert locked_res.status_code == 200
    features_map = {f["id"]: f for f in locked_res.json()["features"]}
    assert features_map["data.records_crud"]["enabled"] is True
