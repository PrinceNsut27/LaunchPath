"""Phase 4 tests: Market Research, 9-Block Business Model Canvas, Dashboard & Isolation."""

from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, email: str, name: str = "Founder") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword1", "full_name": name},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_market_research_and_bottom_up_sizing_flow(client: TestClient) -> None:
    headers = _auth_headers(client, "market@university.edu", "Priya")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "CampusPrint", "one_liner": "On-demand 3D printing queue for engineering labs."},
    ).json()["id"]

    # Honest empty state: no fabricated market figures
    assert client.get(f"/api/v1/ventures/{venture_id}/market/sizing", headers=headers).json() is None
    initial_summary = client.get(f"/api/v1/ventures/{venture_id}", headers=headers).json()["summary"]
    assert initial_summary["market_opportunity"] is None
    assert initial_summary["competitors_mapped"] == 0

    # 1. Industry analysis
    ind_res = client.put(
        f"/api/v1/ventures/{venture_id}/market/industry",
        headers=headers,
        json={
            "industry_name": "Higher-Ed Makerspace Operations",
            "market_trends": "Universities are expanding prototyping labs but still rely on paper logs.",
            "growth_drivers": "Growth in capstone engineering & robotics courses.",
            "barriers_to_entry": "University IT procurement cycles.",
            "market_opportunities": [
                "Self-serve print queue with filament alerts",
                "Department-level usage reporting",
            ],
            "research_sources": ["https://example.edu/makerspace-report"],
            "market_assumptions": "Assumes departments have discretionary lab software budgets.",
            "evidence_status": "partially_validated",
            "evidence_source": "external_research",
        },
    )
    assert ind_res.status_code == 200
    assert len(ind_res.json()["market_opportunities"]) == 2

    # 2. Customer segment analysis
    seg_res = client.post(
        f"/api/v1/ventures/{venture_id}/market/segments",
        headers=headers,
        json={
            "name": "Engineering Makerspace Coordinators",
            "description": "Lab staff managing 5-20 shared 3D printers.",
            "estimated_size": "1,500 university labs",
            "urgency_score": 4,
            "willingness_to_pay": "$300/year per lab",
            "current_alternatives": "Google Forms + sticky notes",
            "evidence_status": "assumption",
            "evidence_source": "founder_assumption",
        },
    )
    assert seg_res.status_code == 201

    # 3. Direct, indirect, and workaround competitors
    for name, ctype, pricing in [
        ("OctoFarm", "direct", "Open-source / self-hosted"),
        ("Google Calendar", "indirect", "Free with Workspace"),
        ("Paper Clipboard", "workaround", "Free"),
    ]:
        c_res = client.post(
            f"/api/v1/ventures/{venture_id}/market/competitors",
            headers=headers,
            json={
                "name": name,
                "competitor_type": ctype,
                "pricing_model": pricing,
                "strengths": "Widely available",
                "weaknesses": "No student queue alerts",
                "evidence_status": "verified",
                "evidence_source": "external_research",
            },
        )
        assert c_res.status_code == 201

    # 4. Bottom-up TAM / SAM / SOM estimation
    sizing_res = client.put(
        f"/api/v1/ventures/{venture_id}/market/sizing",
        headers=headers,
        json={
            "target_population_count": 10000,
            "sam_percentage": "25.00",
            "som_percentage": "4.00",
            "annual_arpu_usd": "300.00",
            "sources_and_assumptions": "10,000 global university labs x $300/yr; 25% English-speaking SAM; 4% 2-yr SOM.",
            "research_sources": ["NCES University Directory"],
            "market_opportunities": "Initial wedge with 100 engineering labs ($30k ARR).",
            "evidence_status": "assumption",
            "evidence_source": "founder_assumption",
        },
    )
    assert sizing_res.status_code == 200
    s_data = sizing_res.json()
    assert float(s_data["tam_usd"]) == 3_000_000.0
    assert float(s_data["sam_usd"]) == 750_000.0
    assert float(s_data["som_usd"]) == 30_000.0

    # Verify Dashboard reflects Market Opportunity, Competitor Landscape & Key Insights
    summary = client.get(f"/api/v1/ventures/{venture_id}", headers=headers).json()["summary"]
    assert summary["competitors_mapped"] == 3
    assert summary["competitors_by_type"] == {"direct": 1, "indirect": 1, "workaround": 1}
    assert summary["market_segments_count"] == 1
    assert summary["market_opportunity"]["tam_usd"] == 3_000_000.0
    assert summary["market_opportunity"]["som_usd"] == 30_000.0
    assert len(summary["key_market_insights"]) >= 2
    assert any(u["area"] == "Market Sizing" for u in summary["unvalidated_assumptions"])


def test_business_model_canvas_all_9_blocks_and_completeness(client: TestClient) -> None:
    headers = _auth_headers(client, "canvas@university.edu", "Arjun")
    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers,
        json={"name": "NoteBridge", "one_liner": "Peer-reviewed study guides for STEM courses."},
    ).json()["id"]

    all_blocks = [
        "customer_segments",
        "value_proposition",
        "channels",
        "customer_relationships",
        "revenue_streams",
        "key_resources",
        "key_activities",
        "key_partners",
        "cost_structure",
    ]

    created_ids = []
    for idx, block in enumerate(all_blocks):
        res = client.post(
            f"/api/v1/ventures/{venture_id}/canvas",
            headers=headers,
            json={
                "block": block,
                "content": f"Initial entry for {block}",
                "evidence_status": "verified" if idx < 3 else "assumption",
                "evidence_source": "customer_interview" if idx < 3 else "founder_assumption",
                "evidence_note": "Logged during planning",
            },
        )
        assert res.status_code == 201
        created_ids.append(res.json()["id"])

    # Edit one canvas item
    patch_res = client.patch(
        f"/api/v1/ventures/{venture_id}/canvas/{created_ids[0]}",
        headers=headers,
        json={"content": "Updated customer segment entry", "evidence_status": "verified"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["content"] == "Updated customer segment entry"

    # Completeness summary: 9/9 blocks = 100%, 6 unvalidated items
    canvas_summary = client.get(
        f"/api/v1/ventures/{venture_id}/canvas/summary", headers=headers
    ).json()
    assert canvas_summary["filled_blocks"] == 9
    assert canvas_summary["completeness_pct"] == 100.0
    assert canvas_summary["unvalidated_items"] == 6
    assert canvas_summary["missing_blocks"] == []

    # Delete one item -> 8/9 blocks
    del_res = client.delete(
        f"/api/v1/ventures/{venture_id}/canvas/{created_ids[-1]}", headers=headers
    )
    assert del_res.status_code == 200
    dashboard = client.get(f"/api/v1/ventures/{venture_id}", headers=headers).json()["summary"]
    assert dashboard["canvas_blocks_filled"] == 8
    assert dashboard["business_model_completeness_pct"] == 88.9


def test_market_and_canvas_enforce_user_isolation(client: TestClient) -> None:
    headers_a = _auth_headers(client, "mkt_a@university.edu", "Owner A")
    headers_b = _auth_headers(client, "mkt_b@university.edu", "Owner B")

    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers_a,
        json={"name": "Private Market Venture", "one_liner": "Isolated market & canvas data."},
    ).json()["id"]

    assert (
        client.get(f"/api/v1/ventures/{venture_id}/market/competitors", headers=headers_b).status_code
        == 404
    )
    assert (
        client.get(f"/api/v1/ventures/{venture_id}/canvas", headers=headers_b).status_code == 404
    )
