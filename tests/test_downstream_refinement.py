"""Tests for publication-grade downstream section refinement (domain-native)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict

from orion_downstream_refinement import (
    build_scientific_contribution_prose,
    refine_domain_classification,
    refine_publication_payload,
)

from tests.fixtures.downstream_domain_payloads import DOMAINS, aviation_payload, get_domain_payload
from tests.fixtures.downstream_report_renderer import (
    REPORT_OUTPUT_DIR,
    build_refined_result,
    build_ui_sections,
    write_domain_report,
)

AVIATION_TOPIC = aviation_payload()["topic"]

_FORBIDDEN_VISIBLE = (
    "novelty realism",
    "architecture stacking penalty",
    "field saturation estimate",
    "gap coverage score",
    "ontology-native execution",
    "evidence-led synthesis",
    "forecasting intelligence",
    "diagnostic evidence analytics",
    "problem-driven methodology",
    "mission-derived benchmark family",
    "governance advisory",
    "orchestration diagnostics",
)

_AVIATION_NATIVE_MARKERS = (
    "ads-b",
    "atc",
    "runway",
    "airspace",
    "aviation",
    "congestion",
    "rerout",
    "weather",
)

_CONTAMINATION_MARKERS = (
    "queueing theory",
    "warehouse logistics",
    "generic traffic prediction",
    "networking inheritance",
    "multimodal_ai",
)


def _aviation_pipeline_payload() -> Dict[str, Any]:
    payload = aviation_payload()
    payload.update(
        {
            "evaluation": {
                "novelty_score": 0.79,
                "feasibility_score": 0.71,
                "score_breakdown": {"gap_coverage": 0.55},
            },
            "novelty": "Novelty realism score 0.79; architecture stacking penalty applied.",
            "plan": "Problem-Driven Methodology (from problem statement, gap, and constraints)\n- placeholder",
        }
    )
    return payload


def _assert_no_leakage(*texts: str) -> None:
    blob = " ".join(t for t in texts if t).lower()
    for term in _FORBIDDEN_VISIBLE:
        assert term not in blob, f"orchestration leakage: {term!r}"


def _assert_aviation_native(*texts: str) -> None:
    blob = " ".join(t for t in texts if t).lower()
    assert any(m in blob for m in _AVIATION_NATIVE_MARKERS), (
        "expected aviation-native terminology in downstream prose"
    )
    for bad in _CONTAMINATION_MARKERS:
        assert bad not in blob, f"domain contamination: {bad!r}"


def _collect_downstream_text(payload: Dict[str, Any]) -> str:
    overview = payload.get("overview_contract") or {}
    gap = payload.get("research_gap_contract") or {}
    blueprint = payload.get("methodology_blueprint") or {}
    summary = payload.get("output_summary_contract") or {}
    parts = [
        str(payload.get("novelty") or ""),
        str(payload.get("novelty_validation") or ""),
        str(payload.get("plan") or ""),
        str(payload.get("gap_dossier") or gap.get("summary") or ""),
        str(payload.get("deployment_realism_narrative") or ""),
        str(payload.get("dataset_benchmark_narrative") or ""),
        str(payload.get("literature_review_narrative") or ""),
        str(payload.get("stress_testing_narrative") or ""),
        str(payload.get("reproducibility_narrative") or ""),
        str(summary.get("conclusion_summary") or ""),
        str(overview.get("problem_statement") or ""),
        str(blueprint.get("methodology_narrative") or ""),
        str(payload.get("references_section") or ""),
        str(payload.get("literature_review_narrative") or ""),
    ]
    domain = payload.get("domain_intelligence") or {}
    for key in ("primary_domain", "secondary_domain", "subdomain", "application_domain"):
        parts.append(str(domain.get(key) or ""))
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------


def test_aviation_domain_classification_labels():
    domain = {"canonical_family": "aviation_intelligence", "scientific_domain": "networking"}
    labels = refine_domain_classification(domain, AVIATION_TOPIC)
    assert labels["primary_domain"] == "Aviation Operational Systems"


def test_domain_classification_overrides_multimodal_misroute():
    """Live pipeline may mis-route to multimodal_ai; refinement must restore aviation from topic."""
    domain = {
        "canonical_family": "multimodal_ai",
        "primary_domain": "Multimodal Ai",
        "subdomain": "ai coordination systems",
    }
    labels = refine_domain_classification(domain, AVIATION_TOPIC)
    assert labels["primary_domain"] == "Aviation Operational Systems"
    assert "multimodal" not in labels["primary_domain"].lower()
    assert labels["secondary_domain"] == "Air Traffic Management Engineering"
    assert "Real-Time Air Traffic Congestion Prediction" in labels["subdomain"]
    assert "networking" not in labels["primary_domain"].lower()
    assert "logistics" not in labels["application_domain"].lower()


def test_refine_payload_scrubs_orchestration_and_scores():
    out = refine_publication_payload(_aviation_pipeline_payload())
    assert out["domain_intelligence"]["primary_domain"] == "Aviation Operational Systems"
    assert "novelty realism" not in str(out.get("novelty", "")).lower()
    plan_text = str(out.get("plan", ""))
    assert (
        "Domain-physics methodology" in plan_text
        or "Systems workflow" in plan_text
        or "Operational workflow" in plan_text
    )
    assert "→" in plan_text or "ADS-B" in plan_text or "ads-b" in plan_text.lower() or "broker" in plan_text.lower()
    assert out.get("deployment_realism_narrative")
    assert out.get("dataset_benchmark_narrative")
    assert out.get("stress_testing_narrative")
    assert out.get("reproducibility_narrative")
    eval_block = out.get("evaluation")
    assert eval_block is None or "novelty_score" not in eval_block


def test_verdict_does_not_restate_research_gap():
    from research_contracts import build_publication_contracts

    out = build_publication_contracts(_aviation_pipeline_payload())
    gap = str((out.get("research_gap_contract") or {}).get("summary") or "")
    verdict = str((out.get("output_summary_contract") or {}).get("conclusion_summary") or "")
    assert gap and verdict
    gap_tokens = set(re.findall(r"[a-z]{5,}", gap.lower()))
    verdict_tokens = set(re.findall(r"[a-z]{5,}", verdict.lower()))
    overlap = len(gap_tokens & verdict_tokens) / max(len(gap_tokens), 1)
    assert overlap < 0.4, "verdict should not paraphrase the gap section"
    assert "deployment-readiness" in verdict.lower() or "deployment readiness" in verdict.lower()


def test_infrastructure_placeholders_translated():
    payload = _aviation_pipeline_payload()
    payload["novelty"] = "Uses fusion_pipeline and operator_review_loop across multiple_modalities."
    out = refine_publication_payload(payload)
    blob = str(out.get("novelty", "")).lower()
    assert "fusion_pipeline" not in blob
    assert "operator_review_loop" not in blob
    assert "ads-b" in blob or "runway" in blob or "atc" in blob


def test_cyber_contribution_prose_is_domain_native():
    text = build_scientific_contribution_prose(
        "SOC threat correlation",
        "cyber",
        {"scientific_weakness": "x", "operational_consequence": "y"},
    )
    assert "EDR" in text
    assert "queueing" not in text.lower()


# ---------------------------------------------------------------------------
# Integration: full publication contracts + legacy adapter (aviation)
# ---------------------------------------------------------------------------


def test_aviation_publication_contracts_downstream_sections():
    """End-to-end: gap contract + downstream refinement for a realistic aviation mission."""
    from research_contracts import build_publication_contracts

    payload = build_publication_contracts(_aviation_pipeline_payload())

    # Domain classification
    domain = payload["domain_intelligence"]
    assert domain["primary_domain"] == "Aviation Operational Systems"
    assert domain["secondary_domain"] == "Air Traffic Management Engineering"

    # Research gap — publication prose, not numbered orchestration scaffold
    gap_contract = payload["research_gap_contract"]
    summary = str(gap_contract.get("summary") or "")
    assert len(summary) > 200
    assert summary.count(".") >= 2, "gap summary should be substantive prose"
    assert "1) Current systems" not in summary
    _assert_no_leakage(summary)
    _assert_aviation_native(summary)

    # Downstream narratives present
    assert payload.get("deployment_realism_narrative")
    assert payload.get("dataset_benchmark_narrative")
    assert payload.get("literature_review_narrative")
    assert payload.get("stress_testing_narrative")
    assert payload.get("reproducibility_narrative")
    assert payload.get("references_section")

    lit = str(payload.get("literature_review_narrative") or "")
    assert "[1]" in lit or "Graph Spatiotemporal" in lit
    assert "Key finding" in lit or "Methodology:" in lit or "Senior reviewer synthesis" in lit or "Contribution:" in lit

    novelty = str(payload.get("novelty") or "")
    assert "Novelty relative to anchor literature" in novelty or "contribution" in novelty.lower()

    refs = str(payload.get("references_section") or "")
    assert "Graph Spatiotemporal" in refs or "[1]" in refs

    plan = str(payload.get("plan") or "")
    assert (
        "Domain-physics methodology" in plan
        or "Systems workflow" in plan
        or "Operational workflow" in plan
    )
    assert "→" in plan or "ADS-B" in plan or "ads-b" in plan.lower() or "broker" in plan.lower()

    overview = payload["overview_contract"]
    assert overview.get("domain_classification", {}).get("primary_domain") == "Aviation Operational Systems"
    problem = str(overview.get("problem_statement") or "")
    assert problem
    assert AVIATION_TOPIC.lower() not in problem.lower() or "operational problem" in problem.lower()

    novelty = str(payload.get("novelty") or "")
    assert novelty
    _assert_no_leakage(novelty)
    _assert_aviation_native(novelty)

    verdict = str((payload.get("output_summary_contract") or {}).get("conclusion_summary") or "")
    assert verdict
    _assert_no_leakage(verdict)

    landscape = payload.get("literature_landscape") or {}
    dominant = list(landscape.get("dominant_methodologies") or [])
    assert dominant
    assert not any("forecasting intelligence" in str(x).lower() for x in dominant)

    _assert_no_leakage(_collect_downstream_text(payload))
    _assert_aviation_native(_collect_downstream_text(payload))

    eval_block = payload.get("evaluation")
    assert eval_block is None or not any(
        k in (eval_block or {}) for k in ("novelty_score", "feasibility_score", "score_breakdown")
    )


def test_aviation_legacy_adapter_exposes_refined_sections():
    """Legacy API payload used by the frontend must carry refined downstream fields."""
    from orion_publication_adapter import build_legacy_compatible_payload
    from research_contracts import build_publication_contracts

    seeded = build_publication_contracts(_aviation_pipeline_payload())
    payload = build_legacy_compatible_payload(seeded)

    assert payload["topic"] == AVIATION_TOPIC
    assert payload["domain_intelligence"]["primary_domain"] == "Aviation Operational Systems"

    gap = str(payload.get("gap_dossier") or "")
    assert gap
    _assert_aviation_native(gap)

    for field in (
        "deployment_realism_narrative",
        "dataset_benchmark_narrative",
        "literature_review_narrative",
        "stress_testing_narrative",
        "reproducibility_narrative",
    ):
        value = str(payload.get(field) or "")
        assert value, f"missing {field}"
        _assert_aviation_native(value)

    clusters = list(payload.get("cluster_names") or [])
    assert clusters
    assert any("traffic" in c.lower() or "rerout" in c.lower() or "runway" in c.lower() or "ads" in c.lower() for c in clusters)
    assert not any(re.search(r"variant\s*\d+", c, re.I) for c in clusters)

    _assert_no_leakage(_collect_downstream_text(payload))


def test_aviation_research_proposal_markdown_includes_domain_native_sections():
    """Markdown report should surface refined narratives, not generic networking baselines."""
    from orion_publication_adapter import build_legacy_compatible_payload
    from report.research_proposal_format import build_research_proposal_markdown
    from research_contracts import build_publication_contracts

    refined = build_legacy_compatible_payload(build_publication_contracts(_aviation_pipeline_payload()))
    markdown = build_research_proposal_markdown(refined)

    assert "Aviation Operational Systems" in markdown
    assert "Air Traffic Management Engineering" in markdown
    _assert_aviation_native(markdown)
    _assert_no_leakage(markdown)

    # Benchmark section should not promote filtered networking baseline
    assert "generic networking throughput baseline" not in markdown.lower()

    # Domain-native methodology from refined plan
    assert (
        "Domain-physics methodology" in markdown
        or "Operational workflow" in markdown
        or "ADS-B" in markdown
        or "broker" in markdown.lower()
    )


def test_render_onscreen_reports_for_all_domains():
    """Write HTML reports you can open in a browser (same 11 sections as the UI)."""
    out_dir = REPORT_OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    for domain in DOMAINS:
        html_path = write_domain_report(domain, output_dir=out_dir, print_terminal=False)
        assert html_path.exists()
        assert html_path.stat().st_size > 500

        result = build_refined_result(domain)
        sections = build_ui_sections(result)
        assert len(sections) >= 8, f"{domain}: expected most UI sections populated, got {len(sections)}"

        text = "\n".join(body for _, body in sections).lower()
        assert "novelty realism" not in text
        assert "problem-driven methodology" not in text

        if domain == "aviation":
            assert "aviation operational systems" in text
            assert "ads-b" in text or "atc" in text
        elif domain == "industrial":
            assert "ppe" in text or "factory" in text
        elif domain == "cyber":
            assert "edr" in text or "soc" in text
        elif domain == "medical":
            assert "radiology" in text or "mammography" in text or "clinical" in text

    index = out_dir / "index.html"
    links = "\n".join(
        f'<li><a href="{d}_report.html">{d.title()} domain report</a></li>' for d in DOMAINS
    )
    index.write_text(
        f"<!DOCTYPE html><html><head><meta charset=utf-8>"
        f"<title>ORION downstream report previews</title></head><body>"
        f"<h1>ORION X downstream report previews (fixtures)</h1>"
        f"<p>For live pipeline output run: "
        f"<code>python3 scripts/run_orion_live_report.py --domain aviation --open</code></p>"
        f"<ul>{links}</ul></body></html>",
        encoding="utf-8",
    )
    assert index.exists()
