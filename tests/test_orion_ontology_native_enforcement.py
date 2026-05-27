from benchmark_lineage import infer_mission_benchmark_ontology
from config.orion_x_benchmark_firewall import classify_benchmark_family
from config.orion_x_domain_registry import DOMAIN_ALIAS_GROUPS, resolve_domain_family
from config.orion_x_ontology_first_execution import build_immutable_ontology_graph
from config.orion_x_problem_native_locks import build_problem_native_lock_bundle, validate_problem_native_lock_bundle
from config.orion_x_scientific_execution_core import build_mission_native_methodology_blueprint


def test_quantum_ml_family_and_benchmark_lock() -> None:
    topic = "Quantum Machine Learning Framework for Complex Pattern Recognition"
    family = classify_benchmark_family(topic)
    assert family == "quantum_ml"

    card = infer_mission_benchmark_ontology(topic)
    assert card["ontology"] == "quantum_ml"
    assert "fidelity" in card["native_metrics"]
    assert "IoU" in card["forbidden_inheritance"]


def test_quantum_ml_blueprint_stays_domain_native() -> None:
    topic = "Quantum Machine Learning Framework for Complex Pattern Recognition"
    blueprint = build_mission_native_methodology_blueprint(topic)
    lower = blueprint.lower()
    phase_lines = "\n".join(line.lower() for line in blueprint.splitlines() if line.startswith("PHASE"))
    assert "variational quantum circuit" in lower
    assert "qubit" in lower
    assert "drone" not in phase_lines
    assert "edge sensor" not in phase_lines
    assert " iou " not in f" {phase_lines} "


def test_immutable_graph_uses_locked_domain_profile() -> None:
    topic = "Quantum Machine Learning Framework for Complex Pattern Recognition"
    ontology_lock = {
        "registry_key": "quantum_ml",
        "benchmark_card": infer_mission_benchmark_ontology(topic),
        "benchmark_routing": {
            "datasets": ["mission-specific quantum benchmark"],
            "metrics": ["fidelity", "circuit depth"],
            "forbidden": ["IoU", "mAP"],
        },
    }
    graph = build_immutable_ontology_graph(topic, ontology_lock, {"mission_native_ontology": "quantum_ml"})
    assert graph["scientific_domain_lock"] == "quantum machine learning"
    assert graph["methodology_family_lock"] == "hybrid quantum-classical learning"
    assert graph["deployment_lineage"]["environment"] == "quantum_hybrid_lab"
    assert graph["benchmark_lineage"]["family"] == "quantum_ml"
    assert graph["scientific_compatibility_family"] == "quantum_information_science"


def test_extended_domain_taxonomy_aliases_resolve_to_canonical_families() -> None:
    assert resolve_domain_family("Precision Oncology Foundation Model for MRI Triage") == "medical_imaging"
    assert resolve_domain_family("Astrophysical Signal Analysis for Gravitational Wave Detection") == "astronomy"
    assert resolve_domain_family("Smart Grid AI for Renewable Energy Forecasting") == "energy_systems"
    assert resolve_domain_family("Autonomous Research Systems for Multimodal Scientific AI") == "multimodal_ai"
    assert resolve_domain_family("Precision Agriculture for Crop Nutrient Monitoring") == "agriculture_food"
    assert resolve_domain_family("AI Contract Analysis for Regulatory Compliance Systems") == "legal_governance"
    assert resolve_domain_family("Government Decision Intelligence for Legislative Analytics") == "government_policy"
    assert resolve_domain_family("Real-Time Battlefield Sensor Fusion Systems") == "defense_systems"
    assert resolve_domain_family("Autonomous Maritime Navigation for Marine Traffic Intelligence") == "ocean_marine"
    assert resolve_domain_family("Geological Risk Forecasting for Subsurface Mapping Systems") == "geology_mining"
    assert resolve_domain_family("Structural Health Monitoring for Smart City Infrastructure") == "construction_infrastructure"
    assert resolve_domain_family("Adaptive Retail Demand Forecasting Systems") == "retail_business"
    assert resolve_domain_family("Deepfake Detection for Real-Time Streaming Intelligence") == "media_creative"
    assert resolve_domain_family("Sports Biomechanics Performance Intelligence") == "sports_human_performance"
    assert resolve_domain_family("Federated Telecom Resource Optimization") == "telecom_systems"
    assert resolve_domain_family("Human-Centered Cognitive Workload Intelligence") == "human_systems"
    assert resolve_domain_family("Autonomous AI-Based Underground Tunnel Stability Prediction System") == "construction_infrastructure"
    assert resolve_domain_family("Geomechanical Tunnel Deformation Risk Modeling for Underground Excavation") == "construction_infrastructure"


def test_domain_alias_groups_expand_toward_hundred_keywords() -> None:
    assert len(DOMAIN_ALIAS_GROUPS["construction_infrastructure"]) >= 100
    assert len(DOMAIN_ALIAS_GROUPS["legal_governance"]) >= 100
    assert len(DOMAIN_ALIAS_GROUPS["agriculture_food"]) >= 100


def test_new_domain_benchmark_cards_stay_family_isolated() -> None:
    telecom = infer_mission_benchmark_ontology("Federated Telecom Resource Optimization")
    assert telecom["ontology"] == "telecom_systems"
    assert "throughput" in telecom["native_metrics"]
    assert "IoU" in telecom["forbidden_inheritance"]

    legal = infer_mission_benchmark_ontology("AI-Augmented Judicial Decision Intelligence")
    assert legal["ontology"] == "legal_governance"
    assert "citation accuracy" in legal["native_metrics"]
    assert "mission success rate" in legal["forbidden_inheritance"]


def test_problem_native_lock_bundle_captures_gap_and_signature() -> None:
    topic = "Precision Agriculture for Crop Nutrient Monitoring"
    ontology_lock = {
        "registry_key": "agriculture_food",
        "benchmark_card": infer_mission_benchmark_ontology(topic),
    }
    graph = build_immutable_ontology_graph(
        topic,
        ontology_lock,
        {"mission_native_ontology": "agriculture_food"},
        constraints="Edge devices must tolerate seasonal field noise.",
        goals="Improve crop nutrient optimization under sensor instability.",
        gap_dossier="Current systems fail under seasonal variability and nutrient-sensor drift across farms.",
        failure_memory={
            "match_count": 1,
            "signature_codes": ["methodology_hard_fail:generic_ml_lifecycle_scaffold"],
            "blocked_terms": ["finalize dataset", "train model"],
        },
    )
    assert graph["problem_statement_lock"]["resolved"] is True
    assert "crop nutrient" in graph["problem_statement_lock"]["statement"].lower()
    assert "seasonal variability" in graph["scientific_gap_lock"]["summary"].lower()
    assert graph["benchmark_family_lock"]["family"] == "agriculture_food"
    assert graph["deployment_family_lock"]["family"] == "field_and_agri_operations"
    assert graph["methodology_signature_lock"]["methodology_signature"]
    assert "finalize dataset" in graph["failure_memory_lock"]["blocked_terms"]
    assert validate_problem_native_lock_bundle(graph) == []


def test_problem_native_lock_bundle_detects_repeated_methodology_signatures() -> None:
    topic = "Federated Telecom Resource Optimization"
    bundle = build_problem_native_lock_bundle(
        topic,
        ontology_lock={
            "registry_key": "telecom_systems",
            "benchmark_card": infer_mission_benchmark_ontology(topic),
            "immutable_ontology_graph": {
                "benchmark_lineage": {"family": "telecom_systems", "allowed_metrics": ["throughput"]},
                "deployment_lineage": {"environment": "ran_core_and_edge_telecom_operations", "constraints": ["sla"]},
                "operational_environment": "telecom_network_operations",
                "infrastructure_assumptions": ["ran_core_edge_stack"],
                "compute_constraints": ["network_control_compute_budget"],
            },
        },
        goals="Reduce congestion under QoS constraints.",
        gap_dossier="Existing methods fail under traffic surges and handoff instability.",
    )
    sig = bundle["methodology_signature_lock"]["methodology_signature"]
    repeated = build_problem_native_lock_bundle(
        topic,
        ontology_lock={
            "registry_key": "telecom_systems",
            "benchmark_card": infer_mission_benchmark_ontology(topic),
            "immutable_ontology_graph": {
                "benchmark_lineage": {"family": "telecom_systems", "allowed_metrics": ["throughput"]},
                "deployment_lineage": {"environment": "ran_core_and_edge_telecom_operations", "constraints": ["sla"]},
                "operational_environment": "telecom_network_operations",
                "infrastructure_assumptions": ["ran_core_edge_stack"],
                "compute_constraints": ["network_control_compute_budget"],
            },
        },
        goals="Reduce congestion under QoS constraints.",
        gap_dossier="Existing methods fail under traffic surges and handoff instability.",
        failure_memory={
            "matches": [
                {
                    "score": 0.91,
                    "metadata": {
                        "memory_kind": "orion_methodology_signature",
                        "signature_code": f"methodology_signature:{sig}",
                        "methodology_signature": sig,
                        "registry_key": "retail_business",
                        "topic": "Adaptive Retail Demand Forecasting Systems",
                    },
                }
            ]
        },
    )
    violations = validate_problem_native_lock_bundle(repeated)
    assert "problem_native_lock:repeated_methodology_signature_detected" in violations


def test_domain_native_blueprint_smoke_matrix() -> None:
    matrix = [
        (
            "Quantum Machine Learning Framework for Complex Pattern Recognition",
            "quantum_ml",
            ("variational quantum", "qubit"),
            ("drone", "iou"),
        ),
        (
            "Clinical lesion segmentation with radiology review",
            "medical_imaging",
            ("lesion", "radiology"),
            ("bm25", "telecom"),
        ),
        (
            "Adaptive Cyber Threat Propagation Analysis",
            "cybersecurity",
            ("threat", "attack"),
            ("dice", "crop"),
        ),
        (
            "Precision Agriculture for Crop Nutrient Monitoring",
            "agriculture_food",
            ("crop", "nutrient"),
            ("radiology", "quantum fidelity"),
        ),
        (
            "Federated Telecom Resource Optimization",
            "telecom_systems",
            ("telecom", "qos"),
            ("lesion", "scaffold"),
        ),
        (
            "AI-Augmented Judicial Decision Intelligence",
            "legal_governance",
            ("legal", "compliance"),
            ("battlefield", "crop yield"),
        ),
        (
            "Real-Time Battlefield Sensor Fusion Systems",
            "defense_systems",
            ("battlefield", "sensor fusion"),
            ("retail", "pathology"),
        ),
        (
            "Adaptive Retail Demand Forecasting Systems",
            "retail_business",
            ("retail", "demand"),
            ("quantum fidelity", "lesion"),
        ),
    ]
    for topic, family, must_have, forbidden in matrix:
        blueprint = build_mission_native_methodology_blueprint(topic, {"registry_key": family})
        lower = blueprint.lower()
        phase_lines = "\n".join(line.lower() for line in blueprint.splitlines() if line.startswith("PHASE"))
        for token in must_have:
            assert token in lower
        for token in forbidden:
            assert f" {token} " not in f" {phase_lines} "
