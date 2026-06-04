"""
Ontology-native literature filter — applied AFTER provider fetch, BEFORE ranking.
Semantic similarity is down-weighted; cross-domain operational mismatch is removed.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

# Operational ecosystems that must not leak without mission markers
_CROSS_DOMAIN_BLOCKERS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("era5", ("forecast", "climate", "atmospheric", "weather", "hydrology", "streamflow")),
    ("reanalysis", ("forecast", "climate", "atmospheric", "weather")),
    ("bm25", ("retrieval", "information retrieval", "rerank", "search engine")),
    ("bleu", ("translation", "summarization", "nlp generation", "caption")),
    ("autonomous driving", ("driving", "adas", "lane", "lidar automotive")),
    ("fraud detection", ("finance", "banking", "transaction fraud")),
    ("blockchain", ("ledger", "cryptocurrency", "smart contract")),
    ("healthcare monitoring", ("medical", "clinical", "hospital", "diagnosis")),
    ("smart city iot", ("urban traffic", "city sensing", "municipal")),
    ("virtual try-on", ("fashion", "garment", "try-on", "clothing")),
    ("thz imaging", ("terahertz", "spectroscopy", "materials")),
    ("histopathology", ("pathology", "histology", "medical imaging", "wsi")),
    ("federated learning", ("federated", "privacy-preserving", "financial fraud", "banking")),
    ("dense passage", ("retrieval", "information retrieval", "question answering")),
    ("rolling-origin", ("forecast", "time series", "temporal prediction")),
    ("ppo policy", ("reinforcement learning only",)),
    ("vision transformer", ("computer vision", "imaging", "segmentation", "detection")),
    ("graph neural network", ("graph", "network topology", "routing", "supply chain")),
)

# Merged with absolute directive firewall at scoring time.

# Absolute ontology firewall — foreign operational ecosystems without mission anchor
_ECOSYSTEM_MISMATCH: Tuple[Tuple[str, Tuple[str, ...], Tuple[str, ...]], ...] = (
    ("mobile network", ("traffic", "congestion", "intersection", "vehicle", "signal"), ("base station", "telecom", "5g", "cellular")),
    ("base station", ("traffic", "congestion", "intersection", "vehicle"), ("mobile network", "telecom", "5g")),
    ("conversational agent", ("chatbot", "dialogue", "intent", "conversation"), ("forecast", "horizon", "streamflow")),
    ("dialogue system", ("chatbot", "dialogue", "intent"), ("forecast", "precipitation", "time series")),
    ("music generation", ("music", "audio", "melody", "composition"), ("industrial", "telemetry", "scada", "plc")),
    ("portfolio optimization", ("finance", "trading", "market", "credit"), ("inventory", "warehouse", "stock keeping")),
    ("inventory management", ("warehouse", "inventory", "supply chain"), ("portfolio", "trading desk", "credit risk")),
    ("collaborative filtering", ("recommendation", "ranking", "personalization"), ("plc", "scada", "factory control", "actuator")),
    ("recommendation engine", ("recommendation", "ranking"), ("plc", "control loop", "manufacturing execution")),
    ("weather nowcast", ("weather", "precipitation", "atmospheric", "hydrology"), ("surveillance", "cctv", "anomaly detection")),
    ("object detection", ("surveillance", "cctv", "monitoring"), ("precipitation", "streamflow", "atmospheric")),
)

_BUZZWORD_ONLY = re.compile(
    r"\b(smart\s+systems?|intelligent\s+monitoring|ai[- ]?powered|real[- ]?time\s+ai|"
    r"anomaly\s+detection\s+systems?|predictive\s+analytics|edge\s+intelligence)\b",
    re.I,
)


def ontology_native_literature_enabled() -> bool:
    try:
        from orion_domain_immutability_core import literature_ecosystem_firewall_enabled

        if literature_ecosystem_firewall_enabled():
            return True
    except ImportError:
        pass
    try:
        from config.orion_x_production_stabilization import production_stabilization_enabled

        return production_stabilization_enabled()
    except ImportError:
        pass
    try:
        from config.orion_x_master_orchestration import orion_x_deployable_master_enabled

        return orion_x_deployable_master_enabled()
    except ImportError:
        return False


def _mission_tokens(topic: str, ontology_lock: Optional[Dict[str, Any]]) -> set[str]:
    tokens = set(re.findall(r"[a-z]{4,}", (topic or "").lower()))
    if ontology_lock:
        reg = str(ontology_lock.get("registry_key") or "").lower()
        tokens.update(re.findall(r"[a-z]{4,}", reg))
        mission = ontology_lock.get("mission_ontology") or {}
        if isinstance(mission, dict):
            for k, v in mission.items():
                if v and isinstance(k, str):
                    tokens.add(k.replace("_", " "))
        graph = ontology_lock.get("immutable_ontology_graph") or {}
        for key in (
            "problem_statement_lock",
            "scientific_gap_lock",
            "benchmark_family_lock",
            "deployment_family_lock",
            "operational_environment_lock",
        ):
            block = graph.get(key) or ontology_lock.get(key) or {}
            if isinstance(block, dict):
                for field in ("statement", "summary", "family", "environment"):
                    val = block.get(field)
                    if isinstance(val, str) and val.strip():
                        tokens.update(re.findall(r"[a-z]{4,}", val.lower()))
                for field in ("problem_tokens", "gap_tokens"):
                    for tok in block.get(field) or []:
                        if isinstance(tok, str) and tok.strip():
                            tokens.add(tok.lower())
    return {t for t in tokens if t not in {"with", "using", "based", "study", "research", "model", "system"}}


def score_ontology_native_entry(
    entry: Dict[str, Any],
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> float:
    """Higher = more ontology-aligned. Semantic overlap alone cannot dominate."""
    title = str(entry.get("title") or "")
    summary = str(entry.get("summary") or entry.get("abstract") or "")
    text = f"{title} {summary}".lower()
    tl = (topic or "").lower()
    mission_toks = _mission_tokens(topic, ontology_lock)
    if not mission_toks:
        return 0.45
    overlap = len(mission_toks.intersection(set(re.findall(r"[a-z]{4,}", text)))) / max(len(mission_toks), 1)
    penalty = 0.0
    for marker, required_any in _CROSS_DOMAIN_BLOCKERS:
        if marker in text and not any(r in tl for r in required_any):
            if not any(r in text for r in required_any):
                penalty += 0.55
    for foreign_marker, mission_required, foreign_context in _ECOSYSTEM_MISMATCH:
        if foreign_marker in text and not any(r in tl for r in mission_required):
            if not foreign_context or any(fc in text for fc in foreign_context):
                penalty += 0.68
    try:
        from config.orion_x_absolute_domain_directive import (
            cross_ecosystem_penalty,
            score_generic_literature_retrieval_penalty,
        )

        mission_overlap = len(mission_toks.intersection(set(re.findall(r"[a-z]{4,}", text)))) / max(
            len(mission_toks), 1
        )
        penalty += score_generic_literature_retrieval_penalty(text, mission_overlap=mission_overlap)
        penalty += cross_ecosystem_penalty(text, topic)
    except ImportError:
        pass
    if _BUZZWORD_ONLY.search(text) and overlap < 0.25:
        penalty += 0.35
    if ontology_lock:
        mission = ontology_lock.get("mission_ontology") or {}
        graph = ontology_lock.get("immutable_ontology_graph") or {}
        domain_intelligence = (ontology_lock.get("domain_intelligence") or {}) if isinstance(ontology_lock, dict) else {}
        mission_family = str(ontology_lock.get("registry_key") or "").strip()
        failure_lock = graph.get("failure_memory_lock") or ontology_lock.get("failure_memory_lock") or {}
        blocked_terms = list(failure_lock.get("blocked_terms") or [])[:12]
        for term in blocked_terms:
            if term and str(term).lower() in text:
                penalty += 0.65
        for term in list(domain_intelligence.get("blocked_terms") or [])[:10]:
            if term and str(term).lower() in text:
                penalty += 0.22
        if mission.get("forecasting") and not any(
            k in text for k in ("forecast", "time series", "temporal", "horizon", "streamflow")
        ):
            if any(k in text for k in ("segmentation", "classification", "detection")):
                penalty += 0.4
        if not mission.get("retrieval_mission") and re.search(
            r"\b(bm25|dpr|mrr|ndcg|recall@k|dense passage)\b", text
        ):
            penalty += 0.5
        try:
            from config.orion_x_benchmark_firewall import audit_benchmark_firewall

            bf = audit_benchmark_firewall(text, topic, ontology_lock)
            if bf.get("violations"):
                penalty += 0.55
        except Exception:
            pass
        try:
            from config.orion_x_domain_registry import UNRESOLVED_DOMAIN, resolve_domain_family

            raw_mission_family = str(ontology_lock.get("registry_key") or "").strip()
            mission_family = resolve_domain_family(raw_mission_family or tl)
            entry_family = str(entry.get("entry_family") or "").strip() or resolve_domain_family(text)
            if (
                mission_family
                and entry_family
                and mission_family != UNRESOLVED_DOMAIN
                and entry_family != UNRESOLVED_DOMAIN
                and mission_family != entry_family
            ):
                penalty += 0.7
        except Exception:
            pass
        label_blob = " ".join(
            str(entry.get(key) or "")
            for key in ("methodology_family", "dominant_benchmark_family", "methodology", "benchmark_family")
        ).lower()
        if any(
            phrase in label_blob
            for phrase in (
                "mission-derived benchmark family",
                "explicit dataset required",
                "mission-native empirical methodology",
                "aligned to operational environment",
            )
        ):
            penalty += 0.45
    cred = 0.12 if str(entry.get("source") or "").lower() != "unknown" else 0.0
    try:
        from orion_domain_immutability_core import ai_architecture_only_score

        ai_only = ai_architecture_only_score(text)
        if ai_only >= 0.50:
            penalty += 0.45
        elif ai_only >= 0.38 and overlap < 0.30:
            penalty += 0.28
    except ImportError:
        pass
    physics_boost = 0.0
    try:
        from orion_domain_physics_engine import score_operational_physics_alignment

        profile = ""
        if ontology_lock:
            di = ontology_lock.get("domain_intelligence") or {}
            profile = str(di.get("immutability_profile") or di.get("specialized_agent") or "")
        physics = float(
            score_operational_physics_alignment(
                text,
                topic,
                profile=profile,
                ontology_lock=ontology_lock,
            )
        )
        if physics >= 0.45:
            physics_boost = 0.12
        elif physics < 0.18 and overlap < 0.35:
            penalty += 0.22
    except ImportError:
        pass
    return round(max(0.0, min(1.0, 0.55 * overlap + cred + physics_boost - penalty)), 4)


def filter_entries_ontology_native(
    entries: List[Dict[str, Any]],
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
    *,
    min_score: Optional[float] = None,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Remove papers that fail ontology-native compatibility (not embedding-neighbor only)."""
    if not entries:
        return [], []
    if not ontology_native_literature_enabled() and not ontology_lock:
        return list(entries), []
    threshold = min_score
    if threshold is None:
        threshold = float(os.getenv("ORION_LIT_ONTOLOGY_NATIVE_MIN_SCORE", "0.18"))
    kept: List[Dict[str, Any]] = []
    dropped: List[str] = []
    for entry in entries:
        score = score_ontology_native_entry(entry, topic, ontology_lock)
        row = dict(entry)
        row["ontology_native_score"] = score
        if score < threshold:
            dropped.append(str(row.get("title", "untitled"))[:72])
            continue
        kept.append(row)
    return kept, dropped


def filter_refs_ontology_native(
    refs: List[Dict[str, Any]],
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Alias for ranked reference dicts (same schema as literature entries)."""
    return filter_entries_ontology_native(refs, topic, ontology_lock)
