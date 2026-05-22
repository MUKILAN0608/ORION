"""Central registry for optional expansion-layer dependencies."""

from __future__ import annotations

import importlib.util
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

logger = logging.getLogger("orion.expansion.capabilities")


def _spec(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ModuleNotFoundError, ValueError, ImportError):
        return False


@dataclass
class CapabilityStatus:
    name: str
    available: bool
    version: str = ""
    install_hint: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "available": self.available,
            "version": self.version,
            "install_hint": self.install_hint,
        }


def _version(mod_name: str) -> str:
    try:
        mod = importlib.import_module(mod_name)
        return str(getattr(mod, "__version__", "") or "")
    except Exception:
        return ""


@dataclass
class ExpansionCapabilities:
    """Probe all optional stacks once at startup."""

    orchestration: List[CapabilityStatus] = field(default_factory=list)
    multimodal: List[CapabilityStatus] = field(default_factory=list)
    observability: List[CapabilityStatus] = field(default_factory=list)
    analytics: List[CapabilityStatus] = field(default_factory=list)
    graph: List[CapabilityStatus] = field(default_factory=list)

    @classmethod
    def probe(cls) -> "ExpansionCapabilities":
        cap = cls()
        cap.orchestration = [
            CapabilityStatus(
                "stable_baselines3",
                _spec("stable_baselines3"),
                _version("stable_baselines3"),
                "pip install stable-baselines3 gymnasium",
            ),
            CapabilityStatus(
                "ray",
                _spec("ray"),
                _version("ray"),
                "pip install 'ray[rllib]'",
            ),
            CapabilityStatus("gymnasium", _spec("gymnasium"), _version("gymnasium"), "pip install gymnasium"),
        ]
        cap.multimodal = [
            CapabilityStatus("pymupdf", _spec("fitz"), _version("fitz"), "pip install pymupdf"),
            CapabilityStatus(
                "layoutparser",
                _spec("layoutparser"),
                _version("layoutparser"),
                "pip install layoutparser",
            ),
            CapabilityStatus("docling", _spec("docling"), _version("docling"), "pip install docling"),
            CapabilityStatus(
                "sentence_transformers",
                _spec("sentence_transformers"),
                _version("sentence_transformers"),
                "already in core requirements",
            ),
        ]
        cap.observability = [
            CapabilityStatus(
                "opentelemetry_sdk",
                _spec("opentelemetry.sdk"),
                _version("opentelemetry"),
                "pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-grpc",
            ),
            CapabilityStatus(
                "prometheus_client",
                _spec("prometheus_client"),
                _version("prometheus_client"),
                "pip install prometheus-client",
            ),
            CapabilityStatus(
                "jaeger_exporter",
                _spec("opentelemetry.exporter.jaeger.thrift"),
                "",
                "pip install opentelemetry-exporter-jaeger-thrift",
            ),
        ]
        cap.analytics = [
            CapabilityStatus("dask", _spec("dask"), _version("dask"), "pip install 'dask[complete]'"),
            CapabilityStatus("pyspark", _spec("pyspark"), _version("pyspark"), "pip install pyspark"),
            CapabilityStatus("sklearn", _spec("sklearn"), _version("sklearn"), "pip install scikit-learn"),
            CapabilityStatus("airflow", _spec("airflow"), _version("airflow"), "pip install apache-airflow"),
        ]
        cap.graph = [
            CapabilityStatus("networkx", _spec("networkx"), _version("networkx"), "core requirement"),
            CapabilityStatus("neo4j", _spec("neo4j"), _version("neo4j"), "pip install neo4j"),
            CapabilityStatus(
                "torch_geometric",
                _spec("torch_geometric"),
                _version("torch_geometric"),
                "pip install torch-geometric",
            ),
        ]
        return cap

    def summary(self) -> Dict[str, Any]:
        groups = {
            "orchestration": self.orchestration,
            "multimodal": self.multimodal,
            "observability": self.observability,
            "analytics": self.analytics,
            "graph": self.graph,
        }
        out: Dict[str, Any] = {}
        for gname, items in groups.items():
            available = sum(1 for i in items if i.available)
            out[gname] = {
                "available": available,
                "total": len(items),
                "ready": available == len(items),
                "packages": [i.to_dict() for i in items],
            }
        out["fully_provisioned"] = all(v["ready"] for v in out.values())
        return out

    def best_orchestration_backend(self) -> str:
        if any(c.name == "ray" and c.available for c in self.orchestration):
            return "ray"
        if any(c.name == "stable_baselines3" and c.available for c in self.orchestration):
            return "stable_baselines3"
        return "thompson_bandit"

    def best_analytics_backend(self, preferred: str = "local") -> str:
        if preferred == "spark" and any(c.name == "pyspark" and c.available for c in self.analytics):
            return "spark"
        if preferred == "dask" and any(c.name == "dask" and c.available for c in self.analytics):
            return "dask"
        if any(c.name == "dask" and c.available for c in self.analytics):
            return "dask"
        return "sklearn"


_caps: Optional[ExpansionCapabilities] = None


def get_capabilities() -> ExpansionCapabilities:
    global _caps
    if _caps is None:
        _caps = ExpansionCapabilities.probe()
    return _caps
