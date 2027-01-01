"""Venture workspace CRUD, synthetic demo tagging, and user-level isolation tests."""

from fastapi.testclient import TestClient


def _register_and_get_headers(client: TestClient, email: str, name: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword1", "full_name": name},
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_venture_crud_and_readiness_summary(client: TestClient) -> None:
    headers = _register_and_get_headers(client, "founder1@university.edu", "Founder One")

    # Initially empty
    empty_list = client.get("/api/v1/ventures", headers=headers)
    assert empty_list.status_code == 200
    assert empty_list.json() == []

    # Create venture with an initial problem hunch
    create_res = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={
            "name": "StudySync",
            "one_liner": "Helps university project teams track tasks without messy group chats.",
            "stage": "idea",
            "target_segment_hunch": "Final-year CS undergraduates",
            "initial_problem_hunch": "Students lose track of who owns which lab deliverable.",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    venture_id = created["id"]
    assert created["is_synthetic_demo"] is False
    assert created["summary"]["assumption_count"] == 1
    assert created["summary"]["evidence_backed_count"] == 0
    assert created["summary"]["interviews_logged"] == 0

    # Update venture
    patch_res = client.patch(
        f"/api/v1/ventures/{venture_id}",
        headers=headers,
        json={"stage": "discovery"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["stage"] == "discovery"

    # Delete venture
    del_res = client.delete(f"/api/v1/ventures/{venture_id}", headers=headers)
    assert del_res.status_code == 200

    # Confirm deleted
    after_del = client.get(f"/api/v1/ventures/{venture_id}", headers=headers)
    assert after_del.status_code == 404


def test_synthetic_demo_venture_is_clearly_tagged(client: TestClient) -> None:
    headers = _register_and_get_headers(client, "demo@university.edu", "Demo Explorer")
    res = client.post("/api/v1/ventures/demo", headers=headers)
    assert res.status_code == 201
    data = res.json()
    assert data["is_synthetic_demo"] is True
    assert "Sample" in data["name"]
    # Synthetic records must NOT count as real evidence_backed_count
    assert data["summary"]["evidence_backed_count"] == 0


def test_user_specific_data_isolation(client: TestClient) -> None:
    headers_a = _register_and_get_headers(client, "alice@university.edu", "Alice")
    headers_b = _register_and_get_headers(client, "bob@university.edu", "Bob")

    create_res = client.post(
        "/api/v1/ventures",
        headers=headers_a,
        json={
            "name": "Alice Private Idea",
            "one_liner": "Private venture that Bob must never see or edit.",
        },
    )
    assert create_res.status_code == 201
    alice_venture_id = create_res.json()["id"]

    # Bob's list must be empty
    bob_list = client.get("/api/v1/ventures", headers=headers_b)
    assert bob_list.status_code == 200
    assert bob_list.json() == []

    # Bob cannot read, update, or delete Alice's venture
    assert client.get(f"/api/v1/ventures/{alice_venture_id}", headers=headers_b).status_code == 404
    assert (
        client.patch(
            f"/api/v1/ventures/{alice_venture_id}",
            headers=headers_b,
            json={"name": "Hijacked"},
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/ventures/{alice_venture_id}", headers=headers_b).status_code == 404
