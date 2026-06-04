from api.payload_utils import sanitize_domain_immutability_payload


def test_strips_secondary_and_hybrid_domains():
    raw = {
        "domain_intelligence": {
            "primary_domain": "traffic_safety",
            "secondary_domain": "construction_infrastructure",
            "hybrid_domain": "ml_ops",
            "subdomain": "accident_severity",
            "application_domain": "road_networks",
            "orchestration_domain": "hidden",
        },
        "selected_domains": ["traffic_safety", "ml_ops"],
        "routed_domain_agents": ["traffic_safety", "ml_ops"],
    }
    out = sanitize_domain_immutability_payload(raw)
    di = out["domain_intelligence"]
    assert "secondary_domain" not in di
    assert "hybrid_domain" not in di
    assert "orchestration_domain" not in di
    assert di["primary_domain"] == "traffic_safety"
    assert out["selected_domains"] == ["traffic_safety"]
    assert out["routed_domain_agents"] == ["traffic_safety"]
