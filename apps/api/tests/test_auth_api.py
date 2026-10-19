"""Integration test suite for Ghostwriter Authentication API."""

import uuid
import pytest
from fastapi.testclient import TestClient
from apps.api.main import app

client = TestClient(app)


def test_auth_registration_and_login_flow():
    # 1. Register a new user
    uid = uuid.uuid4().hex[:8]
    reg_email = f"architect_{uid}@ghostwriter.dev"
    reg_payload = {
        "email": reg_email,
        "name": "Lead Architect",
        "password": "SuperSecretPassword123!",
    }
    res = client.post("/api/auth/register", json=reg_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert "access_token" in data
    assert data["user"]["email"] == reg_email
    assert data["user"]["name"] == "Lead Architect"
    token = data["access_token"]

    # 2. Get current user profile with token
    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == reg_email

    # 3. Test unauthenticated /me fails with 401
    bad_me = client.get("/api/auth/me")
    assert bad_me.status_code == 401

    # 4. Login with correct password
    login_res = client.post("/api/auth/login", json={
        "email": reg_email,
        "password": "SuperSecretPassword123!",
    })
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()

    # 5. Login with bad password fails with 401
    bad_login = client.post("/api/auth/login", json={
        "email": reg_email,
        "password": "WrongPassword!",
    })
    assert bad_login.status_code == 401


def test_duplicate_registration_fails():
    uid = uuid.uuid4().hex[:8]
    payload = {
        "email": f"unique_{uid}@ghostwriter.dev",
        "name": "First User",
        "password": "Password12345!",
    }
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/api/auth/register", json=payload)
    assert res2.status_code == 400
    assert "already exists" in res2.json()["detail"].lower()
