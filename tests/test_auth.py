"""Authentication, password hashing, JWT session, and validation tests."""

from fastapi.testclient import TestClient

from app.security import hash_password, verify_password


def test_password_hashing_uses_non_plaintext_argon2() -> None:
    raw = "StudentFounder2027"
    hashed = hash_password(raw)
    assert hashed != raw
    assert hashed.startswith("$argon2")
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPassword1", hashed) is False


def test_register_login_me_and_logout_flow(client: TestClient) -> None:
    # Register
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "Maya@University.EDU",
            "password": "StrongPassword1",
            "full_name": "Maya Patel",
            "affiliation": "Campus Startup Lab",
        },
    )
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["token_type"] == "bearer"
    assert reg_data["user"]["email"] == "maya@university.edu"
    assert "password_hash" not in reg_data["user"]

    token = reg_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # /auth/me with valid token
    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["full_name"] == "Maya Patel"

    # Login with valid credentials
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "maya@university.edu", "password": "StrongPassword1"},
    )
    assert login_res.status_code == 200
    assert login_res.json()["access_token"]

    # Logout with valid token
    logout_res = client.post("/api/v1/auth/logout", headers=headers)
    assert logout_res.status_code == 200
    assert "Logged out" in logout_res.json()["message"]


def test_duplicate_email_returns_409_conflict(client: TestClient) -> None:
    payload = {
        "email": "dup@university.edu",
        "password": "StrongPassword1",
        "full_name": "Alex Chen",
    }
    first = client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "conflict"


def test_weak_password_rejected_with_structured_422(client: TestClient) -> None:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "weak@university.edu",
            "password": "onlyletters",
            "full_name": "Weak Pass",
        },
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "validation_error"


def test_invalid_login_and_missing_token_return_401(client: TestClient) -> None:
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@university.edu", "password": "Password123"},
    )
    assert bad_login.status_code == 401
    assert bad_login.json()["error"]["code"] == "authentication_error"

    no_auth = client.get("/api/v1/auth/me")
    assert no_auth.status_code == 401
