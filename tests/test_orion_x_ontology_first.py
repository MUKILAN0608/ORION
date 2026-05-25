"""Ontology-first immutable execution graph tests."""

import os


def test_immutable_ontology_graph_priority():
    from config.orion_x_ontology_first_execution import (
        attach_immutable_execution_graph,
        build_immutable_ontology_graph,
    )

    os.environ["ORION_X_ONTOLOGY_FIRST_EXECUTION"] = "true"
    lock = attach_immutable_execution_graph(
        {"registry_key": "industrial_phm", "benchmark_routing": {"metrics": ["AUROC", "IoU"]}},
        "industrial surface defect detection with edge deployment",
        {"mission_native_ontology": "industrial_phm"},
    )
    graph = lock["immutable_ontology_graph"]
    assert graph["immutable"] is True
    assert graph["execution_priority"][-1] == "semantic_similarity"
    assert graph["benchmark_lineage"]["family"] in {"industrial_phm", "computer_vision"}


def test_financial_fraud_blocks_retrieval_metrics():
    from config.orion_x_benchmark_firewall import audit_benchmark_firewall, classify_benchmark_family

    family = classify_benchmark_family(
        "federated banking fraud detection with PR-AUC",
        {"registry_key": "federated_ml"},
    )
    assert family == "financial_fraud"
    audit = audit_benchmark_firewall(
        "Primary metrics: BM25 and Recall@k with nDCG reranking.",
        "federated banking fraud detection",
        {"registry_key": "federated_ml"},
    )
    assert audit["benchmark_family"] == "financial_fraud"
    assert not audit["passed"]


def test_graph_financial_risk_methodology_addon():
    from config.orion_x_zero_contamination import domain_methodology_addon

    block = domain_methodology_addon(
        "temporal graph systemic risk contagion between banks",
        None,
    )
    assert "inter-bank graph" in block.lower() or "contagion" in block.lower()
