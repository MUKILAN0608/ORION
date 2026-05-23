"""Canonical priority order — mission ontology first, semantic similarity last."""

try:
    from config.orion_x_master_orchestration import (
        ORION_X_FINAL_PRIORITY,
        ORION_X_LITERATURE_PRIORITY,
        orion_x_deployable_master_enabled,
    )

    if orion_x_deployable_master_enabled():
        FINAL_PRIORITY_ORDER = list(ORION_X_FINAL_PRIORITY)
        ROUTING_PRIORITY_ORDER = list(ORION_X_LITERATURE_PRIORITY)
    else:
        raise ImportError("master disabled")
except ImportError:
    try:
        from config.orion_universal_failure_correction import (
            UNIVERSAL_FINAL_PRIORITY,
            UNIVERSAL_ROUTING_PRIORITY,
        )

        FINAL_PRIORITY_ORDER = list(UNIVERSAL_FINAL_PRIORITY)
        ROUTING_PRIORITY_ORDER = list(UNIVERSAL_ROUTING_PRIORITY)
    except ImportError:
        pass

if "FINAL_PRIORITY_ORDER" not in dir():
    FINAL_PRIORITY_ORDER = [
        "mission_ontology",
        "ontology_lineage",
        "benchmark_lineage",
        "modality_lineage",
        "deployment_realism",
        "robustness_science",
        "literature_credibility",
        "operational_realism",
        "reproducibility",
        "semantic_similarity",
    ]
    ROUTING_PRIORITY_ORDER = [
        "mission_ontology",
        "benchmark_lineage",
        "modality_lineage",
        "deployment_lineage",
        "operational_realism",
        "scientific_evidence",
        "semantic_similarity",
    ]
