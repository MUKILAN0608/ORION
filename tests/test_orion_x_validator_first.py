"""ORION X validator-first integration tests."""

import os

import pytest


@pytest.fixture(autouse=True)
def enable_deployable_master(monkeypatch):
    monkeypatch.setenv("ORION_X_ABSOLUTE_MASTER", "true")
    monkeypatch.setenv("ORION_X_DEPLOYABLE_MASTER", "true")


def test_extract_cluster_labels():
    from config.orion_x_validator_first import extract_cluster_labels

    bundle = {
        "clusters": [
            {"label": "Edge-Deployed Pollution Spectral Monitoring"},
            {"label": "Temporal Acoustic Event Classification"},
        ]
    }
    assert len(extract_cluster_labels(bundle)) == 2


def test_literature_drop_benchmark_leaks_default_on():
    from config.orion_x_validator_first import literature_drop_benchmark_leaks_enabled

    os.environ.pop("ORION_LIT_DROP_BENCHMARK_LEAK", None)
    assert literature_drop_benchmark_leaks_enabled() is True


def test_cluster_governance_flags_forbidden_label():
    from config.orion_x_validator_first import run_methodology_cluster_governance

    bundle = {"clusters": [{"label": "smart systems analytics"}]}
    gov = run_methodology_cluster_governance("air quality monitoring", bundle, {"registry_key": "env_monitoring"})
    assert gov["passed"] is False
    assert any("invalid_cluster" in v for v in gov["violations"])


def test_trust_gate_passes_cluster_labels(monkeypatch):
    from types import SimpleNamespace

    from config.orion_x_scientific_execution_core import EXECUTION_PHASES, initialize_phase_ledger
    from trust_execution_gate import evaluate_trust_execution_gate

    ledger = initialize_phase_ledger()
    for phase in EXECUTION_PHASES:
        ledger[phase]["completed"] = True
        ledger[phase]["status"] = "completed"
    state = SimpleNamespace(
        plan="deployment-aware calibration study with latency targets",
        ranked_references=[{"title": "t1"}] * 12,
        rl_gate={"rl_required": False},
        control_gate={"control_required": False},
        gap_dossier="gap",
        novelty="",
        literature_intelligence={"methodology_distribution": {"a": 1}, "benchmark_families_detected": ["f1"]},
        methodology_bundle={
            "clusters": [{"label": "Edge-Deployed Pollution Spectral Monitoring"}]
        },
        ontology_lock={"registry_key": "env_monitoring", "benchmark_card": {}},
        final_report="",
        phase_ledger=ledger,
    )
    monkeypatch.setenv("ORION_GATE_MIN_REFS", "8")
    gate = evaluate_trust_execution_gate(state, "urban air pollution edge monitoring")
    ultimate = gate.get("ultimate_governance") or {}
    master = ultimate.get("orion_x_master_orchestration") or {}
    assert "human_readable_clusters_validated" in (ultimate.get("checks") or {})
    assert (ultimate.get("checks") or {}).get("phase_ledger_complete") is True
