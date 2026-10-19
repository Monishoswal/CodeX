"""Integration test suite for Ghostwriter Authentication API."""

import uuid

from fastapi.testclient import TestClient

from apps.api.main import app

client = TestClient(app)


def test_auth_registration_and_login_flow():
    # 1. Register a new user
    uid = uuid.uuid4().hex[:8]
    reg_email = f"architect_{uid}@codex.dev"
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
        "email": f"unique_{uid}@codex.dev",
        "name": "First User",
        "password": "Password12345!",
    }
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/api/auth/register", json=payload)
    assert res2.status_code == 400
    assert "already exists" in res2.json()["detail"].lower()


def test_password_length_and_common_passwords_rejected():
    uid = uuid.uuid4().hex[:8]

    # Password too short (< 10 chars)
    short_pwd_payload = {
        "email": f"short_{uid}@codex.dev",
        "name": "Short Pwd",
        "password": "Short8!",
    }
    short_res = client.post("/api/auth/register", json=short_pwd_payload)
    assert short_res.status_code == 422

    # Common password rejected
    common_pwd_payload = {
        "email": f"common_{uid}@codex.dev",
        "name": "Common Pwd",
        "password": "password123",
    }
    common_res = client.post("/api/auth/register", json=common_pwd_payload)
    assert common_res.status_code == 400
    assert "too common" in common_res.json()["detail"].lower()


def test_argon2id_hashing_and_verification():
    from apps.api.auth import hash_password, verify_password

    raw_pwd = "CorrectHorseBatteryStaple10#"
    hashed, salt = hash_password(raw_pwd)

    # Must be argon2id hash
    assert hashed.startswith("$argon2id$")

    # Correct password verifies
    assert verify_password(raw_pwd, hashed, salt) is True

    # Wrong password fails
    assert verify_password("WrongPassword123#", hashed, salt) is False

