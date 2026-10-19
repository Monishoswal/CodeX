import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    res = client.get('/api/health')
    assert res.status_code == 200

def test_api_habits_stats():
    res = client.get('/api/habits/stats')
    assert res.status_code in (200, 404)

