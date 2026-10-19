"""Tests for multi-type project attachments (sample data, migrations, screenshots)."""

import io

from fastapi.testclient import TestClient

from apps.api.main import app

client = TestClient(app)


def test_upload_sample_data_attachment():
    # 1. Create a project
    proj_res = client.post("/api/projects", json={
        "name": "Data Import Pipeline",
        "prompt": "Import past customer records and generate insights.",
    })
    assert proj_res.status_code == 201
    proj_id = proj_res.json()["id"]

    # 2. Upload CSV sample data
    csv_bytes = b"user_id,amount,status\n101,42.50,completed\n102,19.99,pending\n"
    res = client.post(
        f"/api/projects/{proj_id}/attachments",
        data={"attachment_type": "sample_data"},
        files={"file": ("sales.csv", io.BytesIO(csv_bytes), "text/csv")},
    )
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["attachment_type"] == "sample_data"
    assert data["filename"] == "sales.csv"
    assert data["meta"]["data_format"] == "csv"

    # 3. List attachments
    list_res = client.get(f"/api/projects/{proj_id}/attachments")
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) >= 1
    assert any(i["filename"] == "sales.csv" for i in items)


def test_upload_screenshot_attachment():
    proj_res = client.post("/api/projects", json={
        "name": "Screenshot Recreation Project",
        "prompt": "Recreate this dashboard UI layout.",
    })
    proj_id = proj_res.json()["id"]

    # Valid PNG header signature: \x89PNG\r\n\x1a\n
    png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4"
    res = client.post(
        f"/api/projects/{proj_id}/attachments",
        data={"attachment_type": "screenshot"},
        files={"file": ("reference_ui.png", io.BytesIO(png_bytes), "image/png")},
    )
    assert res.status_code == 201
    assert res.json()["meta"]["image_format"] == "png"


def test_reject_invalid_screenshot_magic_bytes():
    proj_res = client.post("/api/projects", json={
        "name": "Invalid Screenshot Project",
        "prompt": "Test invalid image rejection.",
    })
    proj_id = proj_res.json()["id"]

    # Fake PNG content without PNG signature
    fake_png = b"Not a real png image content"
    res = client.post(
        f"/api/projects/{proj_id}/attachments",
        data={"attachment_type": "screenshot"},
        files={"file": ("fake.png", io.BytesIO(fake_png), "image/png")},
    )
    assert res.status_code == 400
    assert "PNG or JPEG" in res.json()["detail"]
