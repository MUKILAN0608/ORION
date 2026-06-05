#!/usr/bin/env python3
"""Test quantum domain routing across 45 missions with E5-large + cross-encoder."""

from __future__ import annotations

import sys
from typing import List, Tuple

from config.orion_x_domain_registry import UNRESOLVED_DOMAIN
from orion_quantum_domain_nlp import resolve_quantum_domain
from scripts.test_20_domain_qnlp_immutable import TOPIC_MISSIONS

EXTRA: List[Tuple[str, str]] = [
    ("lung_cancer", "AI-Driven Lung Cancer Detection and Survival Prediction Framework"),
    ("computer_vision", "Real-Time Object Detection and Tracking for Warehouse Robotics"),
    ("constitutional_law", "Constitutional Statute Interpretation and Judicial Precedent Reasoning"),
    ("ocean_marine", "Oceanographic Current Modeling and Marine Climate Forecasting"),
    ("geology_mining", "Geological Ore Deposit Mapping and Mining Exploration Analytics"),
    ("dermatology", "Uncertainty-Calibrated Dermatology Lesion Classification for Clinical Triage"),
    ("breast_imaging", "Breast MRI Tumor Segmentation with Multi-Site Reader Harmonization"),
    ("leo_debris", "Orbital Debris Conjunction Screening for LEO Satellite Constellations"),
    ("grid_energy", "Renewable Grid Substation Fault Detection and Power Flow Optimization"),
    ("legal_contract", "Contract Clause Extraction and Regulatory Compliance Analysis"),
]

EXTENDED: List[Tuple[str, str]] = [
    ("traffic_signal", "Adaptive Traffic Signal Propagation Under Urban Corridor Congestion Waves"),
    ("urban_mobility", "Federated Urban Mobility Coordination and Multimodal Transit Dispatch"),
    ("prosthetics", "Smart Prosthetics Gait Adaptation with Embedded Sensor Feedback Loops"),
    ("neurology_eeg", "EEG Seizure Detection and Neurology Ward Clinical Escalation Workflow"),
    ("agriculture_crop", "Satellite Crop Yield Prediction with Soil Moisture Sensor Grid Fusion"),
    ("finance_fraud", "Real-Time Payment Fraud Detection with Graph Neural Transaction Correlation"),
    ("telecom_5g", "5G Network Slice Orchestration Under Edge Latency SLO Violations"),
    ("construction_safety", "Construction Site Helmet Compliance Vision Monitoring on Active Sites"),
    ("water_utilities", "Municipal Water Treatment Plant Anomaly Detection from SCADA Telemetry"),
    ("vaccine_cold_chain", "Vaccine Cold-Chain Monitoring and Distribution Failure Propagation"),
    ("radiology_pe", "CT Pulmonary Embolism Triage with Emergency Department PACS Worklist Integration"),
    ("drone_wind", "Industrial Drone Inspection of Wind Turbine Blade Defect Propagation"),
    ("ev_charging", "EV Charging Load Forecasting on Distribution Substation Networks"),
    ("hotel_revenue", "Hotel Revenue Management and Dynamic Pricing Under Demand Shock Propagation"),
    ("nuclear_safety", "Nuclear Plant Sensor Anomaly Detection with Regulatory Reporting Loops"),
]

EXPECTED = {
    "airport_baggage": ("airport_logistics", "aviation"),
    "factory_ppe": ("industrial", "computer_vision"),
    "mammography_screening": ("medical_imaging", "oncology", "radiology"),
    "snowfall_highway": ("weather", "transportation"),
    "earthquake_rescue": ("disaster", "geospatial"),
    "soc_ransomware": ("cybersecurity", "cyber"),
    "atc_congestion": ("aviation", "air_traffic"),
    "maritime_port": ("maritime", "port"),
    "retail_demand": ("retail", "forecasting", "demand"),
    "hepatology_meld": ("hepatology", "medical", "clinical"),
    "warehouse_amr": ("warehouse", "logistics", "robotics"),
    "mining_phm": ("mining", "industrial"),
    "wildfire_satellite": ("wildfire", "disaster", "environmental"),
    "pharma_gmp": ("pharmaceutical", "industrial", "manufacturing"),
    "cyber_phishing": ("cybersecurity", "cyber"),
    "pathology_wsi": ("pathology", "oncology", "medical_imaging"),
    "flood_hydrology": ("flood", "hydrology", "weather", "disaster"),
    "semiconductor_defect": ("semiconductor", "industrial", "manufacturing"),
    "autonomous_vehicle": ("autonomous", "computer_vision", "automotive"),
    "port_crane": ("maritime", "port", "logistics"),
    "lung_cancer": ("oncology", "pulmonology", "medical_imaging"),
    "computer_vision": ("computer_vision", "robotics"),
    "constitutional_law": ("legal", "judicial", "governance"),
    "ocean_marine": ("ocean", "marine", "oceanographic"),
    "geology_mining": ("geology", "mining"),
    "dermatology": ("dermatology", "medical_imaging"),
    "breast_imaging": ("oncology", "medical_imaging", "radiology"),
    "leo_debris": ("aerospace", "satellite", "space"),
    "grid_energy": ("energy", "grid", "power"),
    "legal_contract": ("legal_governance", "regulatory_affairs", "legal", "compliance"),
    "traffic_signal": ("urban_transit", "traffic", "transit", "transport"),
    "urban_mobility": ("urban_transit", "mobility", "transit", "transport"),
    "prosthetics": ("prosthetics", "orthotic", "rehabilitation", "biomedical"),
    "neurology_eeg": ("neurology", "eeg", "clinical", "medical"),
    "agriculture_crop": ("agriculture", "crop", "farming", "food"),
    "finance_fraud": ("financial", "fraud", "finance", "payment"),
    "telecom_5g": ("telecom", "network", "5g", "cellular"),
    "construction_safety": ("construction", "safety", "industrial"),
    "water_utilities": ("water_utilities", "water", "utility", "utilities"),
    "vaccine_cold_chain": ("vaccine", "cold", "pharma", "supply", "chain"),
    "radiology_pe": ("medical_imaging", "radiology", "pulmonary", "clinical"),
    "drone_wind": ("drone", "wind", "inspection", "energy", "industrial"),
    "ev_charging": ("energy_systems", "energy", "grid", "charging", "power"),
    "hotel_revenue": ("hospitality", "hotel", "revenue", "retail", "forecasting"),
    "nuclear_safety": ("nuclear", "energy", "safety", "anomaly"),
}


def all_test_cases() -> List[Tuple[str, str]]:
    return list(TOPIC_MISSIONS) + EXTRA + EXTENDED


def main() -> int:
    all_cases = all_test_cases()
    ok = 0
    unresolved = 0
    warns: List[str] = []

    print("=" * 120)
    print(f"DOMAIN ROUTING TEST — 45 TOPICS — E5-large-v2 + BGE-reranker-large")
    print("=" * 120)
    print(f"{'#':<3} {'slug':<22} {'family':<26} {'profile':<18} {'bi_sim':<7} {'ce':<8} {'OK':<4} top_candidate")
    print("-" * 120)

    for i, (slug, topic) in enumerate(all_cases, 1):
        r = resolve_quantum_domain(topic)
        fam = str(r.get("canonical_family") or "")
        prof = str(r.get("immutability_profile") or "")
        cands = r.get("shallow_candidates") or []
        top = cands[0] if cands else {}
        bi = top.get("transformer_sim")
        ce = top.get("cross_encoder_score")
        bi_s = f"{float(bi):.3f}" if bi is not None else "—"
        ce_s = f"{float(ce):.4f}" if ce is not None else "—"
        top_fam = str(top.get("family") or "—")

        hints = EXPECTED.get(slug, ())
        match = fam != UNRESOLVED_DOMAIN and fam not in (
            "general_intelligence",
            "multimodal_ai",
            "general_ml",
        )
        if hints and match:
            match = any(h in fam.lower() or h in prof.lower() for h in hints)
        if fam == UNRESOLVED_DOMAIN or fam in ("general_intelligence", "multimodal_ai"):
            unresolved += 1
            status = "FAIL"
        elif match:
            ok += 1
            status = "OK"
        else:
            status = "WARN"
            warns.append(f"{slug}: {fam}/{prof} — {topic[:65]}")

        print(f"{i:<3} {slug:<22} {fam:<26} {prof:<18} {bi_s:<7} {ce_s:<8} {status:<4} {top_fam}")

    print("-" * 120)
    n = len(all_cases)
    print(f"TOTAL: {n} | Hint-aligned OK: {ok} | Unresolved/generic: {unresolved} | WARN: {len(warns)}")
    print(f"Resolution rate: {(n - unresolved) / n * 100:.1f}% | Hint-aligned rate: {ok / n * 100:.1f}%")
    if warns:
        print("\nWARN (resolved but family mismatch vs expected hints):")
        for w in warns:
            print(f"  • {w}")
    print("=" * 120)
    return 0 if unresolved == 0 and not warns else 1


if __name__ == "__main__":
    sys.exit(main())
