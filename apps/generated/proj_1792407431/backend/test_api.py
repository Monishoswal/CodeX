import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    res = client.get('/api/health')
    assert res.status_code == 200

def test_v1_reports_month():
    res = client.get('/v1/reports/{month}')
    assert res.status_code in (200, 404)

