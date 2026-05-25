"""Enterprise core orchestration governance tests."""

import os


def test_enterprise_audit_detects_benchmark_leak():
    from config.orion_x_enterprise_core import run_enterprise_orchestration_audit

    os.environ["ORION_X_ENTERPRISE_CORE"] = "true"
    audit = run_enterprise_orchestration_audit(
        topic="federated fraud detection",
        plan="We evaluate using BM25 and MRR on retrieval baselines.",
        ontology_lock={"registry_key": "federated_ml", "mission_ontology": {}},
        ranked_refs=[{"title": "Federated learning for fraud", "summary": "architecture pipeline benchmark f1"}] * 12,
    )
    assert any("benchmark_firewall" in v for v in audit.get("violations", []))


def test_deep_literature_filters_no_insight():
    from integrations.literature.deep_literature_intelligence import filter_shallow_and_noncontributing

    os.environ["ORION_X_ENTERPRISE_CORE"] = "true"
    refs = [
        {
            "title": "Unrelated blockchain governance survey",
            "summary": "A generic overview of distributed ledger policy debates without models.",
        }
    ]
    kept, dropped = filter_shallow_and_noncontributing(
        refs, "privacy-preserving federated fraud detection", min_depth=0.1
    )
    assert len(kept) == 0 or len(dropped) >= 1
