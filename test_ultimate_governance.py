"""Unit tests for ORION vULTIMATE governance layer."""

from orion_governance import detect_metric_ontology_conflict, evaluate_ultimate_governance
from orion_strict_mode import (
    mission_native_security_streaming_classification,
    task_invokes_canonical_forecast_math,
)


def test_cyber_ids_blocks_forecast_math():
    topic = "Network intrusion detection on CICIDS2017 with streaming packet classification"
    assert mission_native_security_streaming_classification(topic)
    assert not task_invokes_canonical_forecast_math(topic)
    conflicts = detect_metric_ontology_conflict(topic, "Evaluate with RMSE and MAE across horizons using PSH.")
    assert conflicts
    gate = evaluate_ultimate_governance(topic=topic, plan="RMSE and PSH diebold-mariano", ranked_refs=[{}] * 5)
    assert not gate["checks"]["no_forecasting_template_inheritance"]


def test_pm25_forecast_allows_forecast_math():
    topic = "AI-based multi-horizon PM2.5 forecasting with OpenAQ and ERA5"
    assert task_invokes_canonical_forecast_math(topic)
    gate = evaluate_ultimate_governance(
        topic=topic,
        plan="PSH and Diebold-Mariano at alpha=0.05 with MAE horizons",
        ranked_refs=[{"title": "x"}] * 6,
    )
    assert gate["checks"]["no_forecasting_template_inheritance"]


def test_rl_blocked_without_gate():
    topic = "Clinical text classification for ICD coding"
    gate = evaluate_ultimate_governance(
        topic=topic,
        plan="Use PPO policy gradient with actor-critic reward engineering",
        ranked_refs=[{"title": "bert clinical"}] * 6,
        rl_gate={"rl_required": False},
    )
    assert not gate["checks"]["no_unnecessary_rl_expansion"]


def test_literature_credibility_ranks_cited_venue_higher():
    from literature_governance import score_paper_credibility

    weak = score_paper_credibility({"title": "A method", "venue": "arxiv", "citations": "0"})
    strong = score_paper_credibility(
        {"title": "Benchmark study", "venue": "NeurIPS", "citations": "120"}
    )
    assert strong["credibility_score"] > weak["credibility_score"]


def test_architecture_stacking_penalized():
    from agents.scientific_intelligence import detect_architecture_stacking_novelty

    penalty, flags = detect_architecture_stacking_novelty(
        "We propose MARL with PPO and graph neural communication-aware RL fusion."
    )
    assert penalty > 0.2
    assert flags


def test_abstract_drives_methodology_not_title_only():
    from evidence_intelligence import infer_methodology_family

    meta = infer_methodology_family(
        "Traffic flow prediction\n"
        "We propose a proximal policy optimization agent with reward shaping for network intrusion detection on CICIDS2017.",
        "network intrusion detection",
    )
    assert "intrusion" in meta["methodology_family"].lower() or "reinforcement" in meta["methodology_family"].lower()
    assert meta["methodology_confidence"] >= 0.5


def test_validator_strips_ppo_when_rl_gate_false():
    from validator_authority import enforce_validator_over_generator

    plan = "Method: PPO with actor-critic reward engineering for classification."
    fixed, rep = enforce_validator_over_generator(plan, rl_required=False, control_required=False)
    assert "ppo" not in fixed.lower()
    assert rep.get("enforced")


if __name__ == "__main__":
    test_cyber_ids_blocks_forecast_math()
    test_pm25_forecast_allows_forecast_math()
    test_rl_blocked_without_gate()
    test_literature_credibility_ranks_cited_venue_higher()
    test_architecture_stacking_penalized()
    test_abstract_drives_methodology_not_title_only()
    test_validator_strips_ppo_when_rl_gate_false()
    print("ORION vULTIMATE governance tests: PASS")
