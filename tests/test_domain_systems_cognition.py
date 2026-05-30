"""Regression tests for domain-physics systems synthesis across core and niche families."""

from __future__ import annotations

import re
import unittest

from orion_domain_physics_engine import compose_physics, enrich_cognition_context, resolve_registry_family
from orion_domain_systems_cognition import apply_domain_systems_synthesis
from orion_downstream_refinement import refine_publication_payload, sanitize_publication_payload
from orion_scientific_cognition import build_cognition_context, generate_publication_clusters

_FORBIDDEN = re.compile(
    r"(?i)(execution gate|validator trace|orchestration diagnostic|synthesis halted|middleware artifact)"
)

_CORE_DOMAINS = (
    (
        "Real-Time Airport Baggage Tracking with RFID Dropout Recovery",
        {"canonical_family": "airport_operations", "immutability_profile": "airport_logistics"},
    ),
    (
        "ADS-B Congestion Forecasting for Multi-Airport Metroplex Rerouting",
        {"canonical_family": "aviation_intelligence", "immutability_profile": "aviation"},
    ),
    (
        "Multi-Site Mammography Screening with Scanner Drift Harmonization",
        {"canonical_family": "medical_imaging", "immutability_profile": "medical_imaging"},
    ),
    (
        "SOC Lateral Movement Detection under Schema Drift",
        {"canonical_family": "cybersecurity", "immutability_profile": "cyber"},
    ),
    (
        "Harbor Berth Scheduling under AIS Dropout and Sea-State Congestion",
        {"canonical_family": "ocean_marine", "immutability_profile": "maritime"},
    ),
    (
        "Multi-Echelon Retail Demand Forecasting with Promotional Lift",
        {"canonical_family": "forecasting", "immutability_profile": "forecasting"},
    ),
)

_NICHE_DOMAINS = (
    (
        "Hepatic Fibrosis Staging from Multi-Site MRI under Reader Fatigue",
        {"canonical_family": "radiology_ai", "immutability_profile": "medical_imaging"},
    ),
    (
        "Semiconductor Wafer Defect Detection on Factory Floor Edge GPUs",
        {"canonical_family": "manufacturing_quality", "immutability_profile": "industrial"},
    ),
    (
        "Wildfire Perimeter Propagation under Smoke Plume Sensor Dropout",
        {"canonical_family": "environmental_monitoring", "immutability_profile": "disaster"},
    ),
    (
        "Factory PPE Compliance Monitoring with Hazard Zone Occlusion",
        {"canonical_family": "lending_credit", "immutability_profile": "industrial"},
    ),
)


def _minimal_payload(topic: str, domain: dict) -> dict:
    return {
        "topic": topic,
        "constraints": "sub-second latency; multi-site reliability",
        "domain_intelligence": domain,
        "ranked_references": [
            {
                "title": f"Benchmark study on {topic[:40]}",
                "limitations": "Offline splits omit broker failover and synchronization stress.",
            }
        ],
        "research_gap_contract": {"summary": "Deployment KPIs under noisy telemetry remain under-specified."},
    }


def _assert_systems_layer(out: dict) -> None:
    audit = out.get("_domain_systems_cognition") or {}
    assert audit.get("profile"), "expected systems profile"
    assert audit.get("physics_modeled"), "expected composed physics terms"
    plan = str(out.get("plan") or "")
    assert "broker" in plan.lower() or "stream" in plan.lower()
    assert "propagation" in plan.lower() or "physics" in plan.lower()
    deploy = str(out.get("deployment_realism_narrative") or "")
    assert "failover" in deploy.lower() or "edge" in deploy.lower()
    verdict = str(out.get("executive_summary") or "")
    assert len(verdict) > 80
    for field in (plan, deploy, verdict, str(out.get("literature_review_narrative") or "")):
        assert not _FORBIDDEN.search(field), f"orchestration leak: {field[:120]}"


class DomainSystemsCognitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.core_domains = _CORE_DOMAINS
        cls.niche_domains = _NICHE_DOMAINS

    def test_domain_systems_synthesis_core_and_niche(self) -> None:
        for topic, domain in self.core_domains + self.niche_domains:
            with self.subTest(topic=topic[:50]):
                payload = _minimal_payload(topic, domain)
                ctx = build_cognition_context(payload)
                out = apply_domain_systems_synthesis(payload, ctx)
                _assert_systems_layer(out)

    def test_niche_families_compose_native_physics(self) -> None:
        for topic, domain in self.niche_domains:
            with self.subTest(topic=topic[:50]):
                ctx = enrich_cognition_context(build_cognition_context(_minimal_payload(topic, domain)), topic)
                phys = compose_physics(ctx, topic)
                propagation = list(phys.get("propagation") or ())
                self.assertGreaterEqual(len(propagation), 3)
                joined = " ".join(propagation).lower()
                if "forecast" not in topic.lower():
                    self.assertNotIn("promotional-lift shock propagation", joined)

    def test_factory_ppe_registry_family_corrected(self) -> None:
        topic = "Factory PPE Compliance Monitoring with Hazard Zone Occlusion"
        domain = {"canonical_family": "lending_credit", "immutability_profile": "industrial"}
        family = resolve_registry_family(topic, domain, profile="industrial")
        self.assertNotEqual(family, "lending_credit")
        self.assertIn(
            family,
            {"industrial_phm", "manufacturing_quality", "occupational_safety", "industrial_safety"},
        )

    def test_cluster_labels_reject_metric_lead(self) -> None:
        topic = "Multi-Echelon Retail Demand Forecasting with Promotional Lift"
        ctx = build_cognition_context(_minimal_payload(topic, {"canonical_family": "forecasting"}))
        names = generate_publication_clusters(topic, ctx, limit=6)
        self.assertTrue(names)
        for name in names:
            self.assertIsNone(re.match(r"^(?:CRPS|MAPE|RMSE|MAE)\b", name, re.I), msg=name)

    def test_sanitize_publication_payload_scrubs_halt_messages(self) -> None:
        dirty = {
            "topic": "Test Topic",
            "publication_readiness": "Skipped: execution gate halted before narrative synthesis.",
            "final_report": "# ORION — synthesis halted (execution gate)\n\nPartial content.",
            "executive_summary": "Valid scientific verdict without halt markers.",
        }
        clean = sanitize_publication_payload(dirty)
        self.assertNotIn("execution gate", str(clean.get("publication_readiness", "")).lower())
        self.assertNotIn("synthesis halted", str(clean.get("final_report", "")).lower())
        self.assertTrue(clean["publication_readiness"])

    def test_refine_publication_payload_end_to_end(self) -> None:
        topic = "Harbor Berth Scheduling under AIS Dropout"
        out = refine_publication_payload(
            _minimal_payload(topic, {"canonical_family": "ocean_marine", "immutability_profile": "maritime"})
        )
        _assert_systems_layer(out)
        self.assertTrue(out.get("cluster_names"))


    def test_pharma_gmp_routes_industrial_not_aviation(self) -> None:
        topic = "Pharmaceutical Batch GMP Deviation Detection on Manufacturing Lines"
        from orion_domain_specialized_agents import select_specialized_agent, topic_term_match
        from orion_quantum_domain_nlp import resolve_quantum_domain
        from config.orion_x_domain_registry import resolve_domain_family

        self.assertFalse(topic_term_match(topic.lower(), "atc"))
        family = resolve_domain_family(topic)
        self.assertIn(family, {"pharma_manufacturing", "pharmaceutical_engineering"})
        qnlp = resolve_quantum_domain(topic)
        self.assertEqual(qnlp.get("immutability_profile"), "industrial")
        self.assertNotEqual(qnlp.get("canonical_family"), "aviation_intelligence")
        agent = select_specialized_agent(topic, registry_family=family)
        self.assertIn(agent.get("agent_id"), {"industrial", "pharma_manufacturing", "pharmaceutical_engineering"})
        self.assertEqual(agent.get("immutability_profile"), "industrial")

        out = refine_publication_payload(
            _minimal_payload(topic, {"canonical_family": "lending_credit", "immutability_profile": "industrial"})
        )
        blob = " ".join(
            str(out.get(k) or "")
            for k in ("plan", "deployment_realism_narrative", "stress_testing_narrative", "executive_summary")
        ).lower()
        self.assertNotIn("ads-b", blob)
        self.assertNotIn("runway", blob)
        audit = out.get("_domain_systems_cognition") or {}
        self.assertEqual(audit.get("profile"), "industrial")


class DomainRuntimeWiringTests(unittest.TestCase):
    def test_wire_domain_runtime_sets_profile_and_testing_contract(self) -> None:
        from orion_domain_runtime import wire_domain_runtime_context

        topic = "Real-Time Defect Detection on PCB Assembly Lines Using Multi-Camera Computer Vision"
        wired = wire_domain_runtime_context({"topic": topic})
        di = wired.get("domain_intelligence") or {}
        dt = wired.get("domain_testing_contract") or {}
        self.assertNotEqual(di.get("canonical_family"), "unresolved_domain")
        self.assertNotEqual(di.get("immutability_profile"), "general")
        self.assertEqual(di.get("immutability_profile"), dt.get("immutability_profile"))
        self.assertEqual(di.get("canonical_family"), dt.get("resolved_family"))
        self.assertTrue(wired.get("report_runtime", {}).get("domain_wired"))

    def test_wire_corrects_shallow_family_with_native_profile(self) -> None:
        from orion_domain_runtime import wire_domain_runtime_context

        topic = "Factory PPE Compliance Monitoring with Hazard Zone Occlusion"
        wired = wire_domain_runtime_context(
            {"topic": topic, "domain_intelligence": {"canonical_family": "lending_credit"}}
        )
        family = str((wired.get("domain_intelligence") or {}).get("canonical_family") or "")
        profile = str((wired.get("domain_intelligence") or {}).get("immutability_profile") or "")
        self.assertNotEqual(family, "lending_credit")
        self.assertEqual(profile, "industrial")


if __name__ == "__main__":
    unittest.main()
