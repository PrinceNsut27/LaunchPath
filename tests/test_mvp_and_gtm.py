"""Phase 5 tests: MVP Planner, Impact-vs-Effort Framework, GTM Plan, 6-Stage Funnel & Isolation."""

from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, email: str, name: str = "Founder") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword1", "full_name": name},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_mvp_definition_features_and_impact_effort_framework(client: TestClient) -> None:
    headers = _auth_headers(client, "mvp@university.edu", "Maya")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "QueueLab", "one_liner": "Simple 3D printer booking queue for student labs."},
    ).json()["id"]

    # 1. Upsert MVP Definition
    def_res = client.put(
        f"/api/v1/ventures/{venture_id}/mvp/definition",
        headers=headers,
        json={
            "mvp_name": "QueueLab v0.1",
            "core_hypothesis": "Students will book printer slots online if they get live availability alerts.",
            "scope_summary": "Slot booking calendar + Discord webhook notification when print finishes.",
            "target_launch_date": "2027-02-15",
            "success_criteria": "20 completed bookings in first 2 weeks.",
            "out_of_scope_notes": "Automated billing and camera streaming.",
        },
    )
    assert def_res.status_code == 200
    assert def_res.json()["mvp_name"] == "QueueLab v0.1"

    # 2. Add features across Impact-vs-Effort quadrants & dev statuses
    f1 = client.post(
        f"/api/v1/ventures/{venture_id}/mvp/features",
        headers=headers,
        json={
            "title": "Live printer slot booking",
            "description": "Select a printer and 2-hour time slot.",
            "moscow": "must",
            "dev_status": "done",
            "user_value_score": 5,
            "learning_value_score": 5,
            "build_effort_score": 2,
            "dependencies": ["User Auth"],
        },
    )
    assert f1.status_code == 201
    assert f1.json()["quadrant"] == "Quick Win"
    assert f1.json()["impact_score"] == 5.0
    assert f1.json()["priority_score"] == 50.0

    f2 = client.post(
        f"/api/v1/ventures/{venture_id}/mvp/features",
        headers=headers,
        json={
            "title": "Custom 3D model slicer in browser",
            "description": "Heavy WebGL slicer.",
            "moscow": "must",
            "dev_status": "backlog",
            "user_value_score": 2,
            "learning_value_score": 2,
            "build_effort_score": 5,
            "dependencies": ["WebGL Engine"],
        },
    )
    assert f2.status_code == 201
    assert f2.json()["quadrant"] == "Defer / Avoid"

    # 3. Verify MVP Analysis & Scope Warnings
    analysis = client.get(f"/api/v1/ventures/{venture_id}/mvp/analysis", headers=headers).json()
    assert analysis["total_features"] == 2
    assert analysis["done_features"] == 1
    assert analysis["completion_pct"] == 50.0
    assert analysis["quadrant_breakdown"]["Quick Win"] == 1
    assert analysis["quadrant_breakdown"]["Defer / Avoid"] == 1
    assert len(analysis["scope_warnings"]) >= 1  # Unlinked Must + Defer/Avoid Must
    assert analysis["ranked_features"][0]["title"] == "Live printer slot booking"


def test_gtm_plan_experiments_6_stage_funnel_and_dashboard(client: TestClient) -> None:
    headers = _auth_headers(client, "gtm@university.edu", "Arjun")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "StudyBuddy", "one_liner": "Matches STEM students for weekly problem-set groups."},
    ).json()["id"]

    # 1. Structured 8-part GTM Plan
    plan_res = client.put(
        f"/api/v1/ventures/{venture_id}/gtm/plan",
        headers=headers,
        json={
            "beachhead_segment": "2nd-year CS students taking Data Structures",
            "core_value_message": "Find a reliable 3-person study group in 60 seconds.",
            "positioning_statement": "Built for course-specific study accountability, not generic chat.",
            "pricing_approach": "Free for students; sponsored by campus tutoring centers.",
            "primary_channels": ["Campus Discord", "Lecture Hall QR Flyers"],
            "marketing_strategy": "Pre-midterm study sprint sign-up drives.",
            "sales_strategy": "Partner with teaching assistants and club presidents.",
            "customer_onboarding": "Select course code -> auto-matched within 24 hours.",
            "call_to_action": "Join a study group for your next midterm",
        },
    )
    assert plan_res.status_code == 200
    assert plan_res.json()["sales_strategy"] == "Partner with teaching assistants and club presidents."

    # 2. Create planned experiment (no actuals yet -> honest empty analytics)
    exp1 = client.post(
        f"/api/v1/ventures/{venture_id}/gtm/experiments",
        headers=headers,
        json={
            "title": "CS201 Discord Launch Post",
            "experiment_type": "social_content",
            "channel": "Campus Discord",
            "target_audience": "CS201 students",
            "hypothesis_text": "Posting 1 week before midterms drives >= 20 signups.",
            "success_criteria": ">= 20 leads and >= 5 active groups",
            "budget_usd": "0.00",
            "status": "planned",
        },
    )
    assert exp1.status_code == 201
    exp1_id = exp1.json()["id"]

    empty_gtm = client.get(f"/api/v1/ventures/{venture_id}/gtm/analytics", headers=headers).json()
    assert empty_gtm["has_measured_results"] is False
    assert empty_gtm["channel_performance"] == []

    # 3. Log actual 6-stage funnel results for Experiment 1 & add Experiment 2
    upd1 = client.patch(
        f"/api/v1/ventures/{venture_id}/gtm/experiments/{exp1_id}",
        headers=headers,
        json={
            "status": "completed",
            "outcome": "validated",
            "evidence_status": "verified",
            "evidence_source": "experiment_result",
            "visits_or_reached": 300,
            "engagements_or_replies": 60,
            "signups_or_leads": 30,
            "qualified_leads_count": 20,
            "conversions": 10,
            "retention_count": 8,
            "actual_outcome": "30 signups and 10 active study group members.",
            "qualitative_notes": "Midterm week timing worked well; add course-code filter next.",
        },
    )
    assert upd1.status_code == 200
    assert upd1.json()["lead_conversion_rate_pct"] == 33.33

    exp2 = client.post(
        f"/api/v1/ventures/{venture_id}/gtm/experiments",
        headers=headers,
        json={
            "title": "Lecture Hall QR Flyers",
            "experiment_type": "campus_event",
            "channel": "QR Flyers",
            "target_audience": "Physics 101 students",
            "hypothesis_text": "Printed flyers drive signups before lab sessions.",
            "success_criteria": ">= 10 leads",
            "budget_usd": "20.00",
            "status": "completed",
            "outcome": "inconclusive",
            "visits_or_reached": 100,
            "engagements_or_replies": 15,
            "signups_or_leads": 10,
            "qualified_leads_count": 6,
            "conversions": 2,
            "retention_count": 1,
            "evidence_status": "verified",
            "evidence_source": "experiment_result",
        },
    )
    assert exp2.status_code == 201

    # 4. Verify Pandas 6-stage funnel totals & channel performance
    gtm_analytics = client.get(
        f"/api/v1/ventures/{venture_id}/gtm/analytics", headers=headers
    ).json()
    assert gtm_analytics["has_measured_results"] is True
    assert gtm_analytics["funnel_totals"] == {
        "awareness": 400,
        "interest": 75,
        "leads": 40,
        "qualified_leads": 26,
        "conversion": 12,
        "retention": 9,
    }
    assert gtm_analytics["stage_conversion_rates_pct"]["conversion_to_retention"] == 75.0
    channels = {c["channel"]: c for c in gtm_analytics["channel_performance"]}
    assert channels["Campus Discord"]["conversions"] == 10
    assert channels["QR Flyers"]["cost_per_lead_usd"] == 2.0

    # 5. Verify Dashboard exposes Phase 5 MVP & GTM metrics
    dash = client.get(f"/api/v1/ventures/{venture_id}", headers=headers).json()["summary"]
    assert dash["gtm_has_measured_results"] is True
    assert dash["gtm_experiments_by_status"]["completed"] == 2
    assert dash["gtm_funnel_totals"]["leads"] == 40
    assert dash["gtm_funnel_totals"]["conversion"] == 12
    assert len(dash["channel_performance"]) == 2


def test_mvp_and_gtm_enforce_user_isolation(client: TestClient) -> None:
    headers_a = _auth_headers(client, "p5_a@university.edu", "Owner A")
    headers_b = _auth_headers(client, "p5_b@university.edu", "Owner B")

    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers_a,
        json={"name": "Private Phase 5 Venture", "one_liner": "Isolated MVP and GTM data."},
    ).json()["id"]

    assert (
        client.get(f"/api/v1/ventures/{venture_id}/mvp/analysis", headers=headers_b).status_code
        == 404
    )
    assert (
        client.get(f"/api/v1/ventures/{venture_id}/gtm/analytics", headers=headers_b).status_code
        == 404
    )
