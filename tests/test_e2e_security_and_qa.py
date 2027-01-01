"""Phase 8 QA Suite: End-to-End Founder Journey, Security, Invalid Inputs, Cascade Integrity & Scale."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.discovery import CustomerInterview
from app.models.mvp import MVPFeature
from app.models.gtm import GTMExperiment


def _register(client: TestClient, email: str, name: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword1", "full_name": name},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_security_tampered_and_malformed_jwt_rejected(client: TestClient) -> None:
    headers = _register(client, "sec@university.edu", "Security Tester")
    valid_token = headers["Authorization"].split(" ")[1]
    tampered_token = valid_token[:-4] + "XXXX"

    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tampered_token}"}).status_code == 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Basic abc123"}).status_code == 401
    assert client.get("/api/v1/ventures").status_code == 401


def test_invalid_inputs_return_structured_422_errors(client: TestClient) -> None:
    headers = _register(client, "val@university.edu", "Validator")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "ValVenture", "one_liner": "Testing invalid input validation."},
    ).json()["id"]

    # Invalid UUID path parameter
    assert client.get("/api/v1/ventures/not-a-valid-uuid", headers=headers).status_code == 422

    # Out-of-range pain severity (>5)
    bad_iv = client.post(
        f"/api/v1/ventures/{venture_id}/discovery/interviews",
        headers=headers,
        json={
            "interviewee_alias": "User 1",
            "segment_label": "Students",
            "interview_date": "2027-01-01",
            "pain_severity": 9,
            "key_takeaways": "Invalid severity score.",
        },
    )
    assert bad_iv.status_code == 422
    assert bad_iv.json()["error"]["code"] == "validation_error"

    # Negative financial inputs
    bad_fin = client.put(
        f"/api/v1/ventures/{venture_id}/financials",
        headers=headers,
        json={
            "arpu_monthly": "-10.00",
            "cogs_per_user_monthly": "1.00",
            "cac_amount": "10.00",
            "monthly_churn_rate": "1.5",
            "fixed_monthly_burn": "100.00",
            "starting_cash": "1000.00",
            "expected_new_users_monthly": 5,
        },
    )
    assert bad_fin.status_code == 422

    # Invalid AI action enum
    bad_ai = client.post(
        f"/api/v1/ventures/{venture_id}/ai/assist",
        headers=headers,
        json={"action": "invent_fake_traction"},
    )
    assert bad_ai.status_code == 422


def test_cross_tenant_isolation_across_all_modules(client: TestClient) -> None:
    headers_a = _register(client, "tenant_a@university.edu", "Tenant A")
    headers_b = _register(client, "tenant_b@university.edu", "Tenant B")

    vid = client.post(
        "/api/v1/ventures",
        headers=headers_a,
        json={"name": "Tenant A Venture", "one_liner": "Strictly private workspace."},
    ).json()["id"]

    protected_get_paths = [
        f"/api/v1/ventures/{vid}",
        f"/api/v1/ventures/{vid}/discovery/problem",
        f"/api/v1/ventures/{vid}/discovery/interviews",
        f"/api/v1/ventures/{vid}/market/competitors",
        f"/api/v1/ventures/{vid}/canvas",
        f"/api/v1/ventures/{vid}/mvp/analysis",
        f"/api/v1/ventures/{vid}/gtm/analytics",
        f"/api/v1/ventures/{vid}/financials",
        f"/api/v1/ventures/{vid}/incubation/milestones",
        f"/api/v1/ventures/{vid}/incubation/brief",
        f"/api/v1/ventures/{vid}/ai/logs",
    ]
    for path in protected_get_paths:
        assert client.get(path, headers=headers_b).status_code == 404, f"Leak on {path}"


def test_large_dataset_efficiency_and_cascade_delete_integrity(
    client: TestClient, db_session: Session
) -> None:
    headers = _register(client, "scale@university.edu", "Scale Founder")
    vid = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "ScaleVenture", "one_liner": "Testing larger dataset & cascade cleanup."},
    ).json()["id"]

    # Insert 25 interviews, 15 MVP features, 8 GTM experiments
    for i in range(25):
        res = client.post(
            f"/api/v1/ventures/{vid}/discovery/interviews",
            headers=headers,
            json={
                "interviewee_alias": f"Student #{i+1:02d}",
                "segment_label": "Undergrads",
                "interview_date": "2027-01-01",
                "pain_severity": (i % 5) + 1,
                "key_takeaways": f"Interview finding number {i+1}.",
                "recurring_problem_tags": ["scheduling", "reminders" if i % 2 == 0 else "pricing"],
                "evidence_source": "customer_interview",
            },
        )
        assert res.status_code == 201

    for i in range(15):
        res = client.post(
            f"/api/v1/ventures/{vid}/mvp/features",
            headers=headers,
            json={
                "title": f"Feature {i+1}",
                "moscow": "must" if i < 4 else "should",
                "dev_status": "done" if i < 5 else "backlog",
                "user_value_score": (i % 5) + 1,
                "learning_value_score": ((i + 2) % 5) + 1,
                "build_effort_score": (i % 5) + 1,
            },
        )
        assert res.status_code == 201

    for i in range(8):
        res = client.post(
            f"/api/v1/ventures/{vid}/gtm/experiments",
            headers=headers,
            json={
                "title": f"Channel Test {i+1}",
                "channel": "Discord" if i % 2 == 0 else "Flyers",
                "hypothesis_text": f"Experiment hypothesis {i+1}.",
                "success_criteria": ">= 10 leads",
                "status": "completed",
                "visits_or_reached": 100,
                "engagements_or_replies": 30,
                "signups_or_leads": 10,
                "qualified_leads_count": 6,
                "conversions": 2,
                "retention_count": 1,
                "evidence_source": "experiment_result",
            },
        )
        assert res.status_code == 201

    # Eager-loaded dashboard & analytics must succeed accurately
    dash = client.get(f"/api/v1/ventures/{vid}", headers=headers)
    assert dash.status_code == 200
    summary = dash.json()["summary"]
    assert summary["interviews_logged"] == 25
    assert summary["mvp_features_count"] == 15
    assert summary["mvp_done_features"] == 5
    assert summary["gtm_funnel_totals"]["leads"] == 80
    assert summary["gtm_funnel_totals"]["conversion"] == 16

    # Delete venture -> verify zero orphaned child rows
    del_res = client.delete(f"/api/v1/ventures/{vid}", headers=headers)
    assert del_res.status_code == 200
    assert db_session.query(CustomerInterview).count() == 0
    assert db_session.query(MVPFeature).count() == 0
    assert db_session.query(GTMExperiment).count() == 0
