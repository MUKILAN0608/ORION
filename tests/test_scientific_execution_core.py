"""Scientific execution core — methodology, literature, clustering validators."""

import os


def test_generic_methodology_hard_fail():
    from config.orion_x_scientific_execution_core import detect_generic_methodology_violations

    v = detect_generic_methodology_violations(
        "Step 1: finalize dataset\nStep 2: train model\nStep 3: validate model\nStep 4: deploy system"
    )
    assert any("methodology_hard_fail" in x for x in v)


def test_forbidden_cluster_hard_fail():
    from config.orion_x_scientific_execution_core import audit_cluster_labels_hard

    audit = audit_cluster_labels_hard(["qipsr_embedding_cluster", "Smart Systems Analytics"])
    assert not audit["passed"]
    assert audit["violations"]


def test_mission_native_blueprint_not_generic():
    from config.orion_x_scientific_execution_core import build_mission_native_methodology_blueprint

    block = build_mission_native_methodology_blueprint(
        "federated banking fraud detection",
        {"registry_key": "federated_ml"},
    )
    assert "OPERATIONAL EXECUTION PHASES" in block
    assert "PHASE 1 — finalize dataset" not in block
    assert "secure aggregation" in block.lower() or "PHASE" in block


def test_generic_methodology_validator_uses_problem_and_failure_locks():
    from config.orion_x_scientific_execution_core import detect_generic_methodology_violations

    ontology_lock = {
        "registry_key": "telecom_systems",
        "immutable_ontology_graph": {
            "problem_statement_lock": {
                "statement": "Federated telecom resource optimization for QoS-critical congestion control.",
                "problem_tokens": ["telecom", "resource", "optimization", "congestion"],
            },
            "scientific_gap_lock": {
                "summary": "Existing methods fail under traffic surges and handoff instability.",
                "gap_tokens": ["traffic", "surges", "handoff", "instability"],
            },
            "failure_memory_lock": {
                "blocked_terms": ["finalize dataset"],
                "repeated_methodology_signatures": [{"registry_key": "retail_business"}],
            },
        },
    }
    violations = detect_generic_methodology_violations(
        "Step 1: finalize dataset. Use a universal optimization pipeline with generic deployment.",
        ontology_lock,
    )
    assert "methodology_hard_fail:previous_failure_term:finalize dataset" in violations
    assert "methodology_hard_fail:repeated_methodology_signature" in violations


def test_blueprint_reflects_problem_and_gap_locks():
    from config.orion_x_scientific_execution_core import build_mission_native_methodology_blueprint

    block = build_mission_native_methodology_blueprint(
        "Precision Agriculture for Crop Nutrient Monitoring",
        {
            "registry_key": "agriculture_food",
            "immutable_ontology_graph": {
                "problem_statement_lock": {
                    "statement": "Precision agriculture for crop nutrient monitoring under seasonal field noise."
                },
                "scientific_gap_lock": {
                    "summary": "Current systems fail under nutrient-sensor drift and seasonal variability."
                },
                "benchmark_family_lock": {"family": "agriculture_food"},
                "deployment_family_lock": {"family": "field_and_agri_operations"},
                "failure_memory_lock": {"blocked_terms": ["train model"]},
            },
        },
    )
    lower = block.lower()
    assert "problem statement lock" in lower
    assert "scientific gap lock" in lower
    assert "seasonal variability" in lower
    assert "train model" in lower


def test_ontology_native_clustering_backend():
    from semantic_engine.literature_methodology_qipsr import (
        analyze_literature_methodologies,
        ontology_native_clustering_enabled,
    )

    os.environ["ORION_X_ONTOLOGY_NATIVE_CLUSTERING"] = "true"
    refs = [
        {
            "title": "Federated learning for fraud detection with secure aggregation",
            "abstract": "We propose a federated GNN with encrypted gradients and AUROC evaluation on banking transactions.",
        },
        {
            "title": "Privacy-preserving fraud analytics across banks",
            "abstract": "Client partitioning and secure aggregation for fraud recall under non-IID data.",
        },
    ]
    bundle = analyze_literature_methodologies("federated fraud detection", refs)
    assert bundle.get("backend") == "ontology_native_clustering"
    labels = [c.get("label") for c in bundle.get("clusters") or []]
    assert labels
    assert not any("qipsr_embedding" in (l or "").lower() for l in labels)


def test_phase_transition_blocks_retrieval_when_gap_phase_missing():
    from config.orion_x_scientific_execution_core import assert_phase_transition, initialize_phase_ledger

    ledger = initialize_phase_ledger()
    for phase in (
        "phase_0_previous_failure_memory_validation",
        "phase_1_mission_ontology_lock",
        "phase_2_scientific_domain_lock",
        "phase_3_problem_statement_extraction",
    ):
        ledger[phase]["completed"] = True
        ledger[phase]["status"] = "completed"
    gate = assert_phase_transition(
        "phase_12_literature_retrieval",
        ledger,
        ontology_lock={
            "registry_key": "telecom_systems",
            "immutable_ontology_graph": {
                "problem_statement_lock": {"statement": "Federated telecom congestion control"},
                "scientific_gap_lock": {"summary": ""},
                "benchmark_family_lock": {"family": "telecom_systems"},
                "deployment_family_lock": {"family": "ran_core_and_edge_telecom_operations"},
                "operational_environment_lock": {"environment": "telecom_network_operations"},
                "template_purge_active": True,
                "retrieval_whitelist_active": True,
                "failure_memory_lock": {"resolved": True},
            },
        },
    )
    assert gate["passed"] is False
    assert any("phase_4_scientific_gap_extraction" in v or "scientific_gap_lock_missing" in v for v in gate["violations"])


def test_phase_ledger_audit_detects_missing_final_audit():
    from config.orion_x_scientific_execution_core import EXECUTION_PHASES, audit_phase_ledger, initialize_phase_ledger

    ledger = initialize_phase_ledger()
    for phase in EXECUTION_PHASES[:-1]:
        ledger[phase]["completed"] = True
        ledger[phase]["status"] = "completed"
    audit = audit_phase_ledger(ledger)
    assert audit["passed"] is False
    assert audit["missing"] == ["phase_18_validator_audit"]
