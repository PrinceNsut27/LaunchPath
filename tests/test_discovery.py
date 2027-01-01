"""Phase 3 tests: Startup workspace fields, Customer Discovery, Evidence Management & Dashboard."""

from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, email: str, name: str = "Student Founder") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword1", "full_name": name},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_full_customer_discovery_evidence_and_dashboard_flow(client: TestClient) -> None:
    headers = _auth_headers(client, "phase3@university.edu", "Maya Patel")

    # 1. Create startup with industry, business idea, and initial problem hunch
    v_res = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={
            "name": "LabSync",
            "one_liner": "Coordinates shared university lab equipment bookings.",
            "industry": "EdTech / Campus Operations",
            "business_idea": "A simple web booking calendar with Slack/Discord alerts for campus labs.",
            "stage": "discovery",
        },
    )
    assert v_res.status_code == 201
    venture_id = v_res.json()["id"]
    assert v_res.json()["industry"] == "EdTech / Campus Operations"
    assert v_res.json()["summary"]["total_startups"] == 1
    assert len(v_res.json()["summary"]["pending_discovery_activities"]) >= 4

    # 2. Honest empty state for discovery analytics before any interviews exist
    empty_analytics = client.get(
        f"/api/v1/ventures/{venture_id}/discovery/analytics", headers=headers
    )
    assert empty_analytics.status_code == 200
    assert empty_analytics.json()["interviews_total"] == 0
    assert empty_analytics.json()["average_pain_severity"] is None
    assert empty_analytics.json()["recurring_problems"] == []

    # 3. Define Problem Statement & Target Audience with Evidence Status & Source Notes
    prob_res = client.put(
        f"/api/v1/ventures/{venture_id}/discovery/problem",
        headers=headers,
        json={
            "problem_description": "Engineering students double-book soldering and 3D printer stations every week.",
            "affected_segment": "Undergraduate robotics & hardware students",
            "target_audience_details": "2nd-4th year engineering students using campus makerspaces.",
            "frequency": "Weekly",
            "severity_score": 4,
            "current_workaround": "Paper clipboard next to the 3D printer",
            "evidence_status": "partially_validated",
            "evidence_source": "customer_interview",
            "source_notes": "Confirmed in initial lab manager chat.",
        },
    )
    assert prob_res.status_code == 200
    assert prob_res.json()["evidence_status"] == "partially_validated"

    # 4. Create Customer Persona
    persona_res = client.post(
        f"/api/v1/ventures/{venture_id}/discovery/personas",
        headers=headers,
        json={
            "name": "Robotics Capstone Lead",
            "target_audience": "Senior mechanical & electrical engineering students",
            "role_context": "Coordinates 3D print runs before weekly lab demos.",
            "top_pains": ["Wasted trips to occupied printers", "Broken filament with no log"],
            "current_tools": ["Paper sign-up sheet", "Discord"],
            "willingness_to_pay": "Paid by department lab budget",
            "evidence_status": "assumption",
            "evidence_source": "founder_assumption",
            "source_notes": "Initial hypothesis prior to interviews.",
        },
    )
    assert persona_res.status_code == 201
    persona_id = persona_res.json()["id"]

    # 5. Document Customer Pain Point
    pain_res = client.post(
        f"/api/v1/ventures/{venture_id}/discovery/pain-points",
        headers=headers,
        json={
            "persona_id": persona_id,
            "title": "Double-booked 3D printers before demo deadlines",
            "description": "Students walk 15 minutes to the lab only to find someone else using the machine.",
            "category": "pain_point",
            "severity_score": 5,
            "frequency": "Weekly",
            "mentions_count": 2,
            "evidence_status": "verified",
            "evidence_source": "customer_interview",
            "source_notes": "Reported by Student #01 and Student #02.",
        },
    )
    assert pain_res.status_code == 201

    # 6. Prepare Interview Questions
    for idx, q_text in enumerate(
        [
            "Walk me through the last time you needed to use a campus 3D printer.",
            "What happened when the machine was unavailable or broken?",
            "How do you currently check if lab equipment is free?",
        ],
        start=1,
    ):
        q_res = client.post(
            f"/api/v1/ventures/{venture_id}/discovery/questions",
            headers=headers,
            json={"question_text": q_text, "category": "behavior", "sort_order": idx},
        )
        assert q_res.status_code == 201

    # 7. Create Hypothesis
    hyp_res = client.post(
        f"/api/v1/ventures/{venture_id}/discovery/hypotheses",
        headers=headers,
        json={
            "statement": "Students lose at least 1 hour per week due to unscheduled lab conflicts.",
            "category": "problem",
            "status": "testing",
            "evidence_status": "assumption",
        },
    )
    assert hyp_res.status_code == 201
    hyp_id = hyp_res.json()["id"]

    # 8. Log two Customer Interviews with recurring problem tags & link to hypothesis
    for alias, sev, cat in [
        ("Student #01", 5, "pain_point"),
        ("Student #02", 4, "workaround"),
    ]:
        iv_res = client.post(
            f"/api/v1/ventures/{venture_id}/discovery/interviews",
            headers=headers,
            json={
                "persona_id": persona_id,
                "interviewee_alias": alias,
                "segment_label": "Capstone Robotics",
                "interview_date": "2027-01-01",
                "pain_severity": sev,
                "current_workaround": "Asking in Discord if anyone is in the lab",
                "key_takeaways": "Confirmed frequent conflicts right before Friday lab demos.",
                "direct_quotes": ["I walked across campus twice only to find the printer busy."],
                "quote_consent": True,
                "feedback_category": cat,
                "recurring_problem_tags": ["double-booking", "no-live-status"],
                "evidence_status": "verified",
                "evidence_source": "customer_interview",
                "hypothesis_links": [
                    {"hypothesis_id": hyp_id, "support_direction": "supports"}
                ],
            },
        )
        assert iv_res.status_code == 201

    # Update hypothesis to validated
    upd_hyp = client.patch(
        f"/api/v1/ventures/{venture_id}/discovery/hypotheses/{hyp_id}",
        headers=headers,
        json={
            "status": "validated",
            "evidence_status": "verified",
            "evidence_source": "customer_interview",
        },
    )
    assert upd_hyp.status_code == 200
    assert upd_hyp.json()["linked_interviews_count"] == 2
    assert upd_hyp.json()["status"] == "validated"

    # 9. Verify Pandas Recurring Problem & Categorisation Analytics
    analytics = client.get(
        f"/api/v1/ventures/{venture_id}/discovery/analytics", headers=headers
    ).json()
    assert analytics["interviews_total"] == 2
    assert analytics["average_pain_severity"] == 4.5
    tags = {item["tag"]: item for item in analytics["recurring_problems"]}
    assert tags["double-booking"]["mention_count"] == 2
    assert tags["double-booking"]["is_recurring"] is True
    assert len(analytics["feedback_by_category"]) == 2

    # 10. Verify Founder Dashboard metrics reflect all discovery work
    dashboard = client.get(f"/api/v1/ventures/{venture_id}", headers=headers).json()["summary"]
    assert dashboard["total_startups"] == 1
    assert dashboard["personas_count"] == 1
    assert dashboard["interviews_logged"] == 2
    assert dashboard["pain_points_count"] == 1
    assert dashboard["interview_questions_count"] == 3
    assert dashboard["hypotheses_validated"] == 1
    assert dashboard["validation_progress_pct"] == 100.0
    assert len(dashboard["key_pain_points"]) == 1
    assert dashboard["evidence_status_counts"]["verified"] >= 3


def test_discovery_endpoints_enforce_user_isolation(client: TestClient) -> None:
    headers_a = _auth_headers(client, "owner_a@university.edu", "Owner A")
    headers_b = _auth_headers(client, "owner_b@university.edu", "Owner B")

    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers_a,
        json={"name": "Owner A Venture", "one_liner": "Private discovery workspace."},
    ).json()["id"]

    # Owner B must receive 404 on Owner A's discovery endpoints
    assert (
        client.get(f"/api/v1/ventures/{venture_id}/discovery/personas", headers=headers_b).status_code
        == 404
    )
    assert (
        client.get(f"/api/v1/ventures/{venture_id}/discovery/interviews", headers=headers_b).status_code
        == 404
    )
    assert (
        client.get(f"/api/v1/ventures/{venture_id}/discovery/analytics", headers=headers_b).status_code
        == 404
    )
