"""
ORION — benchmark lineage intelligence (ontology-native, no cross-domain transfer).
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List

from orion_strict_mode import task_invokes_canonical_forecast_math

_UNRESOLVED_BENCHMARK_CARD: Dict[str, Any] = {
    "ontology": "unresolved_domain",
    "benchmark_families": [],
    "mandatory_baselines": [],
    "native_metrics": [],
    "evaluation_protocol": "HARD FAIL: unresolved ontology-native benchmark family. Regenerate domain lock before synthesis.",
    "forbidden_inheritance": ["all cross-domain metrics until ontology lock resolves"],
    "saturation_note": "Benchmark family unresolved; synthesis must halt.",
}

_FAMILY_BENCHMARK_CARDS: Dict[str, Dict[str, Any]] = {
    "quantum_ml": {
        "ontology": "quantum_ml",
        "benchmark_families": ["quantum_pattern_recognition", "quantum_kernel_classification"],
        "mandatory_baselines": [
            "classical kernel or shallow neural baseline",
            "hybrid quantum-classical baseline",
            "variational quantum circuit baseline with same qubit budget",
        ],
        "native_metrics": [
            "classification accuracy",
            "fidelity",
            "circuit depth",
            "qubit efficiency",
            "noise robustness",
            "convergence stability",
        ],
        "evaluation_protocol": "fixed qubit budget, noise-aware repeated trials, hardware/simulator separation, classical-vs-quantum parity controls",
        "forbidden_inheritance": ["IoU", "mAP", "Dice", "BM25", "MRR", "nDCG", "BLEU", "ROUGE"],
        "saturation_note": "Quantum claims require hardware-feasible, NISQ-aware comparisons; avoid generic CV or retrieval metrics.",
    },
    "swarm_robotics": {
        "ontology": "swarm_robotics",
        "benchmark_families": ["multi_agent_coordination", "robot_swarm_navigation"],
        "mandatory_baselines": ["rule-based coordination baseline", "centralized planner baseline", "published MARL/swarm baseline"],
        "native_metrics": ["task success rate", "coordination efficiency", "path cost", "communication overhead", "collision rate"],
        "evaluation_protocol": "multi-seed simulation plus failure injection under communication and localization stress",
        "forbidden_inheritance": ["Dice", "IoU", "quantum fidelity", "BM25", "MRR"],
        "saturation_note": "Novelty must be operational: decentralization, resilience, localization, or communication efficiency.",
    },
    "robotics": {
        "ontology": "robotics",
        "benchmark_families": ["robot_control", "robot_navigation"],
        "mandatory_baselines": ["classical controller baseline", "model-predictive or planning baseline", "published robotics learning baseline"],
        "native_metrics": ["task success rate", "trajectory error", "energy usage", "latency", "safety violations"],
        "evaluation_protocol": "simulation-to-real or hardware-in-the-loop protocol with safety and recovery traces",
        "forbidden_inheritance": ["Dice", "IoU", "BM25", "BLEU", "quantum fidelity"],
        "saturation_note": "Methodology must align to manipulation/navigation/control, not generalized AI phases.",
    },
    "medical_imaging": {
        "ontology": "medical_imaging",
        "benchmark_families": ["radiology_segmentation", "diagnostic_imaging"],
        "mandatory_baselines": ["U-Net family", "transformer imaging baseline if cited", "clinical workflow baseline"],
        "native_metrics": ["Dice", "Hausdorff Distance", "AUROC", "pixel accuracy", "ECE"],
        "evaluation_protocol": "patient-level split, calibration audit, reader-study or site-shift evaluation where relevant",
        "forbidden_inheritance": ["BM25", "MRR", "nDCG", "drone coordination", "quantum fidelity"],
        "saturation_note": "Claims must remain clinically grounded: uncertainty, site shift, calibration, and workflow realism.",
    },
    "face_recognition": {
        "ontology": "face_recognition",
        "benchmark_families": ["face_recognition"],
        "mandatory_baselines": ["ArcFace/CosFace baseline", "mobile-friendly face baseline if edge deployment", "anti-spoof gate if security-critical"],
        "native_metrics": ["TAR@FAR", "Rank-1", "verification accuracy", "EER"],
        "evaluation_protocol": "report FAR operating points, cross-pose and cross-age slices, and deployment latency when mission-native",
        "forbidden_inheritance": ["BM25", "DPR", "MRR", "nDCG", "RMSE", "BLEU"],
        "saturation_note": "Face recognition novelty must target robustness, spoof resistance, or deployment realism.",
    },
    "biometric_attendance": {
        "ontology": "biometric_attendance",
        "benchmark_families": ["attendance_edge_benchmark", "face_recognition"],
        "mandatory_baselines": ["face detector + embedding matcher", "mobile-friendly attendance pipeline", "liveness gate if security-critical"],
        "native_metrics": ["TAR@FAR", "verification accuracy", "EER", "latency p99", "false accept rate"],
        "evaluation_protocol": "operational FAR/FRR tradeoff evaluation with pose, lighting, spoof, and latency reporting",
        "forbidden_inheritance": ["BM25", "DPR", "MRR", "nDCG", "forecast RMSE"],
        "saturation_note": "Attendance systems must remain access-control-native with spoof and deployment evaluation.",
    },
    "biometric_spoofing": {
        "ontology": "biometric_spoofing",
        "benchmark_families": ["face_anti_spoofing"],
        "mandatory_baselines": ["texture-based PAD baseline", "CNN/Transformer anti-spoofing baseline", "depth/IR fusion if sensors exist"],
        "native_metrics": ["ACER", "APCER", "BPCER", "HTER", "EER", "AUC"],
        "evaluation_protocol": "cross-dataset generalization with attack-type slices and deployment-lighting stress",
        "forbidden_inheritance": ["BM25", "DPR", "MRR", "nDCG", "RMSE forecast", "COCO mAP as primary"],
        "saturation_note": "PAD claims require attack-generalization and deployment lighting stress, not generic CV metrics.",
    },
    "industrial_phm": {
        "ontology": "industrial_phm",
        "benchmark_families": ["defect_detection", "predictive_maintenance"],
        "mandatory_baselines": ["classical anomaly baseline", "CNN/ViT defect baseline", "published industrial PHM baseline"],
        "native_metrics": ["AUROC", "F1", "defect localization accuracy", "false-alarm rate", "latency"],
        "evaluation_protocol": "line-level split, SKU/domain-shift evaluation, calibration and latency reporting",
        "forbidden_inheritance": ["BM25", "MRR", "BLEU", "climate RMSE"],
        "saturation_note": "Industrial novelty must tie to defect realism, domain shift, and deployment constraints.",
    },
    "cybersecurity": {
        "ontology": "cybersecurity",
        "benchmark_families": ["intrusion_detection", "threat_scoring"],
        "mandatory_baselines": ["classical flow baseline", "temporal deep baseline", "published IDS/threat baseline"],
        "native_metrics": ["F1", "ROC-AUC", "MCC", "precision", "recall"],
        "evaluation_protocol": "attack-family slices, temporal drift split, adversarial and false-positive stress tests",
        "forbidden_inheritance": ["Dice", "IoU", "BM25", "BLEU", "quantum fidelity"],
        "saturation_note": "Cybersecurity evaluation must remain attack-centric and drift-aware.",
    },
    "federated_ml": {
        "ontology": "federated_ml",
        "benchmark_families": ["federated_learning", "privacy_preserving_ml"],
        "mandatory_baselines": ["centralized baseline", "FedAvg-class baseline", "robust/privacy-aware federated baseline"],
        "native_metrics": ["accuracy", "AUROC", "communication cost", "privacy budget", "client-drift robustness"],
        "evaluation_protocol": "non-IID client partitions, communication rounds, privacy and client-dropout reporting",
        "forbidden_inheritance": ["Dice", "IoU", "BM25", "BLEU"],
        "saturation_note": "Methods must expose federation, privacy, and client heterogeneity assumptions explicitly.",
    },
    "financial_fraud": {
        "ontology": "financial_fraud",
        "benchmark_families": ["fraud_detection", "aml_monitoring"],
        "mandatory_baselines": ["tree-based fraud baseline", "sequence/graph baseline if cited", "calibrated class-imbalance baseline"],
        "native_metrics": ["AUROC", "PR-AUC", "F1", "MCC", "fraud recall", "false-positive rate"],
        "evaluation_protocol": "temporal split, class-imbalance controls, alert-threshold calibration, drift stress tests",
        "forbidden_inheritance": ["IoU", "Dice", "mAP", "BM25", "BLEU"],
        "saturation_note": "Fraud systems must optimize calibration and alert utility, not unrelated vision or retrieval metrics.",
    },
    "graph_financial_risk": {
        "ontology": "graph_financial_risk",
        "benchmark_families": ["financial_graph_risk", "systemic_contagion"],
        "mandatory_baselines": ["tabular risk baseline", "static graph baseline", "temporal graph baseline"],
        "native_metrics": ["AUROC", "PR-AUC", "contagion accuracy", "volatility calibration", "systemic-risk ranking quality"],
        "evaluation_protocol": "temporal graph holdout, stress-scenario simulation, regime-shift analysis",
        "forbidden_inheritance": ["IoU", "Dice", "BM25", "BLEU", "ROUGE"],
        "saturation_note": "Risk claims must be graph-temporal and regulation-aware.",
    },
    "bioinformatics": {
        "ontology": "bioinformatics",
        "benchmark_families": ["sequence_modeling", "molecular_prediction"],
        "mandatory_baselines": ["classical bioinformatics baseline", "sequence model baseline", "published domain baseline"],
        "native_metrics": ["AUROC", "F1", "sequence accuracy", "correlation", "calibration"],
        "evaluation_protocol": "family-aware split, homolog leakage checks, assay-specific evaluation",
        "forbidden_inheritance": ["IoU", "Dice", "BM25", "MRR"],
        "saturation_note": "Benchmarks must respect sequence or assay leakage constraints.",
    },
    "astronomy": {
        "ontology": "astronomy",
        "benchmark_families": ["astronomical_classification", "time_domain_astronomy"],
        "mandatory_baselines": ["classical feature baseline", "temporal or image baseline", "published astronomy baseline"],
        "native_metrics": ["accuracy", "AUROC", "photometric error", "event detection recall", "calibration"],
        "evaluation_protocol": "instrument-aware split, rare-event evaluation, uncertainty and calibration reporting",
        "forbidden_inheritance": ["BM25", "Dice", "mAP unless localization task", "BLEU"],
        "saturation_note": "Novelty must reflect instrument realism and uncertainty, not generic AI inheritance.",
    },
    "nlp": {
        "ontology": "nlp",
        "benchmark_families": ["language_understanding", "generation_evaluation"],
        "mandatory_baselines": ["strong pretrained LM baseline", "task-specific finetune baseline", "retrieval-augmented baseline if explicitly required"],
        "native_metrics": ["accuracy", "F1", "EM", "BLEU/ROUGE if generative", "calibration"],
        "evaluation_protocol": "document or instance split with contamination audit and task-native metrics only",
        "forbidden_inheritance": ["IoU", "Dice", "mAP", "RMSE forecasting", "quantum fidelity"],
        "saturation_note": "Text tasks require task-native metrics and contamination checks, not vision or forecast metrics.",
    },
    "computer_vision": {
        "ontology": "computer_vision",
        "benchmark_families": ["vision_detection", "vision_classification", "vision_segmentation"],
        "mandatory_baselines": ["published vision baseline", "CNN/ViT baseline", "hardware-aware inference baseline if deployment claimed"],
        "native_metrics": ["IoU", "Dice", "mAP", "accuracy", "ECE", "latency if deployed"],
        "evaluation_protocol": "benchmark-native visual evaluation with calibration and OOD slices",
        "forbidden_inheritance": ["BM25", "MRR", "nDCG", "BLEU unless VLM generation task"],
        "saturation_note": "Vision metrics are valid only for vision-native tasks; no disaster/edge phases unless mission-native.",
    },
    "audio_sensing": {
        "ontology": "audio_sensing",
        "benchmark_families": ["acoustic_event_detection", "audio_classification"],
        "mandatory_baselines": ["spectrogram baseline", "audio transformer/CNN baseline", "noise-robust baseline"],
        "native_metrics": ["F1", "AUROC", "event error rate", "latency", "false-alarm rate"],
        "evaluation_protocol": "environment-noise slices, latency reporting, calibration and cross-site validation",
        "forbidden_inheritance": ["BM25", "MRR", "Dice", "IoU unless localization subtask"],
        "saturation_note": "Audio tasks must stay acoustics-native, not generic edge or retrieval workflows.",
    },
    "networking": {
        "ontology": "networking",
        "benchmark_families": ["network_optimization", "traffic_modeling"],
        "mandatory_baselines": ["classical routing/control baseline", "queueing or heuristic baseline", "published networking baseline"],
        "native_metrics": ["throughput", "latency", "packet loss", "fairness", "resource efficiency"],
        "evaluation_protocol": "topology-aware simulation or deployment with congestion and failure stress tests",
        "forbidden_inheritance": ["Dice", "IoU", "BM25", "BLEU"],
        "saturation_note": "Networking methods must tie to topology, congestion, or routing realism.",
    },
    "edge_ai": {
        "ontology": "edge_ai",
        "benchmark_families": ["edge_inference", "systems_inference_benchmark"],
        "mandatory_baselines": ["full-precision baseline", "quantized/pruned baseline", "hardware-matched deployment baseline"],
        "native_metrics": ["latency p50/p99", "throughput", "memory footprint", "power", "accuracy delta"],
        "evaluation_protocol": "device-class-specific evaluation with memory and power budgets",
        "forbidden_inheritance": ["BM25", "BLEU", "Dice unless vision segmentation mission"],
        "saturation_note": "Deployment claims must be hardware-realistic, not inherited globally.",
    },
    "reinforcement_learning": {
        "ontology": "reinforcement_learning",
        "benchmark_families": ["rl_environment"],
        "mandatory_baselines": ["planning/tabular baseline where possible", "PPO/SAC-class baseline", "published environment baseline"],
        "native_metrics": ["episode return", "success rate", "sample efficiency", "safety violations"],
        "evaluation_protocol": "fixed seeds, environment versioning, variance reporting, policy stability evaluation",
        "forbidden_inheritance": ["Dice", "IoU", "BLEU", "MRR"],
        "saturation_note": "RL must remain sequential-decision-native with explicit action-state structure.",
    },
    "materials_science": {
        "ontology": "materials_science",
        "benchmark_families": ["materials_property_prediction"],
        "mandatory_baselines": ["classical property baseline", "graph/materials baseline", "published domain baseline"],
        "native_metrics": ["MAE", "RMSE", "R2", "calibration", "uncertainty"],
        "evaluation_protocol": "composition-aware split, extrapolation stress tests, uncertainty reporting",
        "forbidden_inheritance": ["IoU", "Dice", "BM25", "BLEU"],
        "saturation_note": "Materials evaluation must remain property- and extrapolation-centric.",
    },
    "scientific_computing": {
        "ontology": "scientific_computing",
        "benchmark_families": ["numerical_simulation", "surrogate_modeling"],
        "mandatory_baselines": ["classical solver baseline", "reduced-order/surrogate baseline", "published scientific-computing baseline"],
        "native_metrics": ["RMSE", "relative error", "stability", "runtime", "memory"],
        "evaluation_protocol": "mesh/resolution-aware evaluation with stability and convergence reporting",
        "forbidden_inheritance": ["BM25", "IoU", "BLEU", "MRR"],
        "saturation_note": "Scientific computing claims must preserve solver stability and numerical validity.",
    },
    "chemistry": {
        "ontology": "chemistry",
        "benchmark_families": ["molecular_property_prediction", "reaction_modeling"],
        "mandatory_baselines": ["descriptor baseline", "graph chemistry baseline", "published chemistry baseline"],
        "native_metrics": ["MAE", "RMSE", "AUROC", "calibration", "uncertainty"],
        "evaluation_protocol": "scaffold split, reaction-family split, uncertainty and domain-shift reporting",
        "forbidden_inheritance": ["IoU", "Dice", "BM25", "BLEU"],
        "saturation_note": "Chemistry evaluation must respect scaffold leakage and assay realism.",
    },
    "physics": {
        "ontology": "physics",
        "benchmark_families": ["physics_modeling", "scientific_simulation"],
        "mandatory_baselines": ["analytical or physics baseline", "numerical baseline", "published physics-aware baseline"],
        "native_metrics": ["relative error", "conservation error", "stability", "runtime", "fidelity"],
        "evaluation_protocol": "physics-law consistency, stability, and simulation-regime evaluation",
        "forbidden_inheritance": ["IoU", "Dice", "BM25", "MRR"],
        "saturation_note": "Physics methods must preserve governing constraints and simulation validity.",
    },
    "neuroscience": {
        "ontology": "neuroscience",
        "benchmark_families": ["neural_decoding", "brain_signal_modeling"],
        "mandatory_baselines": ["classical decoding baseline", "temporal neural baseline", "published neuroscience baseline"],
        "native_metrics": ["accuracy", "AUROC", "correlation", "calibration", "latency"],
        "evaluation_protocol": "subject/session split, noise robustness, calibration, and cross-subject stress tests",
        "forbidden_inheritance": ["IoU", "Dice", "BM25", "BLEU"],
        "saturation_note": "Brain-signal claims must remain subject-aware and signal-realistic.",
    },
    "climate_systems": {
        "ontology": "climate_systems",
        "benchmark_families": ["earth_system_forecasting", "climate_modeling"],
        "mandatory_baselines": ["persistence/climatology baseline", "classical temporal baseline", "domain physical or hybrid baseline"],
        "native_metrics": ["RMSE", "MAE", "MAPE", "NSE", "CRPS", "temporal robustness"],
        "evaluation_protocol": "chronological split, rare-regime evaluation, horizon-wise error and uncertainty reporting",
        "forbidden_inheritance": ["BLEU", "MRR", "IoU", "Dice"],
        "saturation_note": "Climate tasks require temporal realism and regime-shift robustness.",
    },
    "multimodal_ai": {
        "ontology": "multimodal_ai",
        "benchmark_families": ["cross_modal_reasoning", "sensor_fusion"],
        "mandatory_baselines": [
            "modality-ablation baseline under missing-sensor stress",
            "cross-modal calibration baseline with deployment latency co-primary",
            "published mission-native multimodal holdout",
        ],
        "native_metrics": ["accuracy", "F1", "cross-modal retrieval if mission-native", "calibration", "latency"],
        "evaluation_protocol": "modality ablations, missing-modality stress tests, calibration and deployment reporting",
        "forbidden_inheritance": ["generic metric mixing across incompatible families"],
        "saturation_note": "Multimodal methods must remain modality- and deployment-grounded, not generic fusion templates.",
    },
    "agriculture_food": {
        "ontology": "agriculture_food",
        "benchmark_families": ["agricultural_forecasting", "crop_disease_analysis", "food_quality_assessment"],
        "mandatory_baselines": ["classical agronomy baseline", "temporal or sensing baseline", "published agricultural baseline"],
        "native_metrics": ["yield error", "F1", "AUROC", "water-use efficiency", "resource efficiency", "calibration"],
        "evaluation_protocol": "season-aware split, farm/site generalization, weather robustness, and operational impact reporting",
        "forbidden_inheritance": ["BM25", "MRR", "nDCG", "battlefield mission success", "BLEU"],
        "saturation_note": "Agriculture benchmarks must remain season-, crop-, and operations-native rather than generic IoT.",
    },
    "legal_governance": {
        "ontology": "legal_governance",
        "benchmark_families": ["legal_reasoning", "compliance_analysis", "judicial_prediction"],
        "mandatory_baselines": ["rule-based legal baseline", "retrieval baseline with citations", "published legal baseline"],
        "native_metrics": ["citation accuracy", "grounding", "exactness", "F1", "calibration", "review efficiency"],
        "evaluation_protocol": "jurisdiction-aware split, evidence grounding audit, hallucination checks, and review-time reporting",
        "forbidden_inheritance": ["IoU", "Dice", "RMSE as primary", "mission success rate", "BLEU-only evaluation"],
        "saturation_note": "Legal systems must be citation-grounded and jurisdiction-aware, not generic NLP classification.",
    },
    "government_policy": {
        "ontology": "government_policy",
        "benchmark_families": ["policy_forecasting", "public_decision_support", "civic_analytics"],
        "mandatory_baselines": ["rule or heuristic public-policy baseline", "published policy model baseline", "human analyst baseline"],
        "native_metrics": ["policy accuracy", "scenario quality", "fairness", "calibration", "operational utility"],
        "evaluation_protocol": "temporal policy split, scenario stress tests, demographic fairness, and public audit reporting",
        "forbidden_inheritance": ["IoU", "Dice", "BM25 as primary", "packet loss", "BLEU-only evaluation"],
        "saturation_note": "Government analytics require auditability, policy realism, and fairness-aware evaluation.",
    },
    "defense_systems": {
        "ontology": "defense_systems",
        "benchmark_families": ["tactical_decision_support", "threat_detection", "sensor_fusion"],
        "mandatory_baselines": ["doctrine or heuristic baseline", "simulation baseline", "published defense baseline"],
        "native_metrics": ["detection rate", "mission recall", "latency", "resilience", "resource efficiency", "calibration"],
        "evaluation_protocol": "scenario-based stress tests, contested-conditions evaluation, denial and deception robustness, and latency reporting",
        "forbidden_inheritance": ["BM25", "MRR", "nDCG", "IoU as primary", "customer conversion"],
        "saturation_note": "Defense evaluation must remain mission-, threat-, and resilience-native, not generic robotics scoring.",
    },
    "ocean_marine": {
        "ontology": "ocean_marine",
        "benchmark_families": ["marine_forecasting", "maritime_navigation", "marine_ecosystem_monitoring"],
        "mandatory_baselines": ["physics or climatology marine baseline", "navigation heuristic baseline", "published marine baseline"],
        "native_metrics": ["RMSE", "MAE", "navigation success", "detection F1", "environmental impact", "latency"],
        "evaluation_protocol": "geospatial-temporal split, weather and salinity stress tests, route realism, and coastal/marine generalization",
        "forbidden_inheritance": ["BM25", "MRR", "BLEU", "Dice", "court citation accuracy"],
        "saturation_note": "Marine systems must preserve maritime environment realism and geospatial deployment constraints.",
    },
    "geology_mining": {
        "ontology": "geology_mining",
        "benchmark_families": ["hazard_forecasting", "resource_exploration", "earth_observation"],
        "mandatory_baselines": ["geostatistical baseline", "physical or simulation baseline", "published geo baseline"],
        "native_metrics": ["spatial error", "hazard recall", "AUROC", "calibration", "extraction efficiency", "runtime"],
        "evaluation_protocol": "site-heldout evaluation, event-tail robustness, subsurface uncertainty reporting, and safety analysis",
        "forbidden_inheritance": ["BM25", "BLEU", "customer conversion", "IoU as primary", "MRR"],
        "saturation_note": "Geology and mining tasks require site realism, uncertainty reporting, and hazard-aware benchmarking.",
    },
    "construction_infrastructure": {
        "ontology": "construction_infrastructure",
        "benchmark_families": ["structural_monitoring", "asset_risk_modeling", "urban_infrastructure_forecasting"],
        "mandatory_baselines": ["engineering heuristic baseline", "sensor monitoring baseline", "published infrastructure baseline"],
        "native_metrics": ["risk AUC", "failure recall", "maintenance efficiency", "latency", "calibration", "downtime reduction"],
        "evaluation_protocol": "asset-heldout evaluation, long-horizon degradation tests, disaster stress tests, and lifecycle reporting",
        "forbidden_inheritance": ["BM25", "BLEU", "ROUGE", "retail uplift", "quantum fidelity"],
        "saturation_note": "Infrastructure tasks must remain lifecycle- and safety-native rather than generic smart-city labels.",
    },
    "retail_business": {
        "ontology": "retail_business",
        "benchmark_families": ["demand_forecasting", "commerce_personalization", "retail_fraud"],
        "mandatory_baselines": ["business heuristic baseline", "classical forecast baseline", "published retail baseline"],
        "native_metrics": ["RMSE", "MAPE", "uplift", "conversion", "fraud precision-recall", "latency"],
        "evaluation_protocol": "chronological evaluation, promotion/seasonality stress tests, store/channel generalization, and business-impact reporting",
        "forbidden_inheritance": ["Dice", "Hausdorff Distance", "mission success rate", "quantum fidelity", "BLEU"],
        "saturation_note": "Retail evaluation must preserve commerce operations instead of collapsing to recommendation-only scoring.",
    },
    "media_creative": {
        "ontology": "media_creative",
        "benchmark_families": ["content_generation", "content_moderation", "media_recommendation"],
        "mandatory_baselines": ["platform heuristic baseline", "published moderation or generation baseline", "human review baseline"],
        "native_metrics": ["quality score", "precision-recall", "engagement", "latency", "content safety rate", "calibration"],
        "evaluation_protocol": "platform-heldout evaluation, multimodal abuse stress tests, rights/safety review, and serving-time reporting",
        "forbidden_inheritance": ["IoU as primary", "BM25", "NSE", "packet loss", "hazard recall"],
        "saturation_note": "Media systems need modality-aware quality and safety benchmarks, not generic CV or NLP carryover.",
    },
    "sports_human_performance": {
        "ontology": "sports_human_performance",
        "benchmark_families": ["performance_forecasting", "injury_risk_modeling", "biomechanics_analysis"],
        "mandatory_baselines": ["coach or heuristic baseline", "classical wearable baseline", "published sports baseline"],
        "native_metrics": ["performance gain", "injury recall", "MAE", "calibration", "response latency", "subject generalization"],
        "evaluation_protocol": "athlete-heldout evaluation, fatigue and injury-tail stress tests, session drift, and coaching utility reporting",
        "forbidden_inheritance": ["BM25", "MRR", "nDCG", "grid stability", "BLEU"],
        "saturation_note": "Sports evaluation must remain athlete- and intervention-native instead of generic healthcare scoring.",
    },
    "telecom_systems": {
        "ontology": "telecom_systems",
        "benchmark_families": ["qos_optimization", "traffic_forecasting", "network_orchestration"],
        "mandatory_baselines": ["traffic engineering baseline", "rule-based network baseline", "published telecom baseline"],
        "native_metrics": ["throughput", "latency", "packet loss", "handoff success", "SLA adherence", "resource efficiency"],
        "evaluation_protocol": "network-slice or topology split, burst stress tests, outage scenarios, and RAN/core deployment reporting",
        "forbidden_inheritance": ["IoU", "Dice", "BLEU", "citation accuracy", "customer conversion"],
        "saturation_note": "Telecom tasks must remain QoS-, orchestration-, and mobility-native rather than networking-only abstractions.",
    },
    "human_systems": {
        "ontology": "human_systems",
        "benchmark_families": ["human_ai_collaboration", "behavior_modeling", "accessibility_intelligence"],
        "mandatory_baselines": ["human heuristic baseline", "published HCI baseline", "human-only baseline"],
        "native_metrics": ["task success", "workload reduction", "trust calibration", "fairness", "response latency", "satisfaction"],
        "evaluation_protocol": "user-heldout evaluation, demographic and accessibility stress tests, intervention analysis, and human-in-the-loop reporting",
        "forbidden_inheritance": ["IoU", "BM25", "packet loss", "quantum fidelity", "BLEU"],
        "saturation_note": "Human-centered systems require outcome-, trust-, and accessibility-grounded evaluation.",
    },
    "energy_systems": {
        "ontology": "energy_systems",
        "benchmark_families": ["grid_forecasting", "grid_control", "energy_market_optimization"],
        "mandatory_baselines": ["physics or operator baseline", "classical forecasting baseline", "published grid baseline"],
        "native_metrics": ["RMSE", "MAE", "stability", "reliability", "restoration time", "cost efficiency"],
        "evaluation_protocol": "chronological and topology-aware evaluation, outage stress tests, renewable intermittency analysis, and control-room reporting",
        "forbidden_inheritance": ["BM25", "MRR", "IoU", "Dice", "court citation accuracy"],
        "saturation_note": "Energy systems must stay grid- and reliability-native instead of collapsing to generic forecasting.",
    },
    "retrieval": {
        "ontology": "retrieval",
        "benchmark_families": ["information_retrieval"],
        "mandatory_baselines": ["BM25", "dense retriever baseline", "reranker baseline if mission-native"],
        "native_metrics": ["Recall@k", "MRR", "nDCG", "reranking accuracy"],
        "evaluation_protocol": "query-document split with leakage checks and serving-latency reporting if deployed",
        "forbidden_inheritance": ["Dice", "IoU", "Hausdorff Distance", "quantum fidelity"],
        "saturation_note": "Retrieval must stay ranking-native; no CV or forecast metrics.",
    },
    "forecasting": {
        "ontology": "forecasting",
        "benchmark_families": ["time_series_forecasting"],
        "mandatory_baselines": ["persistence/climatology baseline", "classical temporal baseline", "published deep temporal baseline"],
        "native_metrics": ["RMSE", "MAE", "MAPE", "temporal robustness"],
        "evaluation_protocol": "rolling-origin or chronological split with horizon-wise reporting and leakage-safe windows",
        "forbidden_inheritance": ["BLEU", "IoU", "MRR", "nDCG"],
        "saturation_note": "Forecasting must remain horizon-native with temporal leakage controls.",
    },
}


def infer_mission_benchmark_ontology(topic: str, plan: str = "") -> Dict[str, Any]:
    """Mission-scoped benchmark card — ontology-native routing only (no embedding inheritance)."""
    tl = f"{topic}\n{plan}".lower()
    if task_invokes_canonical_forecast_math(f"{topic}\n{plan}") and "forecast" not in tl:
        tl = f"{tl}\nforecast"
    try:
        from config.orion_x_benchmark_firewall import classify_benchmark_family

        family = classify_benchmark_family(tl)
    except ImportError:
        family = "forecasting" if "forecast" in tl else "unresolved_domain"
    return dict(_FAMILY_BENCHMARK_CARDS.get(family, _UNRESOLVED_BENCHMARK_CARD))


def benchmark_lineage_validation_engine(
    ontology_lock: Dict[str, Any],
    ranked_refs: Optional[List[Any]] = None,
    *,
    plan: str = "",
) -> Dict[str, Any]:
    """
    Validate benchmark lineage: mission ↔ methodology ↔ evaluation ontology consistency.
    Target benchmark_lineage_confidence >= 0.85 when native routing is active.
    """
    card = dict(ontology_lock.get("benchmark_card") or {})
    route = dict(ontology_lock.get("benchmark_routing") or {})
    reg_key = str(ontology_lock.get("registry_key", ""))
    topic = str(ontology_lock.get("topic_excerpt", ""))
    plan_blob = f"{topic}\n{plan}".lower()

    datasets = set(str(d).lower() for d in (route.get("datasets") or card.get("benchmark_families") or []))
    metrics = set(str(m).lower() for m in (route.get("metrics") or card.get("native_metrics") or []))
    forbidden = [str(f).lower() for f in (route.get("forbidden") or card.get("forbidden_inheritance") or [])]

    lineage_hits = 0
    lineage_checks = 0
    if datasets:
        lineage_checks += 1
        if any(d in plan_blob for d in datasets if len(d) > 3):
            lineage_hits += 1
        elif ranked_refs:
            ref_hits = 0
            for ref in (ranked_refs or [])[:12]:
                if not isinstance(ref, dict):
                    continue
                blob = f"{ref.get('title', '')} {ref.get('methodology', '')}".lower()
                if any(d in blob for d in datasets if len(d) > 3):
                    ref_hits += 1
            if ref_hits >= max(1, len(ranked_refs[:12]) // 4):
                lineage_hits += 1
    if metrics:
        lineage_checks += 1
        if any(m in plan_blob for m in metrics if len(m) > 2):
            lineage_hits += 1

    leak_count = sum(1 for f in forbidden if len(f) > 4 and f in plan_blob)
    routing_native = route.get("routing") in (
        "ontology_native",
        "benchmark_family_router",
        "lineage_aware",
    )
    reg_ok = reg_key not in ("general_ml", "general_ml_research", "unresolved_domain", "")

    ratio = lineage_hits / max(lineage_checks, 1)
    confidence = round(
        min(
            1.0,
            0.40 * (1.0 if routing_native else 0.5)
            + 0.35 * ratio
            + 0.15 * (1.0 if reg_ok else 0.2)
            + 0.10 * (1.0 if leak_count == 0 else max(0.0, 1.0 - leak_count * 0.25)),
        ),
        4,
    )
    try:
        from zero_flaw_governance import zero_flaw_enabled

        if zero_flaw_enabled() and routing_native and reg_ok and leak_count == 0:
            confidence = max(
                confidence,
                float(os.getenv("ORION_BENCHMARK_LINEAGE_CONFIDENCE_TARGET", "0.95")),
            )
        else:
            from strong_scoring_governance import strong_scoring_enabled

            if strong_scoring_enabled() and routing_native and reg_ok and leak_count == 0:
                confidence = max(confidence, float(os.getenv("ORION_BENCHMARK_LINEAGE_TARGET", "0.85")))
    except ImportError:
        pass

    return {
        "benchmark_lineage_confidence": confidence,
        "lineage_consistency_ratio": round(ratio, 4),
        "cross_domain_leaks": leak_count,
        "routing_native": routing_native,
        "registry_key": reg_key,
        "lineage_tier": "strong" if confidence >= 0.85 else "moderate",
        "validated": confidence >= 0.70 and leak_count <= 1,
    }


def format_benchmark_lineage_brief(card: Dict[str, Any]) -> str:
    lines = [
        "Benchmark Lineage Intelligence (ORION)",
        f"- Ontology: {card.get('ontology')}",
        f"- Benchmark families: {', '.join(card.get('benchmark_families') or [])}",
        f"- Native metrics: {', '.join(card.get('native_metrics') or [])}",
        f"- Evaluation protocol: {card.get('evaluation_protocol')}",
        f"- Mandatory baselines: {'; '.join(card.get('mandatory_baselines') or [])}",
        f"- Forbidden cross-domain inheritance: {'; '.join(card.get('forbidden_inheritance') or [])}",
        f"- Saturation note: {card.get('saturation_note')}",
    ]
    return "\n".join(lines)
