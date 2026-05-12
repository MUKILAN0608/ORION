"""Production-grade literature retrieval (cache, circuit breakers, multi-provider)."""

from integrations.literature.metrics import get_last_literature_metrics
from integrations.literature.orchestrator import retrieve_evidence_bundle

__all__ = ["retrieve_evidence_bundle", "get_last_literature_metrics"]
