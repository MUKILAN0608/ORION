from agents.scientific_intelligence import ensure_all_references_have_methodology
from evidence_intelligence import attach_methodology_fields, enrich_reference_evidence


def test_attach_methodology_fields_keeps_existing_labels() -> None:
    ref = {
        "title": "A paper",
        "methodology_family": "graph neural network",
        "methodology": "graph neural network",
    }
    out = attach_methodology_fields(ref, "graph risk modeling")
    assert out["methodology_family"] == "graph neural network"
    assert out["methodology"] == "graph neural network"


def test_enrich_reference_evidence_keeps_existing_methodology() -> None:
    ref = {
        "title": "A paper",
        "summary": "Benchmark-driven graph model with calibration analysis.",
        "methodology_family": "graph neural network",
        "methodology": "graph neural network",
        "methodology_confidence": 0.8,
    }
    out = enrich_reference_evidence(ref, "graph risk modeling")
    assert out["methodology_family"] == "graph neural network"
    assert out["methodology"] == "graph neural network"
    assert float(out["evidence_strength"]) >= 0


def test_ensure_all_references_have_methodology_short_circuits_existing_labels() -> None:
    refs = [
        {
            "title": "Paper A",
            "methodology_family": "transformer",
            "methodology": "transformer",
        },
        {
            "title": "Paper B",
            "methodology_family": "graph neural network",
            "methodology": "graph neural network",
        },
    ]
    out = ensure_all_references_have_methodology(refs, "robust ml systems")
    assert [row["methodology_family"] for row in out] == [
        "transformer",
        "graph neural network",
    ]
