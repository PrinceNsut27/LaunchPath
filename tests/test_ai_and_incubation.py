"""Phase 7 tests: AI Venture Assistant (all 10 actions, failure handling, privacy) & Incubation CRUD."""

from unittest.mock import patch

from fastapi.testclient import TestClient
import httpx
import pytest

from app.config import get_settings
from app.exceptions import AppError
from app.services.ai_coach_service import _call_external_llm


def _auth_headers(client: TestClient, email: str, name: str = "Founder") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword1", "full_name": name},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_ai_assistant_all_10_actions_and_audit_logging(client: TestClient) -> None:
    headers = _auth_headers(client, "ai_founder@university.edu", "Maya Patel")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={
            "name": "CoachTest",
            "one_liner": "Student lab scheduler.",
            "initial_problem_hunch": "Students double-book shared 3D printers every week.",
        },
    ).json()["id"]

    actions = [
        "evaluate_idea",
        "improve_problem",
        "interview_questions",
        "analyze_feedback",
        "weak_assumptions",
        "competitor_positioning",
        "improve_business_model",
        "prioritize_mvp",
        "gtm_strategy",
        "unit_economics",
    ]
    for act in actions:
        res = client.post(
            f"/api/v1/ventures/{venture_id}/ai/assist",
            headers=headers,
            json={"action": act, "user_question": "What should I focus on?"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["action"] == act
        assert body["reasoning"]
        assert len(body["recommendations"]) >= 1
        assert "ai_suggestion" in body["disclaimer"]

    logs = client.get(f"/api/v1/ventures/{venture_id}/ai/logs", headers=headers).json()
    assert len(logs) == 10


def test_ai_privacy_strips_owner_email_and_unconsented_quotes(client: TestClient) -> None:
    owner_email = "private_owner_email@university.edu"
    headers = _auth_headers(client, owner_email, "Private Owner")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "PrivacyVenture", "one_liner": "Testing PII redaction."},
    ).json()["id"]

    # Log an interview WITHOUT quote consent
    client.post(
        f"/api/v1/ventures/{venture_id}/discovery/interviews",
        headers=headers,
        json={
            "interviewee_alias": "Student #99",
            "segment_label": "Undergrad",
            "interview_date": "2027-01-01",
            "pain_severity": 4,
            "key_takeaways": "Confirmed weekly scheduling conflicts.",
            "direct_quotes": ["SECRET_UNCONSENTED_QUOTE_DO_NOT_SHARE"],
            "quote_consent": False,
            "evidence_source": "customer_interview",
        },
    )

    res = client.post(
        f"/api/v1/ventures/{venture_id}/ai/assist",
        headers=headers,
        json={"action": "analyze_feedback"},
    )
    assert res.status_code == 200
    raw_text = res.text
    assert owner_email not in raw_text
    assert "SECRET_UNCONSENTED_QUOTE_DO_NOT_SHARE" not in raw_text


def test_ai_external_api_failure_handling_does_not_leak_keys() -> None:
    secret_key = "sk-super-secret-do-not-leak-12345"

    # 1. Missing API key -> 503 structured error
    with pytest.raises(AppError) as exc1:
        _call_external_llm("openai", "", "gpt-4o-mini", "{}")
    assert exc1.value.status_code == 503
    assert exc1.value.code == "llm_configuration_error"

    # 2. Network timeout -> 503 structured error without leaking key
    with patch("httpx.post", side_effect=httpx.TimeoutException("timed out")):
        with pytest.raises(AppError) as exc2:
            _call_external_llm("openai", secret_key, "gpt-4o-mini", "{}")
    assert exc2.value.status_code == 503
    assert secret_key not in exc2.value.message

    # 3. Upstream HTTP 500 -> 502 structured error
    mock_resp = httpx.Response(500, request=httpx.Request("POST", "https://api.openai.com/v1/chat/completions"))
    with patch("httpx.post", return_value=mock_resp):
        with pytest.raises(AppError) as exc3:
            _call_external_llm("openai", secret_key, "gpt-4o-mini", "{}")
    assert exc3.value.status_code == 502
    assert secret_key not in exc3.value.message


def test_incubation_management_brief_export_and_dashboard(client: TestClient) -> None:
    headers = _auth_headers(client, "incub@university.edu", "Arjun")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "IncubateApp", "one_liner": "Campus venture tracker."},
    ).json()["id"]

    # Milestones (30 / 60 / 90)
    ms_res = client.post(
        f"/api/v1/ventures/{venture_id}/incubation/milestones",
        headers=headers,
        json={
            "horizon": "30_day",
            "category": "validation",
            "title": "Complete 10 customer interviews",
            "success_metric": "10 logged interviews",
            "target_date": "2027-02-01",
        },
    )
    assert ms_res.status_code == 201
    ms_id = ms_res.json()["id"]

    # Founder Task
    t_res = client.post(
        f"/api/v1/ventures/{venture_id}/incubation/tasks",
        headers=headers,
        json={"milestone_id": ms_id, "title": "Email 10 student club presidents", "priority": "high"},
    )
    assert t_res.status_code == 201

    # Startup Blocker
    b_res = client.post(
        f"/api/v1/ventures/{venture_id}/incubation/blockers",
        headers=headers,
        json={
            "title": "Low interview response rate",
            "description": "Cold emails have <5% reply rate.",
            "severity": "high",
            "mitigation_plan": "Switch to in-person campus club visits.",
        },
    )
    assert b_res.status_code == 201

    # Mentor Feedback
    mf_res = client.post(
        f"/api/v1/ventures/{venture_id}/incubation/mentor-feedback",
        headers=headers,
        json={
            "mentor_name": "Dr. Elena",
            "session_date": "2027-01-01",
            "feedback_summary": "Narrow target segment before coding.",
            "risks_flagged": "Building too early.",
            "action_items": ["Run 5 in-person interviews this week"],
        },
    )
    assert mf_res.status_code == 201

    # Fundraising Readiness Checklist (auto-initialized with 8 items)
    fr_list = client.get(
        f"/api/v1/ventures/{venture_id}/incubation/fundraising-checklist", headers=headers
    ).json()
    assert len(fr_list) == 8

    upd_fr = client.patch(
        f"/api/v1/ventures/{venture_id}/incubation/fundraising-checklist/{fr_list[0]['id']}",
        headers=headers,
        json={"is_completed": True, "evidence_status": "verified"},
    )
    assert upd_fr.status_code == 200
    assert upd_fr.json()["is_completed"] is True

    # Export Venture Brief Markdown
    brief = client.get(f"/api/v1/ventures/{venture_id}/incubation/brief", headers=headers).json()
    assert "# Venture Brief — IncubateApp" in brief["markdown"]
    assert "Complete 10 customer interviews" in brief["markdown"]

    # Overall Founder Dashboard includes upcoming milestones, blockers, fundraising readiness & recommendations
    dash = client.get(f"/api/v1/ventures/{venture_id}", headers=headers).json()["summary"]
    assert dash["open_blockers_count"] == 1
    assert dash["fundraising_readiness_pct"] == 12.5  # 1/8
    assert len(dash["upcoming_milestones"]) == 1
    assert len(dash["important_recommendations"]) >= 1
