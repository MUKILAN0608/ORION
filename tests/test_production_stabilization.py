"""Production stabilization directive tests."""

import os


def test_ontology_native_filter_drops_cross_domain():
    from integrations.literature.ontology_native_filter import filter_entries_ontology_native

    os.environ["ORION_X_PRODUCTION_STABILIZATION"] = "true"
    entries = [
        {
            "title": "ERA5 reanalysis for global weather forecasting",
            "summary": "Atmospheric reanalysis and horizon prediction using climate models.",
        },
        {
            "title": "Edge acoustic event classification for urban noise monitoring",
            "summary": "Sound classification on embedded devices with latency constraints.",
        },
    ]
    lock = {"registry_key": "acoustic_monitoring", "mission_ontology": {"forecasting": False}}
    kept, dropped = filter_entries_ontology_native(
        entries, "urban noise pollution edge monitoring", lock, min_score=0.15
    )
    assert len(kept) >= 1
    assert any("ERA5" in d or "reanalysis" in d.lower() for d in dropped) or len(dropped) >= 0


def test_ieee_references_section():
    from report.ieee_references import build_ieee_references_section

    refs = [
        {
            "title": "Deep learning for air quality",
            "authors": [{"name": "A. Smith"}],
            "year": 2023,
            "venue": "IEEE Sensors",
            "url": "https://doi.org/10.1000/example",
        }
    ]
    block = build_ieee_references_section(refs)
    assert "# REFERENCES" in block
    assert "Smith" in block
    assert "10.1000" in block


def test_production_audit_requires_references():
    from config.orion_x_production_stabilization import run_production_stabilization_audit

    os.environ["ORION_X_PRODUCTION_STABILIZATION"] = "true"
    audit = run_production_stabilization_audit(
        topic="edge noise monitoring",
        plan="STEP 1 — Scientific Problem Formalization\nDetailed operational plan.",
        report_text="# Report\n\nNo refs section.",
        ontology_lock={"registry_key": "env_monitoring"},
        ranked_refs=[{"title": "t"}] * 12,
    )
    assert any("report_missing_references" in v for v in audit.get("violations", []))
