"""Canonical priority order — mission ontology first, semantic similarity last."""

FINAL_PRIORITY_ORDER = [
    "mission_ontology",
    "ontology_lineage",
    "benchmark_lineage",
    "modality_lineage",
    "deployment_realism",
    "robustness_science",
    "literature_credibility",
    "semantic_continuity",
    "interdisciplinary_validation",
    "semantic_similarity",
]

# Routing / retrieval priority (embedding quarantined — similarity is last)
ROUTING_PRIORITY_ORDER = [
    "ontology_lineage",
    "benchmark_lineage",
    "modality_lineage",
    "deployment_lineage",
    "methodology_lineage",
    "semantic_similarity",
]
