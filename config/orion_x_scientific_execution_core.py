"""
ORION X — Methodology / literature / clustering failure elimination.
Validator-first, ontology-native execution; permanently blocks generic ML lifecycle output.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

from config.orion_x_domain_registry import UNRESOLVED_DOMAIN, domain_lock_defaults, resolve_domain_family

EXECUTION_PHASES: Tuple[str, ...] = (
    "phase_0_previous_failure_memory_validation",
    "phase_1_mission_ontology_lock",
    "phase_2_scientific_domain_lock",
    "phase_3_problem_statement_extraction",
    "phase_4_scientific_gap_extraction",
    "phase_5_methodology_family_lock",
    "phase_6_benchmark_family_lock",
    "phase_7_deployment_family_lock",
    "phase_8_operational_environment_lock",
    "phase_9_universal_template_purge",
    "phase_10_forbidden_contamination_elimination",
    "phase_11_ontology_compatible_retrieval_whitelist",
    "phase_12_literature_retrieval",
    "phase_13_literature_intelligence_extraction",
    "phase_14_problem_native_methodology_generation",
    "phase_15_benchmark_generation",
    "phase_16_scientific_writing",
    "phase_17_ontology_native_cluster_generation",
    "phase_18_validator_audit",
)

_PRE_RETRIEVAL_PHASES: Tuple[str, ...] = EXECUTION_PHASES[:12]


def initialize_phase_ledger() -> Dict[str, Dict[str, Any]]:
    return {
        phase: {
            "phase": phase,
            "status": "pending",
            "completed": False,
            "artifact": "",
        }
        for phase in EXECUTION_PHASES
    }


def audit_phase_ledger(phase_ledger: Optional[Dict[str, Dict[str, Any]]]) -> Dict[str, Any]:
    ledger = phase_ledger or {}
    completed = [phase for phase in EXECUTION_PHASES if bool((ledger.get(phase) or {}).get("completed"))]
    missing = [phase for phase in EXECUTION_PHASES if phase not in completed]
    skipped: List[str] = []
    for idx, phase in enumerate(completed):
        expected = EXECUTION_PHASES[idx]
        if phase != expected:
            skipped.append(phase)
    return {
        "passed": not missing and not skipped,
        "completed": completed,
        "missing": missing,
        "skipped": skipped,
    }


def assert_phase_transition(
    target_phase: str,
    phase_ledger: Optional[Dict[str, Dict[str, Any]]],
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    violations: List[str] = []
    ledger = phase_ledger or {}
    if target_phase not in EXECUTION_PHASES:
        return {
            "passed": False,
            "violations": [f"execution_phase:unknown_target:{target_phase}"],
            "required_completed": [],
            "halt_recommended": scientific_execution_core_enabled(),
            "hard_fail_non_bypassable": scientific_execution_core_enabled(),
        }
    target_idx = EXECUTION_PHASES.index(target_phase)
    required = list(EXECUTION_PHASES[:target_idx])
    completed = [phase for phase in required if bool((ledger.get(phase) or {}).get("completed"))]
    for phase in required:
        if not bool((ledger.get(phase) or {}).get("completed")):
            violations.append(f"execution_phase:missing_{phase}")
    if target_phase == "phase_12_literature_retrieval":
        graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
        if str(((graph.get("problem_statement_lock") or {}).get("statement")) or "").strip() == "":
            violations.append("execution_phase:phase_3_problem_statement_lock_missing")
        if str(((graph.get("scientific_gap_lock") or {}).get("summary")) or "").strip() == "":
            violations.append("execution_phase:phase_4_scientific_gap_lock_missing")
        if str(((graph.get("benchmark_family_lock") or {}).get("family")) or "").strip() in {"", "unresolved_domain"}:
            violations.append("execution_phase:phase_6_benchmark_family_lock_missing")
        if str(((graph.get("deployment_family_lock") or {}).get("family")) or "").strip() in {"", "unresolved_domain"}:
            violations.append("execution_phase:phase_7_deployment_family_lock_missing")
        if str(((graph.get("operational_environment_lock") or {}).get("environment")) or "").strip() in {"", "unresolved_domain"}:
            violations.append("execution_phase:phase_8_operational_environment_lock_missing")
        if not graph.get("template_purge_active"):
            violations.append("execution_phase:phase_9_template_purge_missing")
        if not graph.get("retrieval_whitelist_active"):
            violations.append("execution_phase:phase_11_retrieval_whitelist_missing")
    passed = not violations
    return {
        "passed": passed,
        "violations": violations,
        "required_completed": completed,
        "halt_recommended": scientific_execution_core_enabled() and not passed,
        "hard_fail_non_bypassable": scientific_execution_core_enabled() and not passed,
    }

_GENERIC_ML_LIFECYCLE = re.compile(
    r"(?:"
    r"finalize\s+(?:the\s+)?dataset|collect\s+(?:the\s+)?dataset|prepare\s+dataset|"
    r"train\s+(?:the\s+)?model|run\s+training|fine[- ]?tun(?:e|ing)\s+pipeline|"
    r"validate\s+(?:the\s+)?model|run\s+validation|run\s+baselines?|implement\s+baselines?|"
    r"package\s+artifacts?|deploy\s+(?:the\s+)?system|deploy\s+(?:the\s+)?model|"
    r"generic\s+(?:ml\s+)?lifecycle|execution\s+roadmap\s*\(exactly\s+7\s+steps\)|"
    r"step\s+\d+\s*:\s*(?:finalize|train|validate|deploy|package)"
    r")\b",
    re.I,
)

_SHALLOW_LITERATURE = re.compile(
    r"(?:"
    r"this\s+paper\s+(?:discusses|presents|explores)|several\s+papers\s+(?:have|show)|"
    r"in\s+recent\s+years|a\s+growing\s+body\s+of\s+work|"
    r"title\s+aggregation|semantic\s+overview|survey\s+writing|"
    r"papers?\s+in\s+this\s+area\s+(?:focus|explore)|"
    r"the\s+literature\s+(?:shows|suggests)\s+that"
    r")",
    re.I,
)

_FORBIDDEN_CLUSTER = re.compile(
    r"(?:"
    r"qipsr_embedding|embedding[- ]?cluster|latent[- ]?vector|"
    r"methodology\s+group\s+\d+|literature\s+cluster|"
    r"smart\s+systems?|advanced\s+analytics|predictive\s+intelligence|"
    r"intelligent\s+monitoring|anomaly\s+ecosystem|generalized\s+ai"
    r")",
    re.I,
)

_DOMAIN_EXECUTION_PROFILES: Dict[str, Dict[str, Any]] = {
    "quantum_ml": {
        "scientific_domain": "quantum machine learning",
        "methodology_family": "hybrid quantum-classical learning",
        "deployment_family": "quantum_hybrid_lab",
        "modality_family": "quantum_state_and_feature_encoding",
        "operational_environment": "nisq_quantum_experimentation",
        "infrastructure_assumptions": ["quantum_simulator", "qpu_or_hardware_proxy", "classical_optimizer"],
        "robustness_constraints": ["noise_robustness", "decoherence_tolerance", "hardware_variance"],
        "optimization_family": "variational_hybrid_optimization",
        "uncertainty_requirements": ["execution_fidelity", "optimization_stability"],
        "hardware_assumptions": ["qubit_budget", "circuit_depth_budget"],
        "evaluation_family": "quantum_ml",
        "forbidden_terms": ["drone", "edge sensor", "routing", "emergency alert", "iou", "map", "dice"],
        "methodology_steps": [
            "Qubit-efficient feature encoding and circuit design under explicit qubit and depth budgets",
            "Variational quantum circuit or quantum-kernel construction with classical parity controls",
            "Hybrid quantum-classical optimization with gradient stabilization and convergence diagnostics",
            "Noise and decoherence robustness evaluation across simulator and hardware-feasible regimes",
            "Quantum resource calibration with fidelity, depth, and execution-cost tradeoff analysis",
            "Benchmark-native evaluation using accuracy, fidelity, convergence stability, and quantum resource utilization",
        ],
    },
    "swarm_robotics": {
        "scientific_domain": "swarm robotics",
        "methodology_family": "decentralized multi-agent coordination",
        "deployment_family": "robotic_field_deployment",
        "modality_family": "multi_agent_state_communication",
        "operational_environment": "cooperative_robotics_operations",
        "infrastructure_assumptions": ["multi_agent_comms", "localization_stack", "sim_to_real_pipeline"],
        "robustness_constraints": ["agent_loss", "gps_denial", "bandwidth_degradation"],
        "optimization_family": "coordination_and_planning_optimization",
        "uncertainty_requirements": ["coordination_stability", "localization_uncertainty"],
        "hardware_assumptions": ["robot_compute_budget", "battery_budget"],
        "evaluation_family": "swarm_robotics",
        "forbidden_terms": ["radiology", "quantum fidelity", "dice", "hausdorff"],
        "methodology_steps": [
            "Mission graph definition for cooperative objectives, agent roles, and communication constraints",
            "Decentralized coordination or MARL policy design under inter-agent communication limits",
            "GPS-denied localization, mapping, and recovery logic under partial observability",
            "Adaptive path planning with collision avoidance and bandwidth-aware coordination",
            "Swarm robustness evaluation under agent loss, delayed communication, and sensor failures",
            "Benchmark-native evaluation using success rate, coordination efficiency, path cost, and communication overhead",
        ],
    },
    "robotics": {
        "scientific_domain": "robotics",
        "methodology_family": "control-and-perception robotics",
        "deployment_family": "robotic_hardware",
        "modality_family": "control_state_perception",
        "operational_environment": "robotic_operation",
        "infrastructure_assumptions": ["simulator", "controller_stack", "hardware_in_loop"],
        "robustness_constraints": ["safety", "state_estimation_drift", "actuation_noise"],
        "optimization_family": "control_optimization",
        "uncertainty_requirements": ["trajectory_uncertainty", "safety_margin"],
        "hardware_assumptions": ["actuator_limits", "real_time_control_budget"],
        "evaluation_family": "robotics",
        "forbidden_terms": ["bm25", "dice", "quantum fidelity"],
        "methodology_steps": [
            "Task and control objective formalization with robot kinematic and sensing assumptions",
            "Perception or state-estimation module design aligned to the robot modality stack",
            "Planning or control policy construction with safety and latency constraints",
            "Hardware-in-the-loop or sim-to-real validation with recovery and fallback policies",
            "Stress testing under actuator noise, localization drift, and environment perturbations",
            "Evaluation using task success, trajectory error, safety violations, and runtime feasibility",
        ],
    },
    "medical_imaging": {
        "scientific_domain": "medical imaging",
        "methodology_family": "diagnostic imaging analysis",
        "deployment_family": "clinical_decision_support",
        "modality_family": "radiology_or_pathology_imaging",
        "operational_environment": "clinical_workflow",
        "infrastructure_assumptions": ["pacs_or_image_archive", "clinical_review_loop"],
        "robustness_constraints": ["site_shift", "annotation_noise", "calibration_drift"],
        "optimization_family": "clinical_imaging_optimization",
        "uncertainty_requirements": ["diagnostic_calibration", "reader_confidence_support"],
        "hardware_assumptions": ["clinical_gpu_or_workstation"],
        "evaluation_family": "medical_imaging",
        "forbidden_terms": ["bm25", "dpr", "drone", "quantum fidelity"],
        "methodology_steps": [
            "Clinical task formalization with modality-specific acquisition and labeling constraints",
            "Representation learning or boundary modeling aligned to lesion, organ, or pathology structure",
            "Calibration-aware diagnostic or segmentation inference with uncertainty reporting",
            "Workflow integration for radiology or pathology review, including explainability outputs",
            "Site-shift, annotation-noise, and subgroup robustness evaluation",
            "Benchmark-native evaluation using Dice/Hausdorff/AUROC and clinically relevant calibration metrics",
        ],
    },
    "face_recognition": {
        "scientific_domain": "face recognition",
        "methodology_family": "biometric identity verification",
        "deployment_family": "identity_security_deployment",
        "modality_family": "face_image_biometrics",
        "operational_environment": "identity_verification_operations",
        "infrastructure_assumptions": ["face_capture_pipeline", "identity_matching_system"],
        "robustness_constraints": ["pose_shift", "spoof_risk", "lighting_shift"],
        "optimization_family": "biometric_embedding_optimization",
        "uncertainty_requirements": ["verification_threshold_calibration"],
        "hardware_assumptions": ["edge_or_server_face_inference_budget"],
        "evaluation_family": "face_recognition",
        "forbidden_terms": ["bm25", "iou", "quantum fidelity"],
        "methodology_steps": [
            "Identity verification objective definition with FAR/FRR operating constraints",
            "Face representation learning aligned to matching and open-set verification",
            "Spoof-resistance and calibration controls for deployment-grade identity thresholds",
            "Cross-pose, cross-lighting, and demographic robustness evaluation",
            "Operational identity-matching workflow and latency analysis",
            "Evaluation using TAR@FAR, Rank-1, EER, and deployment latency where mission-native",
        ],
    },
    "biometric_attendance": {
        "scientific_domain": "biometric attendance",
        "methodology_family": "attendance verification",
        "deployment_family": "attendance_edge_or_access_control",
        "modality_family": "face_or_biometric_attendance_streams",
        "operational_environment": "attendance_operations",
        "infrastructure_assumptions": ["attendance_capture_pipeline", "identity_enrollment_system"],
        "robustness_constraints": ["spoof_risk", "pose_shift", "latency_budget"],
        "optimization_family": "attendance_verification_optimization",
        "uncertainty_requirements": ["false_accept_false_reject_calibration"],
        "hardware_assumptions": ["attendance_terminal_budget"],
        "evaluation_family": "biometric_attendance",
        "forbidden_terms": ["bm25", "iou", "forecast rmse"],
        "methodology_steps": [
            "Attendance-verification objective lock with enrollment and throughput constraints",
            "Biometric representation and liveness-gating design aligned to attendance conditions",
            "Threshold optimization for false accept and false reject tradeoffs",
            "Pose, lighting, spoof, and latency robustness evaluation",
            "Terminal or access-control deployment feasibility analysis",
            "Evaluation using TAR@FAR, EER, false accept rate, and latency p99",
        ],
    },
    "biometric_spoofing": {
        "scientific_domain": "biometric anti-spoofing",
        "methodology_family": "presentation attack detection",
        "deployment_family": "biometric_security_deployment",
        "modality_family": "face_and_liveness_signals",
        "operational_environment": "biometric_security_operations",
        "infrastructure_assumptions": ["visible_ir_depth_capture_if_available"],
        "robustness_constraints": ["cross_attack_generalization", "lighting_shift", "sensor_shift"],
        "optimization_family": "anti_spoofing_optimization",
        "uncertainty_requirements": ["attack_confidence_calibration"],
        "hardware_assumptions": ["biometric_terminal_budget"],
        "evaluation_family": "biometric_spoofing",
        "forbidden_terms": ["bm25", "iou", "quantum fidelity"],
        "methodology_steps": [
            "Presentation-attack taxonomy lock with threat and sensor assumptions",
            "Anti-spoofing representation design using texture, temporal, or depth cues",
            "Optimization for cross-attack generalization and calibration",
            "Cross-dataset and lighting robustness evaluation",
            "Sensor-aware deployment analysis for biometric terminals",
            "Evaluation using ACER, APCER, BPCER, HTER, and AUC",
        ],
    },
    "industrial_phm": {
        "scientific_domain": "industrial AI and predictive maintenance",
        "methodology_family": "industrial anomaly and defect modeling",
        "deployment_family": "manufacturing_line_deployment",
        "modality_family": "industrial_visual_or_sensor_streams",
        "operational_environment": "industrial_operations",
        "infrastructure_assumptions": ["production_line_systems", "operator_review_loop"],
        "robustness_constraints": ["sku_shift", "sensor_noise", "lighting_variation"],
        "optimization_family": "anomaly_and_defect_optimization",
        "uncertainty_requirements": ["alarm_calibration", "operator_escalation"],
        "hardware_assumptions": ["line_side_compute_budget"],
        "evaluation_family": "industrial_phm",
        "forbidden_terms": ["bm25", "weatherbench", "graph contagion"],
        "methodology_steps": [
            "Industrial objective definition with failure taxonomy, product-line scope, and operator constraints",
            "Texture or sensor representation learning for defect localization or predictive maintenance signals",
            "Anomaly scoring and calibration logic aligned to false-alarm and missed-defect costs",
            "Domain adaptation across product lines, shifts, and acquisition conditions",
            "Explainability and triage outputs for operator review and maintenance actionability",
            "Evaluation using AUROC, F1, localization accuracy, false-alarm rate, and deployment latency",
        ],
    },
    "cybersecurity": {
        "scientific_domain": "cybersecurity",
        "methodology_family": "attack and anomaly intelligence",
        "deployment_family": "security_operations",
        "modality_family": "network_and_system_telemetry",
        "operational_environment": "security_monitoring",
        "infrastructure_assumptions": ["siem_or_log_pipeline", "threat_response_hooks"],
        "robustness_constraints": ["adversarial_behavior", "concept_drift", "false_positive_control"],
        "optimization_family": "threat_detection_optimization",
        "uncertainty_requirements": ["risk_calibration", "analyst_triage_confidence"],
        "hardware_assumptions": ["soc_latency_budget"],
        "evaluation_family": "cybersecurity",
        "forbidden_terms": ["dice", "radiology", "quantum fidelity"],
        "methodology_steps": [
            "Threat model formalization with attack surfaces, telemetry assumptions, and response goals",
            "Feature or graph construction for attack propagation, anomaly scoring, or threat prioritization",
            "Adversarially aware optimization and calibration aligned to analyst triage cost",
            "Temporal drift and attack-family robustness evaluation with false-positive controls",
            "Operational integration into security monitoring and escalation workflows",
            "Evaluation using F1, ROC-AUC, MCC, precision/recall, and attack-family slices",
        ],
    },
    "federated_ml": {
        "scientific_domain": "federated learning",
        "methodology_family": "distributed privacy-preserving optimization",
        "deployment_family": "cross_institution_federation",
        "modality_family": "multi_client_model_updates",
        "operational_environment": "federated_operations",
        "infrastructure_assumptions": ["client_population", "secure_aggregation", "central_coordinator"],
        "robustness_constraints": ["non_iid_clients", "client_dropout", "privacy_attack_surface"],
        "optimization_family": "federated_optimization",
        "uncertainty_requirements": ["client_drift_detection", "privacy_budget_tracking"],
        "hardware_assumptions": ["heterogeneous_client_compute"],
        "evaluation_family": "federated_ml",
        "forbidden_terms": ["dice", "iou", "bm25"],
        "methodology_steps": [
            "Federation topology and privacy objective definition with client heterogeneity constraints",
            "Secure aggregation and robust client-update processing under non-IID data",
            "Optimization strategy for drift-aware, communication-efficient aggregation",
            "Privacy budget and adversarial-client resilience evaluation",
            "Cross-client deployment monitoring and rollback logic",
            "Evaluation using task-native predictive metrics plus communication, privacy, and client-drift robustness metrics",
        ],
    },
    "financial_fraud": {
        "scientific_domain": "financial fraud detection",
        "methodology_family": "fraud-risk scoring",
        "deployment_family": "financial_decision_support",
        "modality_family": "transactional_and_behavioral_streams",
        "operational_environment": "financial_operations",
        "infrastructure_assumptions": ["transaction_pipeline", "alert_review_workflow"],
        "robustness_constraints": ["class_imbalance", "concept_drift", "threshold_stability"],
        "optimization_family": "risk_scoring_optimization",
        "uncertainty_requirements": ["score_calibration", "alert_confidence"],
        "hardware_assumptions": ["low_latency_scoring_budget"],
        "evaluation_family": "financial_fraud",
        "forbidden_terms": ["iou", "dice", "drone", "hausdorff"],
        "methodology_steps": [
            "Fraud scenario and alerting objective definition with temporal and regulatory constraints",
            "Transaction, entity, or session representation learning aligned to fraud patterns",
            "Class-imbalance-aware optimization with calibrated risk thresholds",
            "Temporal drift, fraud-pattern shift, and false-positive robustness testing",
            "Operational alert review integration and escalation policy analysis",
            "Evaluation using AUROC, PR-AUC, MCC, fraud recall, and false-positive rate",
        ],
    },
    "graph_financial_risk": {
        "scientific_domain": "graph financial risk modeling",
        "methodology_family": "temporal graph contagion modeling",
        "deployment_family": "financial_risk_monitoring",
        "modality_family": "temporal_financial_graphs",
        "operational_environment": "systemic_risk_operations",
        "infrastructure_assumptions": ["interbank_graph_data", "regulatory_reporting_pipeline"],
        "robustness_constraints": ["regime_shift", "graph_drift", "stress_scenario_stability"],
        "optimization_family": "graph_risk_optimization",
        "uncertainty_requirements": ["risk_calibration", "stress_confidence"],
        "hardware_assumptions": ["graph_training_compute_budget"],
        "evaluation_family": "graph_financial_risk",
        "forbidden_terms": ["iou", "dice", "robot localization"],
        "methodology_steps": [
            "Financial graph construction with temporal edges, entities, and contagion assumptions",
            "Graph representation learning aligned to volatility, contagion, and systemic-risk objectives",
            "Stress-scenario simulation and drift-aware graph optimization",
            "Uncertainty-aware risk calibration for threshold and policy sensitivity analysis",
            "Regulatory reporting and audit-trace integration for deployed scoring",
            "Evaluation using AUROC, PR-AUC, contagion-risk fidelity, and stress-scenario robustness",
        ],
    },
    "bioinformatics": {
        "scientific_domain": "bioinformatics",
        "methodology_family": "biological sequence and structure modeling",
        "deployment_family": "scientific_analysis_pipeline",
        "modality_family": "sequence_structure_bio_data",
        "operational_environment": "computational_biology",
        "infrastructure_assumptions": ["assay_data", "domain_split_controls"],
        "robustness_constraints": ["homology_leakage", "assay_shift", "label_noise"],
        "optimization_family": "biological_model_optimization",
        "uncertainty_requirements": ["assay_confidence", "uncertainty_estimation"],
        "hardware_assumptions": ["scientific_compute_cluster"],
        "evaluation_family": "bioinformatics",
        "forbidden_terms": ["iou", "dice", "bm25"],
        "methodology_steps": [
            "Biological task definition with assay, sequence, or structure constraints",
            "Representation design for sequence, structure, or molecular context",
            "Optimization under homolog leakage controls and assay-specific validation",
            "Robustness testing across families, assays, and distribution shift",
            "Scientific interpretability for motifs, structure, or pathway relevance",
            "Evaluation using AUROC, F1, correlation, calibration, and assay-native metrics",
        ],
    },
    "astronomy": {
        "scientific_domain": "astronomy",
        "methodology_family": "astronomical signal and event modeling",
        "deployment_family": "observational_science_pipeline",
        "modality_family": "astronomical_imaging_and_time_series",
        "operational_environment": "astronomical_observation",
        "infrastructure_assumptions": ["telescope_or_survey_pipeline"],
        "robustness_constraints": ["instrument_shift", "rare_event_imbalance", "observation_noise"],
        "optimization_family": "astronomical_signal_optimization",
        "uncertainty_requirements": ["event_confidence", "calibration"],
        "hardware_assumptions": ["survey_compute_budget"],
        "evaluation_family": "astronomy",
        "forbidden_terms": ["bm25", "dice", "drone"],
        "methodology_steps": [
            "Observation task definition with instrument, cadence, and rare-event assumptions",
            "Astronomical signal representation from image, spectrum, or temporal survey data",
            "Optimization under class imbalance, observation noise, and calibration constraints",
            "Rare-event and cross-instrument robustness evaluation",
            "Scientific interpretability aligned to cataloging or physical-event analysis",
            "Evaluation using accuracy, AUROC, event recall, calibration, and photometric error metrics",
        ],
    },
    "nlp": {
        "scientific_domain": "natural language processing",
        "methodology_family": "language understanding and generation",
        "deployment_family": "language_service_or_analysis",
        "modality_family": "text_language",
        "operational_environment": "language_processing",
        "infrastructure_assumptions": ["text_corpus", "contamination_audit"],
        "robustness_constraints": ["domain_shift", "hallucination_risk", "contamination_leakage"],
        "optimization_family": "language_model_optimization",
        "uncertainty_requirements": ["calibration", "abstention_or_hallucination_control"],
        "hardware_assumptions": ["language_model_compute_budget"],
        "evaluation_family": "nlp",
        "forbidden_terms": ["iou", "dice", "forecast horizon", "quantum fidelity"],
        "methodology_steps": [
            "Task formalization with label space, corpus provenance, and contamination controls",
            "Representation and context-window strategy aligned to the NLP task family",
            "Optimization and alignment design matched to classification, extraction, or generation needs",
            "Robustness evaluation under domain shift, long-context stress, and hallucination risk",
            "Interpretability or error-taxonomy analysis for language failure modes",
            "Evaluation using task-native NLP metrics only, with calibration and contamination audits",
        ],
    },
    "computer_vision": {
        "scientific_domain": "computer vision",
        "methodology_family": "visual representation and perception",
        "deployment_family": "vision_analysis_or_deployment",
        "modality_family": "image_video",
        "operational_environment": "vision_operation",
        "infrastructure_assumptions": ["visual_dataset_pipeline"],
        "robustness_constraints": ["domain_shift", "calibration", "occlusion", "sensor_noise"],
        "optimization_family": "vision_model_optimization",
        "uncertainty_requirements": ["prediction_calibration"],
        "hardware_assumptions": ["vision_training_compute_budget"],
        "evaluation_family": "computer_vision",
        "forbidden_terms": ["bm25", "dpr", "mrr", "ndcg"],
        "methodology_steps": [
            "Visual task and data protocol definition with benchmark and annotation assumptions",
            "Representation learning and architecture design matched to classification, detection, or segmentation",
            "Optimization with calibration, augmentation, and compute-aware tradeoff controls",
            "OOD, corruption, and subgroup robustness evaluation",
            "Deployment analysis only when mission-native hardware or latency constraints exist",
            "Benchmark-native evaluation using vision metrics aligned to the actual task family",
        ],
    },
    "audio_sensing": {
        "scientific_domain": "audio sensing",
        "methodology_family": "acoustic event and signal modeling",
        "deployment_family": "acoustic_monitoring",
        "modality_family": "audio_temporal_spectrogram",
        "operational_environment": "acoustic_operations",
        "infrastructure_assumptions": ["audio_capture_pipeline"],
        "robustness_constraints": ["noise_robustness", "domain_shift", "false_alarm_control"],
        "optimization_family": "acoustic_model_optimization",
        "uncertainty_requirements": ["event_confidence", "calibration"],
        "hardware_assumptions": ["audio_inference_budget"],
        "evaluation_family": "audio_sensing",
        "forbidden_terms": ["bm25", "dice", "forecasting metrics"],
        "methodology_steps": [
            "Acoustic mission formalization with event definitions and capture assumptions",
            "Spectrogram or waveform representation strategy with temporal context controls",
            "Optimization under imbalance, noise robustness, and calibration constraints",
            "Deployment-aware buffering and latency analysis when mission-native",
            "Environmental and sensor-shift robustness testing",
            "Evaluation using event F1, AUROC, false-alarm rate, latency, and calibration diagnostics",
        ],
    },
    "networking": {
        "scientific_domain": "networking",
        "methodology_family": "network optimization and traffic intelligence",
        "deployment_family": "network_operations",
        "modality_family": "network_topology_and_traffic",
        "operational_environment": "network_operations",
        "infrastructure_assumptions": ["topology_model", "traffic_or_control_plane_data"],
        "robustness_constraints": ["congestion", "failure_resilience", "fairness"],
        "optimization_family": "network_control_optimization",
        "uncertainty_requirements": ["traffic_uncertainty", "risk_aware_control"],
        "hardware_assumptions": ["network_device_budget"],
        "evaluation_family": "networking",
        "forbidden_terms": ["dice", "bm25", "quantum fidelity"],
        "methodology_steps": [
            "Topology and operational objective lock with routing or control assumptions",
            "Traffic or state representation design matched to network optimization goals",
            "Optimization and policy logic for throughput, latency, or fairness objectives",
            "Failure, congestion, and topology-shift stress testing",
            "Deployment reasoning for controller or device-level rollout",
            "Evaluation using throughput, latency, packet loss, fairness, and resource efficiency",
        ],
    },
    "edge_ai": {
        "scientific_domain": "edge AI",
        "methodology_family": "resource-constrained deployment optimization",
        "deployment_family": "edge_deployment",
        "modality_family": "mission_native_edge_modality",
        "operational_environment": "edge_operations",
        "infrastructure_assumptions": ["edge_hardware", "memory_and_power_budget"],
        "robustness_constraints": ["compute_budget", "latency_budget", "power_variance"],
        "optimization_family": "compression_and_inference_optimization",
        "uncertainty_requirements": ["deployment_calibration", "runtime_stability"],
        "hardware_assumptions": ["edge_accelerator_or_cpu_budget"],
        "evaluation_family": "edge_ai",
        "forbidden_terms": ["bm25", "bleu", "dice"],
        "methodology_steps": [
            "Mission-native deployment objective lock with explicit hardware and SLO assumptions",
            "Model compression, quantization, or distillation strategy tied to the actual task family",
            "Runtime optimization for memory, throughput, and latency budgets",
            "Robustness evaluation under power, temperature, and edge-device variability",
            "Fallback and monitoring strategy for degraded on-device execution",
            "Evaluation using latency p50/p99, throughput, memory, power, and predictive-quality deltas",
        ],
    },
    "reinforcement_learning": {
        "scientific_domain": "reinforcement learning",
        "methodology_family": "sequential decision optimization",
        "deployment_family": "simulation_or_control_loop",
        "modality_family": "state_action_reward",
        "operational_environment": "sequential_decision_system",
        "infrastructure_assumptions": ["environment_simulator", "policy_rollout_engine"],
        "robustness_constraints": ["seed_variance", "reward_instability", "policy_safety"],
        "optimization_family": "policy_optimization",
        "uncertainty_requirements": ["return_variance", "policy_stability"],
        "hardware_assumptions": ["rollout_compute_budget"],
        "evaluation_family": "reinforcement_learning",
        "forbidden_terms": ["dice", "bm25", "hausdorff"],
        "methodology_steps": [
            "Sequential decision problem definition with explicit state, action, reward, and safety constraints",
            "Environment and policy class construction with baseline parity controls",
            "Policy optimization and exploration design with variance monitoring",
            "Robustness evaluation across seeds, environment shifts, and safety-critical failures",
            "Ablation of reward shaping, exploration, and architecture assumptions",
            "Evaluation using episode return, success rate, sample efficiency, and policy stability",
        ],
    },
    "materials_science": {
        "scientific_domain": "materials science",
        "methodology_family": "materials property modeling",
        "deployment_family": "scientific_discovery_pipeline",
        "modality_family": "composition_structure_material_features",
        "operational_environment": "materials_discovery",
        "infrastructure_assumptions": ["simulation_or_experimental_materials_data"],
        "robustness_constraints": ["extrapolation", "domain_shift", "uncertainty"],
        "optimization_family": "scientific_regression_optimization",
        "uncertainty_requirements": ["property_uncertainty", "calibration"],
        "hardware_assumptions": ["scientific_compute_budget"],
        "evaluation_family": "materials_science",
        "forbidden_terms": ["iou", "bm25", "drone"],
        "methodology_steps": [
            "Materials objective definition with composition, structure, and property constraints",
            "Representation design for crystals, molecules, or microstructures",
            "Optimization under extrapolation and uncertainty-aware validation",
            "Cross-composition or cross-family robustness evaluation",
            "Scientific interpretability aligned to material mechanisms",
            "Evaluation using MAE/RMSE/R2, uncertainty, and extrapolation robustness",
        ],
    },
    "scientific_computing": {
        "scientific_domain": "scientific computing",
        "methodology_family": "numerical simulation and surrogate modeling",
        "deployment_family": "scientific_compute_pipeline",
        "modality_family": "simulation_state_and_mesh",
        "operational_environment": "numerical_simulation",
        "infrastructure_assumptions": ["solver_stack", "simulation_data_pipeline"],
        "robustness_constraints": ["numerical_stability", "resolution_shift", "runtime_budget"],
        "optimization_family": "numerical_surrogate_optimization",
        "uncertainty_requirements": ["simulation_error_bounds", "stability_confidence"],
        "hardware_assumptions": ["hpc_or_scientific_compute_budget"],
        "evaluation_family": "scientific_computing",
        "forbidden_terms": ["bm25", "iou", "bleu"],
        "methodology_steps": [
            "Scientific system formalization with governing equations or simulation assumptions",
            "State, mesh, or surrogate representation design aligned to the numerical task",
            "Optimization with stability, convergence, and runtime controls",
            "Resolution-shift and boundary-condition robustness evaluation",
            "Error-analysis and physics-consistency validation",
            "Evaluation using relative error, stability, convergence, runtime, and memory",
        ],
    },
    "chemistry": {
        "scientific_domain": "chemistry",
        "methodology_family": "molecular and reaction modeling",
        "deployment_family": "scientific_analysis_pipeline",
        "modality_family": "molecular_graph_and_sequence",
        "operational_environment": "chemical_modeling",
        "infrastructure_assumptions": ["assay_or_reaction_data"],
        "robustness_constraints": ["scaffold_shift", "assay_shift", "uncertainty"],
        "optimization_family": "molecular_optimization",
        "uncertainty_requirements": ["property_uncertainty", "calibration"],
        "hardware_assumptions": ["scientific_compute_budget"],
        "evaluation_family": "chemistry",
        "forbidden_terms": ["iou", "bm25", "drone"],
        "methodology_steps": [
            "Chemical task definition with assay, scaffold, or reaction-family constraints",
            "Molecular representation design for graph, sequence, or descriptor spaces",
            "Optimization with scaffold-leakage and assay-validity controls",
            "Robustness evaluation across chemistries, scaffolds, and assay domains",
            "Scientific interpretability for molecular or reaction mechanisms",
            "Evaluation using MAE/RMSE/AUROC, uncertainty, and scaffold-robustness metrics",
        ],
    },
    "physics": {
        "scientific_domain": "physics",
        "methodology_family": "physics-aware modeling and simulation",
        "deployment_family": "scientific_simulation_pipeline",
        "modality_family": "physical_state_or_measurement",
        "operational_environment": "physics_modeling",
        "infrastructure_assumptions": ["simulation_or_measurement_pipeline"],
        "robustness_constraints": ["stability", "conservation", "regime_shift"],
        "optimization_family": "physics_constrained_optimization",
        "uncertainty_requirements": ["simulation_uncertainty", "measurement_uncertainty"],
        "hardware_assumptions": ["scientific_compute_budget"],
        "evaluation_family": "physics",
        "forbidden_terms": ["bm25", "iou", "dice"],
        "methodology_steps": [
            "Physical system formalization with governing constraints and measurement assumptions",
            "Representation and solver or surrogate design respecting physical structure",
            "Optimization under stability, conservation, and identifiability constraints",
            "Regime-shift and parameter-sensitivity robustness analysis",
            "Physics-consistency auditing and failure-mode diagnosis",
            "Evaluation using relative error, conservation error, stability, fidelity, and runtime",
        ],
    },
    "neuroscience": {
        "scientific_domain": "neuroscience",
        "methodology_family": "brain-signal and neural decoding",
        "deployment_family": "scientific_or_clinical_analysis",
        "modality_family": "brain_signal_or_neural_recording",
        "operational_environment": "neuroscience_analysis",
        "infrastructure_assumptions": ["subject_session_data"],
        "robustness_constraints": ["subject_shift", "noise", "calibration"],
        "optimization_family": "neural_decoding_optimization",
        "uncertainty_requirements": ["subject_confidence", "calibration"],
        "hardware_assumptions": ["signal_processing_compute_budget"],
        "evaluation_family": "neuroscience",
        "forbidden_terms": ["bm25", "iou", "drone"],
        "methodology_steps": [
            "Neuroscience task formalization with subject, session, and recording constraints",
            "Signal representation or neural decoding architecture design aligned to modality specifics",
            "Optimization under noise, subject variability, and calibration constraints",
            "Cross-subject and cross-session robustness evaluation",
            "Interpretability aligned to neural or cognitive hypotheses",
            "Evaluation using accuracy, correlation, AUROC, calibration, and latency where applicable",
        ],
    },
    "climate_systems": {
        "scientific_domain": "climate and earth systems",
        "methodology_family": "temporal geophysical modeling",
        "deployment_family": "environmental_forecasting",
        "modality_family": "spatiotemporal_earth_systems",
        "operational_environment": "earth_system_analysis",
        "infrastructure_assumptions": ["reanalysis_or_sensor_streams", "forecast_pipeline"],
        "robustness_constraints": ["regime_shift", "rare_event_stress", "temporal_leakage_control"],
        "optimization_family": "temporal_forecasting_optimization",
        "uncertainty_requirements": ["forecast_uncertainty", "calibration"],
        "hardware_assumptions": ["forecast_compute_budget"],
        "evaluation_family": "forecasting",
        "forbidden_terms": ["bm25", "iou", "bleu"],
        "methodology_steps": [
            "Earth-system objective lock with temporal horizon, regime, and data-source constraints",
            "Spatiotemporal representation design for covariates, lags, and physical priors",
            "Optimization with leakage-safe windows and horizon-aware calibration",
            "Rare-event and regime-shift robustness evaluation",
            "Operational forecast update and uncertainty communication design",
            "Evaluation using RMSE, MAE, MAPE, NSE/CRPS, and temporal robustness metrics",
        ],
    },
    "multimodal_ai": {
        "scientific_domain": "multimodal AI",
        "methodology_family": "cross-modal fusion and reasoning",
        "deployment_family": "mission_native_fusion_deployment",
        "modality_family": "cross_modal",
        "operational_environment": "multimodal_analysis",
        "infrastructure_assumptions": ["multiple_modalities", "fusion_pipeline"],
        "robustness_constraints": ["missing_modality", "cross_modal_shift", "calibration"],
        "optimization_family": "fusion_optimization",
        "uncertainty_requirements": ["cross_modal_confidence", "calibration"],
        "hardware_assumptions": ["fusion_compute_budget"],
        "evaluation_family": "multimodal_ai",
        "forbidden_terms": ["generic ai", "smart systems"],
        "methodology_steps": [
            "Multimodal objective lock with explicit modality roles and alignment assumptions",
            "Per-modality representation learning and fusion architecture design",
            "Optimization under missing-modality and cross-modal consistency constraints",
            "Robustness evaluation for modality dropout, misalignment, and domain shift",
            "Deployment reasoning for fusion latency and compute tradeoffs only if mission-native",
            "Evaluation using task-native metrics plus missing-modality and calibration diagnostics",
        ],
    },
    "agriculture_food": {
        "scientific_domain": "agriculture and food systems",
        "methodology_family": "agro-environmental sensing and decision intelligence",
        "deployment_family": "field_and_agri_operations",
        "modality_family": "sensor_imagery_tabular_temporal",
        "operational_environment": "farm_and_food_operations",
        "infrastructure_assumptions": ["field_sensors", "farm_equipment", "seasonal_data_pipeline"],
        "robustness_constraints": ["seasonal_shift", "weather_variation", "sensor_dropout"],
        "optimization_family": "yield_and_resource_optimization",
        "uncertainty_requirements": ["forecast_uncertainty", "risk_calibration"],
        "hardware_assumptions": ["field_or_edge_compute_budget"],
        "evaluation_family": "agriculture_food",
        "forbidden_terms": ["generic iot", "bm25", "battlefield", "telecom handoff"],
        "methodology_steps": [
            "Mission lock around crop, livestock, aquaculture, or food objective with season and geography constraints",
            "Agronomic signal design over imagery, sensor streams, soil or phenotyping features, and operational logs",
            "Optimization for yield, disease, irrigation, nutrient, or logistics decisions under field realism",
            "Robustness analysis across seasonality, weather shifts, sensor failure, and farm-to-farm variation",
            "Deployment reasoning for greenhouse, field, dairy, warehouse, or supply-chain operations only when mission-native",
            "Evaluation using yield, disease, water-use, quality, latency, and operational risk metrics only",
        ],
    },
    "legal_governance": {
        "scientific_domain": "legal intelligence",
        "methodology_family": "document-grounded legal reasoning and compliance analysis",
        "deployment_family": "legal_review_and_compliance_support",
        "modality_family": "document_knowledge_graph",
        "operational_environment": "legal_and_regulatory_operations",
        "infrastructure_assumptions": ["case_law_corpus", "statute_and_contract_pipeline"],
        "robustness_constraints": ["jurisdiction_shift", "citation_grounding", "hallucination_control"],
        "optimization_family": "evidence_grounded_reasoning_optimization",
        "uncertainty_requirements": ["confidence_calibration", "traceability"],
        "hardware_assumptions": ["document_reasoning_compute_budget"],
        "evaluation_family": "legal_governance",
        "forbidden_terms": ["generic nlp", "iou", "drone coordination", "recommender system"],
        "methodology_steps": [
            "Lock the legal task to contract, compliance, judicial, constitutional, tax, or rights reasoning scope",
            "Construct citation-grounded representations over statutes, precedents, clauses, and regulatory entities",
            "Optimize retrieval, reasoning, and extraction with explicit evidence and jurisdiction constraints",
            "Stress test across jurisdiction drift, ambiguous clauses, missing citations, and temporal policy changes",
            "Deploy with mandatory human-review, audit trails, and provenance-preserving outputs",
            "Evaluate using citation accuracy, compliance accuracy, grounding, calibration, and review efficiency metrics",
        ],
    },
    "government_policy": {
        "scientific_domain": "government and policy intelligence",
        "methodology_family": "public-sector decision and policy analysis",
        "deployment_family": "public_service_and_policy_support",
        "modality_family": "document_tabular_temporal_knowledge_graph",
        "operational_environment": "public_governance_operations",
        "infrastructure_assumptions": ["public_records_pipeline", "policy_simulation_inputs"],
        "robustness_constraints": ["policy_shift", "equity_constraints", "auditability"],
        "optimization_family": "policy_decision_optimization",
        "uncertainty_requirements": ["scenario_uncertainty", "confidence_calibration"],
        "hardware_assumptions": ["public_sector_compute_budget"],
        "evaluation_family": "government_policy",
        "forbidden_terms": ["generic nlp", "iou", "robot navigation", "retail recommendation"],
        "methodology_steps": [
            "Formalize the mission around policy forecasting, civic intelligence, governance analytics, or public decision support",
            "Integrate statutes, public records, demographic or operational indicators, and scenario inputs into policy-aware representations",
            "Optimize for public-service objectives under fairness, accountability, and administrative feasibility constraints",
            "Evaluate robustness under policy revisions, data incompleteness, demographic shift, and adversarial misuse",
            "Deploy with human-governance checkpoints and transparent scenario documentation",
            "Evaluate using policy accuracy, scenario quality, fairness, calibration, and operational impact metrics",
        ],
    },
    "defense_systems": {
        "scientific_domain": "defense and strategic systems",
        "methodology_family": "mission-aware threat analysis and tactical coordination",
        "deployment_family": "defense_command_control_and_autonomy",
        "modality_family": "multi_sensor_temporal_graph",
        "operational_environment": "contested_mission_environment",
        "infrastructure_assumptions": ["mission_sensors", "secure_command_stack", "simulation_or_live_ops_pipeline"],
        "robustness_constraints": ["adversarial_deception", "communications_denial", "sensor_loss"],
        "optimization_family": "tactical_resource_and_decision_optimization",
        "uncertainty_requirements": ["threat_uncertainty", "decision_confidence"],
        "hardware_assumptions": ["mission_compute_budget"],
        "evaluation_family": "defense_systems",
        "forbidden_terms": ["generic robotics", "bm25", "retail recommendation", "smart home iot"],
        "methodology_steps": [
            "Lock the objective to battlefield sensing, tactical decision support, surveillance, logistics, or strategic threat analysis",
            "Build mission representations over multi-sensor streams, threat graphs, communications state, and command constraints",
            "Optimize detection, fusion, coordination, or guidance under contested and time-critical operating conditions",
            "Stress test adversarial interference, denied communications, false positives, and mission degradation paths",
            "Deploy with secure command-and-control interfaces and human authorization boundaries where required",
            "Evaluate using mission success, detection quality, latency, resilience, coordination quality, and resource metrics",
        ],
    },
    "ocean_marine": {
        "scientific_domain": "oceanography and marine systems",
        "methodology_family": "marine sensing, forecasting, and maritime autonomy",
        "deployment_family": "marine_monitoring_and_maritime_operations",
        "modality_family": "sonar_sensor_geospatial_temporal",
        "operational_environment": "marine_and_coastal_operations",
        "infrastructure_assumptions": ["ocean_sensors", "maritime_platforms", "geospatial_pipeline"],
        "robustness_constraints": ["harsh_conditions", "sensor_noise", "communication_limits"],
        "optimization_family": "marine_route_and_environment_optimization",
        "uncertainty_requirements": ["forecast_uncertainty", "detection_confidence"],
        "hardware_assumptions": ["marine_compute_budget"],
        "evaluation_family": "ocean_marine",
        "forbidden_terms": ["generic iot", "bm25", "court case prediction", "telecom handoff"],
        "methodology_steps": [
            "Lock the marine objective to ecosystem monitoring, navigation, pollution, fisheries, port, or threat analysis scope",
            "Model oceanographic, sonar, vessel, and coastal signals with geospatial and temporal structure preserved",
            "Optimize detection, forecasting, navigation, or resource planning under maritime operational constraints",
            "Stress test salinity, currents, weather, sensor degradation, and intermittent communications",
            "Deploy to ships, ports, AUVs, coastal stations, or marine digital twins only when mission-native",
            "Evaluate using forecast error, detection quality, route efficiency, environmental impact, and latency metrics",
        ],
    },
    "geology_mining": {
        "scientific_domain": "geology, mining, and earth systems",
        "methodology_family": "geospatial subsurface analysis and hazard intelligence",
        "deployment_family": "earth_observation_and_resource_operations",
        "modality_family": "geospatial_sensor_temporal_simulation",
        "operational_environment": "subsurface_and_earth_system_operations",
        "infrastructure_assumptions": ["survey_pipeline", "remote_sensing_stack", "simulation_or_mapping_tools"],
        "robustness_constraints": ["measurement_noise", "rare_hazard_events", "site_shift"],
        "optimization_family": "hazard_and_resource_optimization",
        "uncertainty_requirements": ["spatial_uncertainty", "forecast_confidence"],
        "hardware_assumptions": ["geospatial_compute_budget"],
        "evaluation_family": "geology_mining",
        "forbidden_terms": ["generic cv", "bm25", "sports coaching", "chatbot benchmark"],
        "methodology_steps": [
            "Lock the mission to exploration, seismic forecasting, resource extraction, terrain safety, or subsurface mapping",
            "Integrate remote sensing, seismic, geospatial, and geological simulation signals into site-aware representations",
            "Optimize hazard, exploration, extraction, or monitoring decisions under geological realism and safety constraints",
            "Stress test regime shifts, sparse labels, sensor noise, and catastrophic event tails",
            "Deploy through survey workflows, digital twins, field robotics, or operator planning loops only when mission-native",
            "Evaluate using spatial error, hazard recall, forecast calibration, extraction efficiency, and safety metrics",
        ],
    },
    "construction_infrastructure": {
        "scientific_domain": "construction and smart infrastructure",
        "methodology_family": "asset lifecycle monitoring and infrastructure risk intelligence",
        "deployment_family": "built_environment_operations",
        "modality_family": "sensor_geospatial_vision_temporal",
        "operational_environment": "construction_and_infrastructure_operations",
        "infrastructure_assumptions": ["bim_or_digital_twin_stack", "asset_monitoring_pipeline"],
        "robustness_constraints": ["sensor_dropout", "long_horizon_degradation", "safety_critical_failures"],
        "optimization_family": "lifecycle_and_maintenance_optimization",
        "uncertainty_requirements": ["risk_uncertainty", "failure_probability_estimation"],
        "hardware_assumptions": ["monitoring_compute_budget"],
        "evaluation_family": "construction_infrastructure",
        "forbidden_terms": ["generic iot", "bm25", "genomic sequence", "retail recommendation"],
        "methodology_steps": [
            "Lock the objective to structural monitoring, urban planning, construction safety, inspection, or lifecycle forecasting",
            "Build asset-aware representations from BIM, sensor streams, inspections, geospatial layers, and maintenance history",
            "Optimize maintenance, safety, inspection, or planning decisions under lifecycle and code constraints",
            "Stress test sensor outages, delayed maintenance labels, disaster scenarios, and asset aging",
            "Deploy via digital twins, field inspection systems, city operations, or construction workflows only when mission-native",
            "Evaluate using risk prediction, fault detection, maintenance efficiency, safety, and response-time metrics",
        ],
    },
    "retail_business": {
        "scientific_domain": "retail and business intelligence",
        "methodology_family": "commerce forecasting, personalization, and operational optimization",
        "deployment_family": "retail_and_commerce_operations",
        "modality_family": "transaction_tabular_graph_temporal",
        "operational_environment": "retail_supply_and_customer_operations",
        "infrastructure_assumptions": ["catalog_and_transaction_pipeline", "inventory_and_fulfillment_stack"],
        "robustness_constraints": ["demand_shift", "fraud", "cold_start"],
        "optimization_family": "demand_pricing_and_logistics_optimization",
        "uncertainty_requirements": ["demand_uncertainty", "customer_risk_calibration"],
        "hardware_assumptions": ["commerce_compute_budget"],
        "evaluation_family": "retail_business",
        "forbidden_terms": ["recommendation-only", "battlefield", "iou", "quantum circuit"],
        "methodology_steps": [
            "Lock the mission to demand, inventory, pricing, fraud, marketing, logistics, or customer intelligence objectives",
            "Represent customer, product, store, and supply signals with temporal and omnichannel structure preserved",
            "Optimize forecasting, recommendation, segmentation, fraud, or checkout decisions under business constraints",
            "Stress test seasonality, promotion shifts, sparse-customer regimes, fraud attacks, and supply disruptions",
            "Deploy across e-commerce, stores, warehouses, or digital twins only when mission-native",
            "Evaluate using demand error, uplift, conversion, fraud precision-recall, latency, and supply metrics",
        ],
    },
    "media_creative": {
        "scientific_domain": "media, creative, and entertainment systems",
        "methodology_family": "content generation, moderation, personalization, and audience intelligence",
        "deployment_family": "media_production_and_distribution",
        "modality_family": "multimedia_multimodal",
        "operational_environment": "media_and_entertainment_operations",
        "infrastructure_assumptions": ["content_pipeline", "streaming_or_platform_stack"],
        "robustness_constraints": ["content_safety", "distribution_shift", "rights_constraints"],
        "optimization_family": "content_quality_and_audience_optimization",
        "uncertainty_requirements": ["moderation_confidence", "generation_confidence"],
        "hardware_assumptions": ["media_compute_budget"],
        "evaluation_family": "media_creative",
        "forbidden_terms": ["generic cv", "generic nlp", "geological survey", "telecom routing"],
        "methodology_steps": [
            "Lock the objective to recommendation, moderation, generation, streaming, journalism, gaming, or audience analysis",
            "Model text, audio, video, engagement, and production signals with modality-specific structure preserved",
            "Optimize generation, moderation, recommendation, or streaming decisions under safety, quality, and rights constraints",
            "Stress test manipulation, deepfakes, platform abuse, distribution shifts, and multimodal misalignment",
            "Deploy through creative tools, streaming systems, moderation workflows, or production pipelines only when mission-native",
            "Evaluate using quality, moderation precision-recall, audience metrics, latency, and content-safety outcomes",
        ],
    },
    "sports_human_performance": {
        "scientific_domain": "sports, fitness, and human performance",
        "methodology_family": "athlete sensing, biomechanics, coaching, and recovery intelligence",
        "deployment_family": "human_performance_operations",
        "modality_family": "wearable_vision_sensor_temporal",
        "operational_environment": "sports_and_rehabilitation_operations",
        "infrastructure_assumptions": ["wearables", "video_or_biomechanics_pipeline", "coach_feedback_loop"],
        "robustness_constraints": ["subject_variation", "injury_rare_events", "sensor_dropout"],
        "optimization_family": "performance_and_recovery_optimization",
        "uncertainty_requirements": ["injury_risk_uncertainty", "performance_confidence"],
        "hardware_assumptions": ["wearable_or_edge_compute_budget"],
        "evaluation_family": "sports_human_performance",
        "forbidden_terms": ["generic healthcare", "bm25", "battlefield", "smart grid"],
        "methodology_steps": [
            "Lock the objective to performance, injury risk, monitoring, coaching, biomechanics, recovery, or stadium analytics",
            "Represent athlete, team, wearable, motion, and contextual signals with subject-aware normalization",
            "Optimize coaching, prediction, rehabilitation, or tactical decisions under human-performance constraints",
            "Stress test cross-athlete variation, fatigue, sparse injury labels, and sensor failure",
            "Deploy through coaching tools, rehab systems, wearables, or stadium analytics only when mission-native",
            "Evaluate using performance gain, injury recall, biomechanics error, recovery calibration, and response-time metrics",
        ],
    },
    "telecom_systems": {
        "scientific_domain": "telecommunications systems",
        "methodology_family": "spectrum, QoS, traffic, and network orchestration intelligence",
        "deployment_family": "ran_core_and_edge_telecom_operations",
        "modality_family": "network_topology_temporal_control",
        "operational_environment": "telecom_network_operations",
        "infrastructure_assumptions": ["ran_core_edge_stack", "traffic_telemetry_pipeline"],
        "robustness_constraints": ["traffic_surges", "handoff_failures", "fault_propagation"],
        "optimization_family": "resource_qos_and_congestion_optimization",
        "uncertainty_requirements": ["traffic_uncertainty", "failure_probability_estimation"],
        "hardware_assumptions": ["network_control_compute_budget"],
        "evaluation_family": "telecom_systems",
        "forbidden_terms": ["networking-only", "bm25", "dice", "judicial analytics"],
        "methodology_steps": [
            "Lock the mission to telecom traffic, spectrum, base-station, QoS, congestion, fraud, or orchestration scope",
            "Model topology, spectrum, telemetry, subscriber mobility, and control-plane state with telecom semantics preserved",
            "Optimize allocation, handoff, congestion, routing, or fault mitigation under SLA and QoS constraints",
            "Stress test traffic spikes, radio interference, outages, fraud, and cascading failures",
            "Deploy within RAN, MEC, satellite, or core-network workflows only when mission-native",
            "Evaluate using throughput, latency, packet loss, handoff success, SLA adherence, and reliability metrics",
        ],
    },
    "human_systems": {
        "scientific_domain": "human-centered and sociotechnical systems",
        "methodology_family": "human-in-the-loop behavioral and coordination intelligence",
        "deployment_family": "interactive_human_ai_systems",
        "modality_family": "interaction_tabular_text_sensor_temporal",
        "operational_environment": "human_ai_collaboration_operations",
        "infrastructure_assumptions": ["interaction_logs", "human_feedback_pipeline"],
        "robustness_constraints": ["trust_breakdown", "distribution_shift", "fairness_and_accessibility"],
        "optimization_family": "human_outcome_and_collaboration_optimization",
        "uncertainty_requirements": ["behavioral_uncertainty", "confidence_calibration"],
        "hardware_assumptions": ["interactive_compute_budget"],
        "evaluation_family": "human_systems",
        "forbidden_terms": ["healthcare-only", "generic nlp", "battlefield", "smart grid"],
        "methodology_steps": [
            "Lock the mission to collaboration, trust, attention, cognition, inclusion, safety, or human performance objectives",
            "Represent human interaction, behavior, context, and feedback with human-in-the-loop semantics preserved",
            "Optimize assistance, accessibility, coordination, or decision support under usability and ethics constraints",
            "Stress test trust erosion, demographic variation, accessibility failures, and adaptive behavior shifts",
            "Deploy only with human oversight, intervention pathways, and transparent interface design",
            "Evaluate using human outcome quality, workload reduction, trust calibration, fairness, and safety metrics",
        ],
    },
    "energy_systems": {
        "scientific_domain": "energy systems",
        "methodology_family": "grid forecasting, control, and energy resource optimization",
        "deployment_family": "grid_and_energy_operations",
        "modality_family": "sensor_geospatial_temporal_control",
        "operational_environment": "energy_generation_distribution_and_market_operations",
        "infrastructure_assumptions": ["grid_telemetry", "distributed_energy_resource_stack", "market_or_control_pipeline"],
        "robustness_constraints": ["load_shift", "outage_events", "renewable_variability"],
        "optimization_family": "grid_stability_and_resource_optimization",
        "uncertainty_requirements": ["forecast_uncertainty", "reliability_risk_estimation"],
        "hardware_assumptions": ["energy_control_compute_budget"],
        "evaluation_family": "energy_systems",
        "forbidden_terms": ["forecasting-only", "bm25", "judicial analytics", "sports coaching"],
        "methodology_steps": [
            "Lock the mission to smart grid, renewable forecasting, utility optimization, energy markets, or energy infrastructure scope",
            "Represent load, generation, storage, topology, weather, and market signals with grid semantics preserved",
            "Optimize dispatch, forecasting, fault mitigation, pricing, or resource allocation under reliability constraints",
            "Stress test renewable intermittency, outages, peak demand, and communication failures",
            "Deploy across control rooms, DER orchestration, utility monitoring, or market operations only when mission-native",
            "Evaluate using forecast error, reliability, stability, restoration time, cost, and utilization metrics",
        ],
    },
    "retrieval": {
        "scientific_domain": "information retrieval",
        "methodology_family": "ranking and retrieval",
        "deployment_family": "search_or_knowledge_access",
        "modality_family": "query_document",
        "operational_environment": "retrieval_operations",
        "infrastructure_assumptions": ["indexing_pipeline", "query_serving_stack"],
        "robustness_constraints": ["query_drift", "poisoned_documents", "latency_budget"],
        "optimization_family": "retrieval_optimization",
        "uncertainty_requirements": ["ranking_confidence"],
        "hardware_assumptions": ["index_serving_budget"],
        "evaluation_family": "retrieval",
        "forbidden_terms": ["dice", "iou", "hausdorff"],
        "methodology_steps": [
            "Ontology-locked corpus and query schema definition",
            "Retriever and reranker design aligned to mission-specific ranking objectives",
            "Index construction and refresh policy with drift controls",
            "Adversarial query and corpus contamination robustness evaluation",
            "Serving-time latency and throughput analysis",
            "Evaluation using Recall@k, MRR, nDCG, and reranking quality only",
        ],
    },
    "forecasting": {
        "scientific_domain": "forecasting",
        "methodology_family": "temporal forecasting",
        "deployment_family": "forecast_service",
        "modality_family": "temporal_series",
        "operational_environment": "forecast_operations",
        "infrastructure_assumptions": ["time_series_data_pipeline"],
        "robustness_constraints": ["temporal_leakage", "regime_shift", "rare_event_stress"],
        "optimization_family": "forecasting_optimization",
        "uncertainty_requirements": ["forecast_uncertainty", "calibration"],
        "hardware_assumptions": ["forecast_compute_budget"],
        "evaluation_family": "forecasting",
        "forbidden_terms": ["iou", "dice", "bm25", "bleu"],
        "methodology_steps": [
            "Temporal mission formalization with horizon, covariate, and leakage constraints",
            "Lag, regime, and representation design aligned to the forecast target",
            "Optimization with rolling-origin or chronological validation controls",
            "Rare-event and regime-shift stress testing with calibration",
            "Operational update cadence and forecast communication design",
            "Evaluation using RMSE, MAE, MAPE, and temporal robustness metrics only",
        ],
    },
}


def resolve_domain_execution_profile(
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    family = resolve_domain_family(topic, ontology_lock)
    profile = dict(_DOMAIN_EXECUTION_PROFILES.get(family) or {})
    if not profile:
        return {
            "family": UNRESOLVED_DOMAIN,
            "scientific_domain": UNRESOLVED_DOMAIN,
            "methodology_family": UNRESOLVED_DOMAIN,
            "deployment_family": UNRESOLVED_DOMAIN,
            "modality_family": UNRESOLVED_DOMAIN,
            "operational_environment": UNRESOLVED_DOMAIN,
            "infrastructure_assumptions": [],
            "robustness_constraints": [],
            "optimization_family": UNRESOLVED_DOMAIN,
            "uncertainty_requirements": [],
            "hardware_assumptions": [],
            "evaluation_family": UNRESOLVED_DOMAIN,
            **domain_lock_defaults(UNRESOLVED_DOMAIN),
            "forbidden_terms": [],
            "methodology_steps": [],
            "resolved": False,
        }
    profile.update({k: v for k, v in domain_lock_defaults(family).items() if k not in profile})
    profile["family"] = family
    profile["resolved"] = True
    return profile


def scientific_execution_core_enabled() -> bool:
    val = os.getenv("ORION_X_SCIENTIFIC_EXECUTION_CORE", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_zero_contamination import zero_contamination_enabled

        return zero_contamination_enabled()
    except ImportError:
        return True


def ontology_native_clustering_enabled() -> bool:
    val = os.getenv("ORION_X_ONTOLOGY_NATIVE_CLUSTERING", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    return scientific_execution_core_enabled()


def _lock_tokens_present(tokens: List[str], text: str, *, min_hits: int = 1) -> bool:
    lower = (text or "").lower()
    hits = sum(1 for token in list(tokens or [])[:10] if token and token.lower() in lower)
    return hits >= min_hits


def detect_generic_methodology_violations(
    text: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> List[str]:
    """Hard methodology validator — non-bypassable when core enabled."""
    if not text or len(text) < 40:
        return []
    violations: List[str] = []
    lock = ontology_lock or {}
    graph = (lock.get("immutable_ontology_graph") or {}) if isinstance(lock, dict) else {}
    hits = list(_GENERIC_ML_LIFECYCLE.finditer(text))
    if len(hits) >= 2:
        violations.append("methodology_hard_fail:generic_ml_lifecycle_scaffold")
    if re.search(
        r"step\s+[1-7]\s*:\s*(?:finalize|train|validate|deploy|package|implement\s+baseline)",
        text,
        re.I,
    ):
        violations.append("methodology_hard_fail:generic_roadmap_steps")
    try:
        from config.orion_x_benchmark_firewall import detect_generic_methodology_hard

        violations.extend(detect_generic_methodology_hard(text))
    except ImportError:
        pass
    try:
        from config.orion_x_research_document_quality import detect_generic_methodology_plan

        violations.extend(detect_generic_methodology_plan(text))
    except ImportError:
        pass
    profile = resolve_domain_execution_profile(text, lock if lock else None)
    if profile.get("resolved"):
        lower = text.lower()
        for term in profile.get("forbidden_terms") or []:
            if term.lower() in lower:
                violations.append(f"methodology_hard_fail:forbidden_term:{term}")
    problem_lock = graph.get("problem_statement_lock") or lock.get("problem_statement_lock") or {}
    gap_lock = graph.get("scientific_gap_lock") or lock.get("scientific_gap_lock") or {}
    failure_lock = graph.get("failure_memory_lock") or lock.get("failure_memory_lock") or {}
    blocked_terms = list(failure_lock.get("blocked_terms") or [])[:12]
    for term in blocked_terms:
        s = str(term or "").strip()
        if s and s.lower() in text.lower():
            violations.append(f"methodology_hard_fail:previous_failure_term:{s}")
    if list(failure_lock.get("repeated_methodology_signatures") or []):
        violations.append("methodology_hard_fail:repeated_methodology_signature")
    problem_tokens = list(problem_lock.get("problem_tokens") or [])
    gap_tokens = list(gap_lock.get("gap_tokens") or [])
    if problem_tokens and len(text) > 120 and not _lock_tokens_present(problem_tokens, text, min_hits=1):
        violations.append("methodology_hard_fail:problem_statement_not_reflected")
    if gap_tokens and len(text) > 160 and not _lock_tokens_present(gap_tokens, text, min_hits=1):
        violations.append("methodology_hard_fail:scientific_gap_not_reflected")
    return list(dict.fromkeys(violations))


def audit_literature_intelligence(
    literature_summary: str,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    topic: str = "",
) -> Dict[str, Any]:
    violations: List[str] = []
    summary = literature_summary or ""
    if len(summary) > 200:
        shallow_hits = len(_SHALLOW_LITERATURE.findall(summary))
        if shallow_hits >= 4 and "Scientific Objective" not in summary and "Benchmark Protocol" not in summary:
            violations.append("literature_shallow:semantic_survey_without_depth_schema")
        if summary.lower().count("this paper") >= 6 and "Architecture" not in summary:
            violations.append("literature_shallow:title_aggregation_pattern")
    refs = ranked_refs or []
    if refs:
        try:
            from integrations.literature.deep_literature_intelligence import (
                score_paper_depth,
                paper_contributes_insight,
            )

            shallow = 0
            no_insight = 0
            for ref in refs[:40]:
                if float(ref.get("literature_depth_score") or score_paper_depth(ref)) < 0.18:
                    shallow += 1
                if not paper_contributes_insight(ref, topic):
                    no_insight += 1
            if shallow / max(len(refs), 1) > 0.55:
                violations.append(f"literature_shallow:corpus_depth_{shallow}/{len(refs)}")
            if no_insight / max(len(refs), 1) > 0.45:
                violations.append(f"literature_shallow:no_methodology_deployment_insight_{no_insight}/{len(refs)}")
        except ImportError:
            pass
        try:
            from integrations.literature.deep_literature_intelligence import validate_literature_corpus_depth

            depth_audit = validate_literature_corpus_depth(refs, topic)
            violations.extend(depth_audit.get("violations") or [])
        except ImportError:
            pass
    hard = scientific_execution_core_enabled() and bool(violations)
    try:
        from config.orion_x_benchmark_firewall import zero_contamination_hard_fail_enabled

        hard = hard and zero_contamination_hard_fail_enabled()
    except ImportError:
        pass
    return {
        "passed": not violations,
        "violations": violations[:20],
        "halt_recommended": hard,
    }


def audit_cluster_labels_hard(cluster_labels: Optional[List[str]]) -> Dict[str, Any]:
    violations: List[str] = []
    for lbl in cluster_labels or []:
        s = (lbl or "").strip()
        if not s or len(s) < 10:
            violations.append(f"cluster_forbidden:too_short:{s[:24]}")
            continue
        if _FORBIDDEN_CLUSTER.search(s):
            violations.append(f"cluster_forbidden:latent_or_buzzword:{s[:48]}")
            continue
        try:
            from config.orion_x_master_orchestration import is_forbidden_cluster_label

            if is_forbidden_cluster_label(s):
                violations.append(f"cluster_forbidden:master_rule:{s[:48]}")
        except ImportError:
            pass
    hard = scientific_execution_core_enabled() and bool(violations)
    try:
        from config.orion_x_benchmark_firewall import zero_contamination_hard_fail_enabled

        hard = hard and zero_contamination_hard_fail_enabled()
    except ImportError:
        pass
    return {
        "passed": not violations,
        "violations": violations[:20],
        "halt_recommended": hard,
    }


def build_mission_native_methodology_blueprint(
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> str:
    """Operational methodology steps — never generic ML lifecycle."""
    profile = resolve_domain_execution_profile(topic, ontology_lock)
    if not profile.get("resolved"):
        return (
            "[ORION X — MISSION-NATIVE METHODOLOGY BLUEPRINT (HARD FAIL)]\n"
            "Unresolved scientific domain / methodology family.\n"
            "Purge universal templates, regenerate ontology lock, and derive methodology from mission-native primitives only."
        )
    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    problem_lock = graph.get("problem_statement_lock") or (ontology_lock or {}).get("problem_statement_lock") or {}
    gap_lock = graph.get("scientific_gap_lock") or (ontology_lock or {}).get("scientific_gap_lock") or {}
    bench_lock = graph.get("benchmark_family_lock") or (ontology_lock or {}).get("benchmark_family_lock") or {}
    deploy_lock = graph.get("deployment_family_lock") or (ontology_lock or {}).get("deployment_family_lock") or {}
    failure_lock = graph.get("failure_memory_lock") or (ontology_lock or {}).get("failure_memory_lock") or {}
    steps: List[str] = []
    problem_anchor = str(problem_lock.get("statement") or topic).strip()
    gap_anchor = str(gap_lock.get("summary") or "").strip()
    if problem_anchor:
        steps.append(
            "Problem-native mission formalization anchored to "
            + problem_anchor[:220].rstrip(".")
            + "."
        )
    if gap_anchor:
        gap_tokens = ", ".join(list(gap_lock.get("gap_tokens") or [])[:5])
        if gap_tokens:
            steps.append(
                f"Scientific-gap targeting around {gap_tokens} under {profile.get('operational_environment')} constraints"
            )
        else:
            steps.append("Scientific-gap targeting aligned to the locked deployment and robustness constraints")
    steps.extend(list(profile.get("methodology_steps") or []))
    deduped_steps: List[str] = []
    seen_steps = set()
    for step in steps:
        norm = re.sub(r"\s+", " ", str(step or "").strip().lower())
        if not norm or norm in seen_steps:
            continue
        seen_steps.add(norm)
        deduped_steps.append(str(step).strip())
    lines = [
        "[ORION X — MISSION-NATIVE METHODOLOGY BLUEPRINT (MANDATORY)]",
        "FORBIDDEN: finalize dataset → train model → validate → deploy.",
        "",
        f"SCIENTIFIC DOMAIN LOCK: {profile.get('scientific_domain')}",
        f"PROBLEM STATEMENT LOCK: {problem_anchor[:260] if problem_anchor else 'unresolved_problem_statement'}",
        f"SCIENTIFIC GAP LOCK: {gap_anchor[:260] if gap_anchor else 'gap_pending_from_literature'}",
        f"METHODOLOGY FAMILY LOCK: {profile.get('methodology_family')}",
        f"DEPLOYMENT FAMILY LOCK: {deploy_lock.get('family') or profile.get('deployment_family')}",
        f"EVALUATION FAMILY LOCK: {bench_lock.get('family') or profile.get('evaluation_family')}",
        f"OPERATIONAL ENVIRONMENT: {profile.get('operational_environment')}",
        f"INFRASTRUCTURE ASSUMPTIONS: {', '.join(profile.get('infrastructure_assumptions') or [])}",
        f"ROBUSTNESS CONSTRAINTS: {', '.join(profile.get('robustness_constraints') or [])}",
        f"HARDWARE ASSUMPTIONS: {', '.join(profile.get('hardware_assumptions') or [])}",
        f"PREVIOUS FAILURE TERMS TO AVOID: {', '.join(list(failure_lock.get('blocked_terms') or [])[:8]) or 'none'}",
        "",
        "OPERATIONAL EXECUTION PHASES:",
    ]
    for i, step in enumerate(deduped_steps[:10], 1):
        lines.append(f"PHASE {i} — {step}")
    return "\n".join(lines).strip()


def mission_native_methodology_binding_block(
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> str:
    if not scientific_execution_core_enabled():
        return ""
    return build_mission_native_methodology_blueprint(topic, ontology_lock)


def execution_phase_contract_block(topic: str, ontology_lock: Optional[Dict[str, Any]] = None) -> str:
    if not scientific_execution_core_enabled():
        return ""
    profile = resolve_domain_execution_profile(topic, ontology_lock)
    domain = profile.get("scientific_domain", "unresolved_domain")
    return (
        "[ORION X — IMMUTABLE EXECUTION ORDER]\n"
        f"SCIENTIFIC DOMAIN LOCK: {domain}\n"
        "PHASE 0 — Previous-Failure Memory Validation\n"
        "PHASE 1 — Mission Ontology Lock\n"
        "PHASE 2 — Scientific Domain Lock\n"
        "PHASE 3 — Problem Statement Extraction\n"
        "PHASE 4 — Scientific Gap Extraction\n"
        "PHASE 5 — Methodology Family Lock\n"
        "PHASE 6 — Benchmark Family Lock\n"
        "PHASE 7 — Deployment Family Lock\n"
        "PHASE 8 — Operational Environment Lock\n"
        "PHASE 9 — Universal Template Purge\n"
        "PHASE 10 — Forbidden Contamination Elimination\n"
        "PHASE 11 — Ontology-Compatible Retrieval Whitelist\n"
        "PHASE 12 — Literature Retrieval\n"
        "PHASE 13 — Literature Intelligence Extraction\n"
        "PHASE 14 — Problem-Native Methodology Generation\n"
        "PHASE 15 — Benchmark Generation\n"
        "PHASE 16 — Scientific Writing\n"
        "PHASE 17 — Ontology-Native Cluster Generation\n"
        "PHASE 18 — Validator Audit"
    )


def assert_phases_before_literature_retrieval(
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
    phase_ledger: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Validate retrieval prerequisites without requiring phase 11 twice.

    This gate runs immediately before phase 11 is marked complete in the
    pipeline, so the phase ledger should only be required through phase 10
    here. Phase-11-specific graph locks are still validated below.
    """
    violations: List[str] = []
    profile = resolve_domain_execution_profile(topic, ontology_lock)
    if not ontology_lock or not str(ontology_lock.get("registry_key") or "").strip():
        violations.append("execution_phase:phase_1_mission_ontology_lock_missing")
    family = str(profile.get("family") or "unknown")
    if not profile.get("resolved"):
        violations.append("execution_phase:phase_2_scientific_domain_unresolved")
        violations.append("execution_phase:phase_5_methodology_family_unresolved")
        violations.append("execution_phase:phase_6_benchmark_family_unresolved")
    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    if scientific_execution_core_enabled() and not graph.get("immutable"):
        violations.append("execution_phase:phase_1_immutable_graph_missing")
    if scientific_execution_core_enabled() and str((graph.get("scientific_domain_lock") or "")).strip() in {"", "unresolved_domain"}:
        violations.append("execution_phase:phase_2_scientific_domain_lock_missing")
    if scientific_execution_core_enabled() and str(((graph.get("problem_statement_lock") or {}).get("statement")) or "").strip() == "":
        violations.append("execution_phase:phase_3_problem_statement_lock_missing")
    if scientific_execution_core_enabled() and str(((graph.get("scientific_gap_lock") or {}).get("summary")) or "").strip() == "":
        violations.append("execution_phase:phase_4_scientific_gap_lock_missing")
    if scientific_execution_core_enabled() and str((graph.get("methodology_family_lock") or "")).strip() in {"", "unresolved_domain"}:
        violations.append("execution_phase:phase_5_methodology_family_lock_missing")
    bench = graph.get("benchmark_lineage") or {}
    if scientific_execution_core_enabled() and str(bench.get("family") or "").strip() in {"", "unresolved_domain"}:
        violations.append("execution_phase:phase_6_benchmark_family_missing")
    deploy = graph.get("deployment_lineage") or {}
    if scientific_execution_core_enabled() and str(deploy.get("environment") or "").strip() in {"", "unresolved_domain"}:
        violations.append("execution_phase:phase_7_deployment_family_missing")
    if scientific_execution_core_enabled() and str(((graph.get("operational_environment_lock") or {}).get("environment")) or "").strip() in {"", "unresolved_domain"}:
        violations.append("execution_phase:phase_8_operational_environment_missing")
    if scientific_execution_core_enabled() and not graph.get("template_purge_active"):
        violations.append("execution_phase:phase_9_blueprint_purge_missing")
    if scientific_execution_core_enabled() and not ((graph.get("failure_memory_lock") or {}).get("resolved", True)):
        violations.append("execution_phase:phase_10_failure_memory_lock_missing")
    if scientific_execution_core_enabled() and not graph.get("retrieval_whitelist_active"):
        violations.append("execution_phase:phase_11_retrieval_whitelist_missing")
    if phase_ledger is not None:
        ledger_gate = assert_phase_transition(
            "phase_11_ontology_compatible_retrieval_whitelist",
            phase_ledger,
            ontology_lock=ontology_lock,
        )
        violations.extend(ledger_gate.get("violations") or [])
    passed = not violations
    return {
        "passed": passed,
        "violations": violations,
        "benchmark_family": family,
        "phases_completed": list(EXECUTION_PHASES[:11]) if passed else [],
        "halt_recommended": scientific_execution_core_enabled() and not passed,
        "hard_fail_non_bypassable": scientific_execution_core_enabled() and not passed,
    }


def run_scientific_execution_audit(
    *,
    topic: str = "",
    plan: str = "",
    literature_summary: str = "",
    cluster_labels: Optional[List[str]] = None,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
    phase_ledger: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    violations: List[str] = []
    violations.extend(detect_generic_methodology_violations(plan, ontology_lock))
    violations.extend(detect_generic_methodology_violations(literature_summary, ontology_lock))
    lit = audit_literature_intelligence(literature_summary, ranked_refs, topic)
    violations.extend(lit.get("violations") or [])
    cl = audit_cluster_labels_hard(cluster_labels)
    violations.extend(cl.get("violations") or [])
    phase_audit = {"passed": True, "missing": [], "skipped": []}
    if phase_ledger is not None:
        phase_audit = audit_phase_ledger(phase_ledger)
        violations.extend([f"phase_ledger_missing:{p}" for p in (phase_audit.get("missing") or [])[:8]])
        violations.extend([f"phase_ledger_skipped:{p}" for p in (phase_audit.get("skipped") or [])[:4]])
    critical = [v for v in violations if v.startswith(("methodology_hard_fail", "literature_shallow", "cluster_forbidden"))]
    if phase_ledger is not None and not phase_audit.get("passed", True):
        critical.extend([f"phase_ledger_incomplete:{p}" for p in (phase_audit.get("missing") or [])[:4]])
    hard = scientific_execution_core_enabled() and bool(critical)
    try:
        from config.orion_x_benchmark_firewall import zero_contamination_hard_fail_enabled

        hard = hard and zero_contamination_hard_fail_enabled()
    except ImportError:
        pass
    return {
        "enabled": scientific_execution_core_enabled(),
        "passed": not violations,
        "violations": violations[:40],
        "critical_violations": critical[:25],
        "phase_ledger_audit": phase_audit,
        "halt_recommended": hard,
        "hard_fail_non_bypassable": hard,
        "engine": "orion_x_scientific_execution_core",
    }
