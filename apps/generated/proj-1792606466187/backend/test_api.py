import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    res = client.get('/api/health')
    assert res.status_code == 200
    data = res.json()
    assert data.get('status') == 'ok'

def test_api_habits():
    res = client.get('/api/habits')
    assert res.status_code in (200, 404)

