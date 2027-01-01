"""Tests verifying the frontend HTTP API client talks cleanly to FastAPI."""

import httpx
from fastapi.testclient import TestClient
import pytest

from api_client import APIClientError, LaunchPathClient


def _sync_bridge_transport(test_client: TestClient) -> httpx.MockTransport:
    """Forward synchronous httpx.Client calls directly into FastAPI TestClient."""

    def handler(request: httpx.Request) -> httpx.Response:
        resp = test_client.request(
            method=request.method,
            url=str(request.url),
            headers=dict(request.headers),
            content=request.content,
        )
        return httpx.Response(
            status_code=resp.status_code,
            headers=resp.headers,
            content=resp.content,
        )

    return httpx.MockTransport(handler)


def test_frontend_api_client_end_to_end(client: TestClient) -> None:
    """Verify LaunchPathClient auth, venture, and discovery calls against FastAPI."""
    transport = _sync_bridge_transport(client)
    api = LaunchPathClient(base_url="http://testserver/api/v1", transport=transport)

    health = api.health()
    assert health["status"] == "ok"

    auth_data = api.register(
        email="frontend@university.edu",
        password="ValidPassword1",
        full_name="Frontend Tester",
    )
    api.token = auth_data["access_token"]

    me = api.get_me()
    assert me["email"] == "frontend@university.edu"

    venture = api.create_venture(
        name="Client Test Venture",
        one_liner="Verified via the Streamlit LaunchPathClient wrapper.",
        industry="EdTech",
        business_idea="Helps students organize discovery interviews.",
    )
    assert venture["name"] == "Client Test Venture"
    assert venture["industry"] == "EdTech"

    # Discovery call via frontend client
    problem = api.upsert_problem(
        venture["id"],
        {
            "problem_description": "Students struggle to organize interview notes cleanly.",
            "affected_segment": "University student founders",
            "evidence_status": "assumption",
            "evidence_source": "founder_assumption",
        },
    )
    assert problem["evidence_status"] == "assumption"

    analytics = api.get_discovery_analytics(venture["id"])
    assert analytics["interviews_total"] == 0

    ventures = api.list_ventures()
    assert len(ventures) == 1

    # Invalid login raises structured APIClientError
    anon_api = LaunchPathClient(base_url="http://testserver/api/v1", transport=transport)
    with pytest.raises(APIClientError) as exc_info:
        anon_api.login("frontend@university.edu", "WrongPass1")
    assert exc_info.value.status_code == 401
