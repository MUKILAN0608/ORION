import os
import tempfile


def test_execution_lineage_tracks_stage_completion():
    from orion_execution_lineage import (
        append_stage_note,
        initialize_execution_lineage,
        mark_stage_completed,
        mark_stage_started,
        publication_safe_lineage_summary,
    )

    lineage = initialize_execution_lineage()
    mark_stage_started(lineage, 1, "mission_and_routing", details={"domains": 2})
    append_stage_note(lineage, 1, "mission_and_routing", "ontology", "immutable ontology graph attached")
    mark_stage_completed(lineage, 1, "mission_and_routing", metrics={"registry": "ocean_marine"})

    summary = publication_safe_lineage_summary(lineage)
    assert summary["completed"] == 1
    assert summary["stage_status"][0]["status"] == "completed"


def test_bundle_papers_to_refs_preserves_real_venue_metadata():
    from orion_vnext_system import _bundle_papers_to_refs

    refs = _bundle_papers_to_refs(
        [
            {
                "title": "Supply Chain Optimization Under Disruption",
                "published": "2025",
                "venue": "Transportation Research Part E",
                "journal": "Transportation Research Part E",
                "source": "semantic_scholar",
                "authors": [{"name": "A. Researcher"}],
                "publication_type": "journal-article",
                "external_ids": {"DOI": "10.1000/test"},
            }
        ]
    )
    assert refs[0]["venue"] == "Transportation Research Part E"
    assert refs[0]["source"] == "semantic_scholar"
    assert refs[0]["publication_type"] == "journal-article"


def test_plan_scaffold_sanitizer_removes_orion_blueprint_leakage():
    from orion_vnext_system import OrionVNextSystem

    cleaned = OrionVNextSystem._sanitize_methodology_scaffold(
        "[ORION X — MISSION-NATIVE METHODOLOGY BLUEPRINT (MANDATORY)]\n"
        "SCIENTIFIC GAP LOCK: gap_pending_from_literature\n"
        "PHASE 1 — template\n"
        "Deploy a decomposed optimization architecture for disruption-aware logistics.\n",
        {"summary_markdown": "Gap: weak disruption calibration."},
    )
    assert "MISSION-NATIVE METHODOLOGY BLUEPRINT" not in cleaned
    assert "gap_pending_from_literature" not in cleaned
    assert "decomposed optimization architecture" in cleaned


def test_publication_naturalization_hides_governance_terms():
    from report.publication_style import apply_publication_naturalization, detect_governance_leakage

    text = """
# ORION structured synthesis (dynamic)

[EXECUTION_GATE]
validator-first governance scaffold

## Pipeline warnings
- immutable execution order
- validator block

## Primary Scientific Narrative
The methodology emphasizes benchmark-grounded deployment analysis.
"""
    cleaned = apply_publication_naturalization(text, "Ocean forecasting")
    assert "validator-first" not in cleaned.lower()
    assert "execution gate" not in cleaned.lower()
    assert "pipeline warnings" not in cleaned.lower()
    assert "benchmark-grounded deployment analysis" in cleaned
    assert not detect_governance_leakage(cleaned)


def test_research_report_builder_produces_full_scientific_sections():
    from report.research_proposal_format import build_research_proposal_markdown

    report = build_research_proposal_markdown(
        {
            "topic": "Adaptive Cyber Threat Intelligence",
            "mission": "ORION vNext Mission\n- Topic: Adaptive Cyber Threat Intelligence",
            "goals": "Detect attack-path propagation and anomaly escalation in enterprise networks.",
            "constraints": "Latency budget under 100 ms; deployment in zero-trust environments.",
            "gap_dossier": "Gap 1: Existing systems underperform on cross-organization attack propagation.",
            "gap_intelligence": {"summary_markdown": "Unresolved bottlenecks include weak adversarial robustness and incomplete deployment realism."},
            "plan": "[PLAN SYNTHESIS BLOCKED — pre_generation]\nDesign graph-native threat reasoning with anomaly validation and zero-trust recovery loops.",
            "problem_statement_lock": {"statement": "Model enterprise threat propagation under adversarial drift.", "problem_tokens": ["threat", "graph"]},
            "benchmark_intelligence": {"mandatory_baselines": ["graph threat baseline"], "benchmark_risks": ["OOD attack drift"]},
            "evaluation": {"primary_metrics": ["F1", "latency"], "stress_tests": ["adversarial traffic injection"]},
            "ranked_references": [
                {"title": "Threat Propagation Graphs for Enterprise Defense", "venue": "IEEE Transactions on Dependable and Secure Computing", "year": "2025", "citations": "18"}
            ],
        }
    )
    for heading in (
        "## 1. Title",
        "## 2. Research Statement",
        "## 3. Executive Summary",
        "## 8. Research Gap Analysis",
        "## 14. Literature Synthesis",
        "## 18. Methodology Comparison",
        "## 21. Proposed Framework / Architecture",
        "## 31. Computational Requirements",
        "## 41. References",
        "## 50. Final Research Recommendation",
    ):
        assert heading in report
    assert report.count("\n## ") >= 50
    assert "plan synthesis blocked" not in report.lower()
    assert "immutable execution order" not in report.lower()
    assert "orion vnext mission" not in report.lower()
    assert "{'statement':" not in report


def test_research_report_builder_keeps_novelty_distinct_from_gap_summary():
    from report.research_proposal_format import build_research_proposal_markdown

    repeated_gap = "Current systems fail under sparse offshore sensor coverage and unstable cross-season drift."
    report = build_research_proposal_markdown(
        {
            "topic": "Ocean Current Forecasting Under Sparse Buoy Coverage",
            "goals": "Improve forecast reliability across seasonal domain shift.",
            "gap_dossier": repeated_gap,
            "gap_intelligence": {"summary_markdown": repeated_gap},
            "research_gap_contract": {"summary": repeated_gap},
            "novelty": repeated_gap,
            "novelty_validation": "Novelty is supported by contrastive anchor papers, explicit uncertainty calibration, and transfer validation across seasonal regimes.",
        }
    )

    novelty_section = report.split("## 24. Novelty Analysis", 1)[1].split("## 25. Innovation Potential Assessment", 1)[0]
    assert repeated_gap not in novelty_section
    assert "contrastive anchor papers" in novelty_section.lower()


def test_dynamic_report_builder_ignores_halt_stub_text():
    from report.dynamic_vnext_report import build_dynamic_vnext_report

    report = build_dynamic_vnext_report(
        {
            "topic": "Real-Time Logistics Risk Modeling",
            "final_report": "Final narrative synthesis was blocked because validator authority detected critical ontology or governance violations.",
            "plan": "Develop a disruption-aware routing and inventory reasoning model with bounded latency.",
            "gap_intelligence": {"summary_markdown": "Current evidence lacks robust rare-event logistics benchmarks."},
            "ranked_references": [
                {"title": "Supply Chain Disruption Graph Forecasting", "venue": "Transportation Research Part E", "year": "2024", "citations": "12"}
            ],
        }
    )
    assert "Final narrative synthesis was blocked" not in report
    assert "## 3. Executive Summary" in report
    assert "## 41. References" in report


def test_evidence_intelligence_avoids_generated_taxonomy_placeholders():
    from evidence_intelligence import enrich_reference_evidence

    row = enrich_reference_evidence(
        {
            "title": "Brain Tumor Prognosis With MRI Biomarkers",
            "summary": "Clinical MRI features are used for prognosis with multisite validation.",
            "methodology_family": "mission-native empirical methodology",
            "dominant_benchmark_family": "mission-derived benchmark family (explicit dataset required)",
        },
        topic="AI-Driven Brain Tumor Detection Segmentation Survival Prediction Framework",
    )

    assert "mission-native empirical methodology" not in str(row.get("methodology_family", "")).lower()
    assert "mission-derived benchmark family" not in str(row.get("dominant_benchmark_family", "")).lower()
    assert "brain" in str(row.get("methodology_family", "")).lower() or "tumor" in str(row.get("methodology_family", "")).lower()


def test_novelty_validation_includes_gap_coverage_and_contrastive_anchors():
    from agents.scientific_intelligence import validate_novelty_strength

    text = validate_novelty_strength(
        "Current studies lack multi-site robustness, uncertainty calibration, and prognosis-grounded evaluation.",
        [
            {
                "title": "Multisite Glioma Survival Modeling",
                "credibility_score": 0.72,
                "evidence_strength": 0.68,
                "citations": "27",
                "methodology_family": "Brain Tumor Survival - Multimodal MRI",
                "dominant_benchmark_family": "brain tumor prognosis benchmark",
                "venue": "Nature Scientific Reports",
            }
        ],
        topic="AI-Driven Brain Tumor Detection Segmentation Survival Prediction Framework",
        plan_text="Use multisite MRI cohorts, uncertainty calibration, robustness stress tests, and prognosis-aware evaluation baselines.",
        literature_intelligence={"research_saturation_estimate": 0.25},
    )

    lowered = text.lower()
    assert "gap coverage score" in lowered
    assert "contrastive anchor papers" in lowered
    assert "differentiation axes" in lowered


def test_ontology_native_filter_penalizes_cross_domain_family_drift():
    from integrations.literature.ontology_native_filter import score_ontology_native_entry

    score = score_ontology_native_entry(
        {
            "title": "Transaction Fraud Detection With Graph Neural Networks",
            "summary": "Banking transactions and fraud rings are modeled for risk scoring.",
        },
        "AI-Driven Brain Tumor Detection Segmentation Survival Prediction Framework",
        {"registry_key": "medical_imaging", "immutable_ontology_graph": {}},
    )

    assert score < 0.18


def test_ontology_native_filter_canonicalizes_registry_alias_before_penalty():
    from integrations.literature.ontology_native_filter import score_ontology_native_entry

    score = score_ontology_native_entry(
        {
            "title": "Adaptive intrusion detection with graph reasoning",
            "summary": "Cyber threat intelligence, intrusion detection, and graph-based attack analysis for enterprise security.",
        },
        "AI-Driven Intrusion Detection and Cyber Threat Intelligence System",
        {"registry_key": "intrusion_detection", "immutable_ontology_graph": {}},
    )

    assert score >= 0.18


def test_ensure_all_references_have_methodology_returns_for_missing_rows():
    from agents.scientific_intelligence import ensure_all_references_have_methodology

    refs = [
        {
            "title": "Adaptive intrusion detection with graph reasoning",
            "summary": "Cyber threat intelligence and intrusion detection for enterprise attack analysis.",
            "venue": "IEEE Transactions on Dependable and Secure Computing",
            "year": "2024",
        },
        {
            "title": "Explainable cyber threat intelligence for zero-day detection",
            "summary": "Explainable intrusion detection with uncertainty-aware analyst review.",
            "venue": "Computers & Security",
            "year": "2023",
        },
    ]
    enriched = ensure_all_references_have_methodology(
        refs,
        "AI-Driven Intrusion Detection and Cyber Threat Intelligence System",
        session_analysis={},
    )

    assert len(enriched) == 2
    assert all(str(r.get("methodology_family") or r.get("methodology") or "").strip() for r in enriched)


def test_plan_quality_adds_method_depth_signals():
    from agents.planner_agent import _enforce_plan_quality

    plan = _enforce_plan_quality(
        "1) Research Identity\n2) Hypothesis Set\n3) Gap-to-Solution Traceability Matrix\n4) Problem Formulation\n5) Dataset Strategy\n6) Method Design\n7) Evaluation Protocol\n8) Stress Testing\n9) Ontology-Native Execution Phases\n10) Risk Control\n11) Reproducibility & Packaging\n12) Expected Research Contribution",
        "AI-Driven Brain Tumor Detection Segmentation Survival Prediction Framework",
    )

    lowered = plan.lower()
    assert "data representation" in lowered
    assert "deployment interface" in lowered
    assert "uncertainty" in lowered


def test_build_authority_aware_queries_uses_lineage_terms():
    from integrations.literature.query_util import build_authority_aware_queries

    queries = build_authority_aware_queries(
        "AI-Based Ocean Current Prediction and Marine Climate Intelligence Framework",
        ontology_lock={
            "benchmark_card": {"mandatory_baselines": ["physics-informed baseline"]},
            "immutable_ontology_graph": {
                "methodology_lineage": ["physics-informed neural modeling"],
                "benchmark_lineage": {"allowed_metrics": ["RMSE", "NSE"]},
                "deployment_lineage": {"constraints": ["latency budget"]},
            },
        },
    )
    blob = " ".join(queries).lower()
    assert queries
    assert "physics" in blob
    assert "latency" in blob or "rmse" in blob


def test_domain_intelligence_contract_locks_breast_imaging_keywords():
    from config.orion_x_domain_intelligence import resolve_domain_intelligence

    intelligence = resolve_domain_intelligence(
        "Breast ultrasound lesion intelligence with BI-RADS reasoning and calcification screening"
    )

    assert intelligence["canonical_family"] == "medical_imaging"
    assert intelligence["resolved"] is True
    assert "medical imaging" in intelligence["scientific_domain"].lower()
    assert "medical imaging" in intelligence["primary_domain"].lower()
    assert intelligence["secondary_domain"]
    assert intelligence["subdomain_profile"] != "breast_imaging_ai"
    assert any(
        token in " ".join(hit.lower() for hit in intelligence["exact_keyword_hits"])
        for token in ("ultrasound", "lesion", "imaging")
    )
    assert intelligence["top_family_candidates"]
    assert intelligence["routing_confidence"] > 0
    assert intelligence["routing_rationale"]
    assert intelligence["query_variants"]


def test_domain_routing_prefers_geology_mining_over_generic_forecasting():
    from config.orion_x_domain_intelligence import resolve_domain_intelligence

    intelligence = resolve_domain_intelligence(
        "Autonomous mine hazard mapping with borehole sensing and subsurface instability forecasting"
    )

    assert intelligence["canonical_family"] == "geology_mining"
    assert intelligence["resolved"] is True
    assert any(candidate.get("family") == "geology_mining" for candidate in intelligence["top_family_candidates"])
    assert intelligence["top_family_candidates"][0]["family"] == "geology_mining"


def test_domain_routing_prefers_ocean_marine_over_generic_forecasting():
    from config.orion_x_domain_intelligence import resolve_domain_intelligence

    intelligence = resolve_domain_intelligence(
        "Physics-informed ocean current forecasting with sparse buoy assimilation and coastal operations support"
    )

    assert intelligence["canonical_family"] == "ocean_marine"
    assert intelligence["resolved"] is True
    assert any(candidate.get("family") == "ocean_marine" for candidate in intelligence["top_family_candidates"])
    assert intelligence["top_family_candidates"][0]["family"] == "ocean_marine"


def test_domain_routing_flags_hybrid_quantum_reinforcement_phrase_as_ambiguous():
    from config.orion_x_domain_intelligence import resolve_domain_intelligence

    intelligence = resolve_domain_intelligence(
        "quantum reinforcement learning with reinforcement learning benchmarks and hybrid policy optimization"
    )

    assert intelligence["resolved"] is True
    assert intelligence["ambiguity_flag"] is True
    assert intelligence["ambiguity_reason"]
    assert len(intelligence["top_family_candidates"]) >= 2


def test_publication_contracts_emit_gap_methodology_graph_and_dashboard():
    from research_contracts import build_publication_contracts

    payload = build_publication_contracts(
        {
            "topic": "Adaptive Cyber Threat Intelligence",
            "domain_intelligence": {
                "canonical_family": "cybersecurity",
                "scientific_domain": "Cybersecurity Intelligence",
                "exact_keyword_hits": ["intrusion", "siem", "soc"],
                "routing_confidence": 0.84,
                "routing_rationale": "Resolved from high-value cybersecurity aliases.",
                "top_family_candidates": [{"family": "cybersecurity", "score": 7}],
            },
            "gap_intelligence": {
                "unresolved_scientific_bottlenecks": ["Current IDS systems fail on multi-stage attack propagation."],
                "deployment_weaknesses": ["Real-time containment workflows remain underspecified."],
                "robustness_weaknesses": ["Robustness under adversarial drift remains weak."],
                "benchmark_limitations": ["Benchmark coverage over-emphasizes static attack corpora."],
                "literature_contradictions": ["Published evidence disagrees on cross-site generalization."],
            },
            "problem_statement_lock": {"problem_tokens": ["intrusion", "telemetry"]},
            "benchmark_intelligence": {"mandatory_baselines": ["graph threat baseline"]},
            "benchmark_family_lock": {"family": "intrusion detection benchmark"},
            "deployment_family_lock": {"family": "soc analyst operations"},
            "operational_environment_lock": {"robustness_constraints": ["alert_latency_budget"]},
            "infrastructure_assumptions_lock": {"assumptions": ["stream_processing_budget"]},
            "ranked_references": [
                {
                    "title": "Graph-based Threat Propagation for Enterprise SOCs",
                    "venue": "IEEE Transactions on Dependable and Secure Computing",
                    "year": "2025",
                    "citations": "24",
                    "relevance_score": 0.88,
                    "methodology_family": "Real-Time Intrusion Reasoning",
                    "dominant_benchmark_family": "enterprise ids benchmark",
                    "credibility_score": 0.82,
                }
            ],
            "evaluation": {"novelty_score": 0.71, "feasibility_score": 0.67},
        }
    )

    gap_contract = payload["research_gap_contract"]
    assert gap_contract["current_limitation"]
    assert gap_contract["operational_consequence"]

    domain_testing = payload["domain_testing_contract"]
    assert domain_testing["resolved_family"] == "cybersecurity"
    assert domain_testing["routing_confidence"] > 0

    blueprint = payload["methodology_blueprint"]
    assert blueprint["steps"]
    assert blueprint["edges"]
    assert blueprint["family"] == "cybersecurity"
    assert blueprint["design_principles"]
    assert blueprint["methodology_narrative"]
    assert blueprint["steps"][0]["rationale"]
    assert blueprint["steps"][0]["failure_modes"]

    graph = payload["literature_graph"]
    assert graph["paper_count"] == 1
    assert any(node.get("type") == "paper" for node in graph["nodes"])
    paper_nodes = [node for node in graph["nodes"] if node.get("type") == "paper"]
    assert paper_nodes[0]["publisher"]
    assert paper_nodes[0]["scientific_contribution"]

    landscape = payload["literature_landscape"]
    assert landscape["dominant_methodologies"]
    assert landscape["literature_consensus"]
    assert landscape["paper_analysis"]
    assert landscape["coverage_summary"]

    dashboard = payload["dashboard_contract"]
    assert len(dashboard["kpis"]) == 5
    assert dashboard["radar"]
    assert dashboard["methodology_complexity"] > 0


def test_methodology_blueprint_is_problem_gap_and_constraint_native():
    from research_contracts import build_publication_contracts

    payload = build_publication_contracts(
        {
            "topic": "Adaptive Cyber Threat Intelligence",
            "domain_intelligence": {
                "canonical_family": "cybersecurity",
                "scientific_domain": "Cybersecurity Intelligence",
                "secondary_domain": "Threat Analytics",
                "subdomain": "Security Telemetry",
                "exact_keyword_hits": ["intrusion", "siem", "soc telemetry"],
                "modality_labels": ["network telemetry", "soc events"],
            },
            "gap_intelligence": {
                "unresolved_scientific_bottlenecks": ["Current IDS systems fail on multi-stage attack propagation."],
                "deployment_weaknesses": ["SOC containment workflows remain underspecified under alert latency budget."],
                "robustness_weaknesses": ["Robustness under adversarial drift remains weak."],
                "benchmark_limitations": ["Benchmark coverage over-emphasizes static attack corpora."],
                "literature_contradictions": ["Published evidence disagrees on cross-site generalization."],
            },
            "problem_statement_lock": {
                "statement": "Model multi-stage intrusion propagation in enterprise SOC telemetry with bounded response time.",
                "problem_tokens": ["intrusion", "telemetry", "propagation"],
            },
            "benchmark_intelligence": {"mandatory_baselines": ["graph threat baseline", "siem rules baseline"]},
            "benchmark_family_lock": {"family": "intrusion detection benchmark"},
            "deployment_family_lock": {"family": "soc analyst operations"},
            "operational_environment_lock": {"robustness_constraints": ["alert_latency_budget", "adversarial_drift"]},
            "infrastructure_assumptions_lock": {"assumptions": ["stream_processing_budget", "siem_integration"]},
            "ranked_references": [
                {
                    "title": "Graph-based Threat Propagation for Enterprise SOCs",
                    "venue": "IEEE Transactions on Dependable and Secure Computing",
                    "year": "2025",
                    "citations": "24",
                    "relevance_score": 0.88,
                    "methodology_family": "Real-Time Intrusion Reasoning",
                    "dominant_benchmark_family": "enterprise ids benchmark",
                    "credibility_score": 0.82,
                }
            ],
        }
    )

    steps = payload["methodology_blueprint"]["steps"]
    subtitle_blob = " ".join(str(step.get("subtitle") or "") for step in steps).lower()
    title_blob = " ".join(str(step.get("title") or "") for step in steps).lower()

    assert "multi-stage intrusion propagation" in subtitle_blob or "attack propagation" in subtitle_blob
    assert "alert latency budget" in subtitle_blob or "stream processing budget" in subtitle_blob
    assert "soc analyst operations" in subtitle_blob
    assert "graph threat baseline" in subtitle_blob
    assert "reasoning design" in title_blob
    assert len(steps) >= 11
    assert "ablation protocol" in title_blob
    assert "decision policy" in title_blob or "oversight" in title_blob
    assert any(step.get("rationale") for step in steps)
    assert any(step.get("validation_focus") for step in steps)


def test_paper_store_round_trip_preserves_authority_metadata():
    import integrations.literature.paper_store as store

    with tempfile.TemporaryDirectory() as tmp:
        old_dir = os.environ.get("ORION_LITERATURE_CACHE_DIR")
        os.environ["ORION_LITERATURE_CACHE_DIR"] = tmp
        try:
            if store._CONN is not None:
                store._CONN.close()
            store._CONN = None
            store.upsert_papers(
                "topic-hash",
                [
                    {
                        "title": "Marine Forecasting With Physics-Informed Transformers",
                        "summary": "Benchmark-grounded marine forecasting study.",
                        "published": "2025",
                        "authors": [{"name": "A. Researcher"}],
                        "source": "semantic_scholar",
                        "citations": "42",
                        "doi": "10.1000/test",
                        "venue": "Nature Climate Change",
                        "publication_type": "journal-article",
                        "external_ids": {"CorpusId": "123"},
                        "url": "https://example.test/paper",
                    }
                ],
            )
            rows = store.load_recent_for_topic("topic-hash", limit=5)
            assert rows
            assert rows[0]["venue"] == "Nature Climate Change"
            assert rows[0]["publication_type"] == "journal-article"
            assert rows[0]["external_ids"]["CorpusId"] == "123"
        finally:
            if old_dir is None:
                os.environ.pop("ORION_LITERATURE_CACHE_DIR", None)
            else:
                os.environ["ORION_LITERATURE_CACHE_DIR"] = old_dir
            if store._CONN is not None:
                store._CONN.close()
            store._CONN = None


def test_gap_intelligence_populates_required_categories():
    from scientific_gap_intelligence import build_scientific_gap_intelligence

    gap = build_scientific_gap_intelligence(
        topic="Federated telecom resource optimization",
        ranked_refs=[
            {
                "title": "Secure aggregation for federated telecom optimization",
                "summary": "Throughput and latency are discussed, but reproducibility remains limited.",
                "venue": "IEEE Transactions on Network Science",
                "citations": "25",
                "published": "2024",
                "deployment_signals": ["latency_constraints"],
                "reproducibility_signal": 0.2,
                "experimental_rigor": 0.3,
                "credibility_score": 0.45,
            }
        ],
        literature_summary="However, deployment realism remains unclear and mixed evidence persists.",
        methodology_bundle={"underrepresented_methodologies": ["federated telecom resource optimization"]},
        benchmark_intelligence={"benchmark_risks": ["missing telecom-specific baselines"]},
        ontology_lock={"immutable_ontology_graph": {"infrastructure_assumptions_lock": {"constraints": ["sla budget"]}}},
    )
    assert gap["category_count"] >= 7
    assert gap["complete"] is True


def test_pre_generation_gate_blocks_incomplete_gap_intelligence():
    from config.orion_x_scientific_execution_core import initialize_phase_ledger
    from orion_execution_lineage import initialize_execution_lineage
    from orion_pre_generation import run_pre_generation_suppression_gate

    old_refs = os.environ.get("ORION_GATE_MIN_REFS")
    old_high = os.environ.get("ORION_LIT_MIN_HIGH_TIER")
    old_mean = os.environ.get("ORION_LIT_MEAN_CRED_MIN")
    old_weak = os.environ.get("ORION_LIT_MAX_WEAK_FRACTION")
    os.environ["ORION_GATE_MIN_REFS"] = "1"
    os.environ["ORION_LIT_MIN_HIGH_TIER"] = "0"
    os.environ["ORION_LIT_MEAN_CRED_MIN"] = "0.0"
    os.environ["ORION_LIT_MAX_WEAK_FRACTION"] = "1.0"
    try:
        ledger = initialize_phase_ledger()
        for idx in range(14):
            phase = f"phase_{idx}_"
            for key in list(ledger.keys()):
                if key.startswith(phase):
                    ledger[key]["completed"] = True
                    ledger[key]["status"] = "completed"
        gate = run_pre_generation_suppression_gate(
            topic="AI-Based Ocean Current Prediction and Marine Climate Intelligence Framework",
            ontology_lock={
                "registry_key": "ocean_marine",
                "benchmark_card": {},
                "immutable_ontology_graph": {
                    "immutable": True,
                    "scientific_domain_lock": "ocean_marine",
                    "problem_statement_lock": {"statement": "Predict ocean currents."},
                    "scientific_gap_lock": {"summary": "Current methods lose fidelity under sparse buoy coverage."},
                    "methodology_family_lock": "physics-informed neural modeling",
                    "benchmark_lineage": {"family": "ocean_marine", "allowed_metrics": ["RMSE"]},
                    "deployment_lineage": {"environment": "marine_operations", "constraints": ["latency budget"]},
                    "operational_environment_lock": {"environment": "marine_operations"},
                    "template_purge_active": True,
                    "failure_memory_lock": {"resolved": True},
                    "retrieval_whitelist_active": True,
                },
            },
            phase_ledger=ledger,
            execution_lineage=initialize_execution_lineage(),
            ranked_refs=[
                {
                    "title": "Physics-informed ocean forecasting with buoy assimilation",
                    "summary": "RMSE benchmark with reproducibility appendix and compute budget.",
                    "venue": "Nature",
                    "citations": "50",
                    "published": "2025",
                }
            ],
            literature_summary="Benchmark-grounded marine forecasting evidence.",
            gap_intelligence={"complete": False},
            methodology_bundle={"clusters": [{"label": "Physics-Constrained Ocean Forecasting"}]},
            previous_failure_memory={},
        )
        assert gate["allowed"] is False
        assert "gap_intelligence_incomplete" in gate["violations"]
    finally:
        if old_refs is None:
            os.environ.pop("ORION_GATE_MIN_REFS", None)
        else:
            os.environ["ORION_GATE_MIN_REFS"] = old_refs
        if old_high is None:
            os.environ.pop("ORION_LIT_MIN_HIGH_TIER", None)
        else:
            os.environ["ORION_LIT_MIN_HIGH_TIER"] = old_high
        if old_mean is None:
            os.environ.pop("ORION_LIT_MEAN_CRED_MIN", None)
        else:
            os.environ["ORION_LIT_MEAN_CRED_MIN"] = old_mean
        if old_weak is None:
            os.environ.pop("ORION_LIT_MAX_WEAK_FRACTION", None)
        else:
            os.environ["ORION_LIT_MAX_WEAK_FRACTION"] = old_weak


def test_pre_generation_gate_does_not_fail_on_future_phase_audit():
    from config.orion_x_scientific_execution_core import initialize_phase_ledger
    from orion_execution_lineage import initialize_execution_lineage, mark_stage_completed, mark_stage_started
    from orion_pre_generation import run_pre_generation_suppression_gate

    old_refs = os.environ.get("ORION_GATE_MIN_REFS")
    old_high = os.environ.get("ORION_LIT_MIN_HIGH_TIER")
    old_mean = os.environ.get("ORION_LIT_MEAN_CRED_MIN")
    old_weak = os.environ.get("ORION_LIT_MAX_WEAK_FRACTION")
    os.environ["ORION_GATE_MIN_REFS"] = "1"
    os.environ["ORION_LIT_MIN_HIGH_TIER"] = "0"
    os.environ["ORION_LIT_MEAN_CRED_MIN"] = "0.0"
    os.environ["ORION_LIT_MAX_WEAK_FRACTION"] = "1.0"
    try:
        ledger = initialize_phase_ledger()
        for phase in list(ledger.keys())[:14]:
            ledger[phase]["completed"] = True
            ledger[phase]["status"] = "completed"
        lineage = initialize_execution_lineage()
        for step_no, name in [(1, "mission_and_routing"), (2, "memory_web_quantum"), (3, "core_semantic_graph_agents"), (4, "goal_and_literature"), (5, "gap_and_novelty"), (6, "domain_experts"), (7, "fusion_and_hypotheses")]:
            mark_stage_started(lineage, step_no, name)
            mark_stage_completed(lineage, step_no, name)
        gate = run_pre_generation_suppression_gate(
            topic="AI-Based Ocean Current Prediction and Marine Climate Intelligence Framework",
            ontology_lock={
                "registry_key": "ocean_marine",
                "benchmark_card": {},
                "immutable_ontology_graph": {
                    "immutable": True,
                    "scientific_domain_lock": "ocean_marine",
                    "problem_statement_lock": {"statement": "Predict ocean currents."},
                    "scientific_gap_lock": {"summary": "Current methods lose fidelity under sparse buoy coverage."},
                    "methodology_family_lock": "physics-informed neural modeling",
                    "benchmark_lineage": {"family": "ocean_marine", "allowed_metrics": ["RMSE"]},
                    "deployment_lineage": {"environment": "marine_operations", "constraints": ["latency budget"]},
                    "operational_environment_lock": {"environment": "marine_operations"},
                    "template_purge_active": True,
                    "failure_memory_lock": {"resolved": True},
                    "retrieval_whitelist_active": True,
                },
            },
            phase_ledger=ledger,
            execution_lineage=lineage,
            ranked_refs=[
                {
                    "title": "Physics-informed ocean forecasting with buoy assimilation",
                    "summary": "RMSE benchmark with reproducibility appendix and compute budget.",
                    "venue": "Nature",
                    "citations": "50",
                    "published": "2025",
                }
            ],
            literature_summary="Benchmark-grounded marine forecasting evidence.",
            gap_intelligence={"complete": True, "summary_markdown": "gap summary"},
            methodology_bundle={"clusters": [{"label": "Physics-Constrained Ocean Forecasting"}]},
            previous_failure_memory={},
        )
        assert not any(str(v).startswith("phase_ledger_missing:phase_14") for v in gate["violations"])
        assert not any(str(v).startswith("phase_ledger_missing:phase_18") for v in gate["violations"])
    finally:
        if old_refs is None:
            os.environ.pop("ORION_GATE_MIN_REFS", None)
        else:
            os.environ["ORION_GATE_MIN_REFS"] = old_refs
        if old_high is None:
            os.environ.pop("ORION_LIT_MIN_HIGH_TIER", None)
        else:
            os.environ["ORION_LIT_MIN_HIGH_TIER"] = old_high
        if old_mean is None:
            os.environ.pop("ORION_LIT_MEAN_CRED_MIN", None)
        else:
            os.environ["ORION_LIT_MEAN_CRED_MIN"] = old_mean
        if old_weak is None:
            os.environ.pop("ORION_LIT_MAX_WEAK_FRACTION", None)
        else:
            os.environ["ORION_LIT_MAX_WEAK_FRACTION"] = old_weak


def test_pre_generation_gate_allows_borderline_literature_as_advisory():
    from orion_pre_generation import run_pre_generation_suppression_gate

    gate = run_pre_generation_suppression_gate(
        topic="Supply chain resilience optimization",
        ontology_lock={"immutable_ontology_graph": {"template_purge_active": True}},
        ranked_refs=[
            {
                "title": f"Paper {idx}",
                "venue": "Transportation Research Part E",
                "credibility_score": 0.41,
                "credibility_tier": "medium",
            }
            for idx in range(12)
        ],
        literature_summary="Operational literature with benchmark grounding.",
        gap_intelligence={"complete": True, "summary_markdown": "gap summary"},
        methodology_bundle={"clusters": [{"label": "Logistics Resource Optimization"}]},
    )
    assert gate["checks"]["literature_authority_ready"] is True
    assert not any(v.startswith("mean_literature_credibility") for v in gate["violations"])


def test_literature_governance_rejects_medium_tier_corpus_under_strict_policy():
    from literature_governance import validate_literature_governance

    refs = [
        {"title": f"Paper {idx}", "credibility_score": 0.41}
        for idx in range(12)
    ]
    ok, issues = validate_literature_governance(refs)
    assert ok is False
    assert "mean_literature_credibility_below_threshold" in issues or "insufficient_high_tier_venues" in issues


def test_semantic_methodology_reuse_flags_blocked_term_reuse():
    from semantic_methodology_reuse import assess_semantic_methodology_reuse

    audit = assess_semantic_methodology_reuse(
        topic="Climate-aware agricultural intelligence",
        text="Collect field data, train model, validate performance, and deploy the pipeline.",
        methodology_bundle={"clusters": [{"label": "Climate-Aware Agricultural Intelligence"}]},
        previous_failure_memory={"blocked_terms": ["train model"]},
    )
    assert audit["accepted"] is False
    assert any("previous_failure_term_reused" in r for r in audit["reasons"])


def test_scientific_lineage_clustering_uses_operational_context():
    from semantic_engine.literature_methodology_qipsr import analyze_literature_methodologies_ontology_native

    bundle = analyze_literature_methodologies_ontology_native(
        "AI-Based Ocean Current Prediction and Marine Climate Intelligence Framework",
        [
            {
                "title": "Physics-informed marine current forecasting with buoy assimilation",
                "summary": "A physics-informed neural modeling approach with RMSE evaluation and latency budget analysis.",
                "venue": "Nature Climate Change",
            },
            {
                "title": "Operational ocean current prediction under sparse satellite coverage",
                "summary": "Physics-informed neural modeling with RMSE and throughput analysis for marine operations.",
                "venue": "IEEE Journal of Oceanic Engineering",
            },
        ],
        ontology_lock={
            "immutable_ontology_graph": {
                "problem_statement_lock": {"problem_tokens": ["ocean", "current", "prediction"]},
                "scientific_gap_lock": {"gap_tokens": ["sparse", "satellite", "coverage"]},
                "methodology_family_lock": "physics-informed neural modeling",
                "benchmark_lineage": {"family": "ocean_marine"},
                "deployment_lineage": {"environment": "marine_operations"},
                "operational_environment": "marine_operations",
            }
        },
    )
    assert bundle["backend"] == "ontology_native_clustering"
    labels = [c["label"].lower() for c in bundle["clusters"]]
    assert labels
    assert any("marine" in label or "ocean" in label for label in labels)
    assert not any("ontology_native_cluster" in label for label in labels)


def test_evidence_ledger_builds_grounded_gap_and_methodology():
    from orion_evidence_ledger import (
        build_evidence_ledger,
        build_gap_dossier_from_evidence,
        build_methodology_plan_from_evidence,
        build_novelty_from_evidence,
    )

    ledger = build_evidence_ledger(
        topic="Marine current forecasting",
        ranked_refs=[
            {
                "title": "Physics-informed marine forecasting",
                "limitations": ["Sparse satellite assimilation under operational latency budgets"],
                "methodology_family": "physics-informed neural modeling",
                "dominant_benchmark_family": "ocean_marine",
                "deployment_signals": ["marine_operations"],
            }
        ],
        gap_intelligence={
            "operational_bottlenecks": ["latency-constrained assimilation"],
            "benchmark_gaps": ["weak cross-basin generalization"],
        },
        benchmark_family_lock={"family": "ocean_marine"},
        deployment_family_lock={"family": "marine_operations"},
    )
    gap = build_gap_dossier_from_evidence("Marine current forecasting", ledger)
    novelty = build_novelty_from_evidence("Marine current forecasting", ledger)
    plan = build_methodology_plan_from_evidence("Marine current forecasting", ledger)
    assert "GAP SYNTHESIS BLOCKED" not in gap
    assert "NOVELTY BLOCKED" not in novelty
    assert "PLAN SYNTHESIS BLOCKED" not in plan
    assert "latency" in gap.lower() or "assimilation" in gap.lower()
    assert ledger.get("evidence_rows")


def test_publication_adapter_preserves_legacy_fields():
    from orion_publication_adapter import build_legacy_compatible_payload

    payload = build_legacy_compatible_payload(
        {
            "topic": "Adaptive logistics resilience",
            "goals": "Reduce disruption recovery time",
            "research_gap_contract": {"summary": "Weak disruption calibration under sparse telemetry."},
            "methodology_blueprint": {"steps": [{"title": "Telemetry fusion", "detail": "Fuse sparse signals."}]},
            "overview_contract": {
                "topic": "Adaptive logistics resilience",
                "problem_statement": "Model disruption recovery.",
                "objectives": ["Cut recovery time"],
            },
            "output_summary_contract": {
                "conclusion_summary": "Recovery-time gap remains material.",
                "scientific_impact": "High operational value",
            },
            "final_report": "## 1. Title\nAdaptive logistics resilience",
            "ranked_references": [{"title": "Disruption-aware routing"}],
        }
    )
    assert payload["topic"] == "Adaptive logistics resilience"
    assert payload["gap_dossier"] == "Weak disruption calibration under sparse telemetry."
    assert payload["overview_contract"]["objectives"] == ["Cut recovery time"]
    assert payload["ranked_references"]


def test_report_runtime_scopes_retrieval_cache():
    from orion_report_runtime import create_report_runtime

    runtime_a = create_report_runtime("Topic A", user_id="user-1", workflow_id="wf-a")
    runtime_b = create_report_runtime("Topic B", user_id="user-1", workflow_id="wf-b")
    runtime_a.get_cache("retrieval")["key"] = "alpha"
    runtime_b.get_cache("retrieval")["key"] = "beta"
    assert runtime_a.get_cache("retrieval")["key"] == "alpha"
    assert runtime_b.get_cache("retrieval")["key"] == "beta"
    assert runtime_a.active_workflow_id == "wf-a"


def test_phase_transition_recovery_autocompletes_missing_phase_14():
    from orion_vnext_system import OrionVNextState, _assert_phase_transition_with_recovery
    from config.orion_x_scientific_execution_core import initialize_phase_ledger

    state = OrionVNextState(topic="Water leakage prediction")
    state.phase_ledger = initialize_phase_ledger()
    state.plan = "Evidence-led methodology with pressure-sensor fusion and leak localization validation."
    for phase in list(state.phase_ledger.keys()):
        if phase != "phase_14_problem_native_methodology_generation":
            state.phase_ledger[phase]["completed"] = True

    gate = _assert_phase_transition_with_recovery(
        state,
        "phase_16_scientific_writing",
        degraded=True,
        hard_fail=False,
    )
    assert state.phase_ledger["phase_14_problem_native_methodology_generation"]["completed"] is True
    assert gate.get("halt_recommended") is False


def test_render_contract_final_report_avoids_blocked_markers():
    from orion_vnext_system import OrionVNextState, _render_contract_final_report

    state = OrionVNextState(topic="Maritime anomaly detection")
    state.gap_dossier = "Operational blind spots remain under adversarial drift."
    state.novelty = "Distinct evidence-led novelty framing."
    state.plan = "Graph-native anomaly validation with deployment stress tests."
    state.ranked_references = [
        {"title": "Maritime anomaly graphs", "venue": "Ocean Engineering", "year": "2024"}
    ]
    state.gap_intelligence = {
        "summary_markdown": "Unresolved robustness gaps under sparse sensing.",
        "operational_bottlenecks": ["sparse sensing"],
    }
    report = _render_contract_final_report(state, state.topic)
    lowered = report.lower()
    assert "gap synthesis blocked" not in lowered
    assert "plan synthesis blocked" not in lowered
    assert "execution gate" not in lowered
    assert len(report) > 400
