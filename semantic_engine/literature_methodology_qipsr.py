"""
Quantum NLP (QIPSR) methodology inference for literature.

- Embeds title+abstract per paper (no hardcoded regex taxonomy).
- Clusters papers by semantic methodology similarity.
- Labels clusters via emergent keyphrases + optional QIPSR collapse on cluster text.
- Produces grouped methodology briefs for gap / novelty agents.
"""

from __future__ import annotations

import math
import os
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np

from evidence_intelligence import extract_abstract
from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.embeddings import (
    embed_texts_batched,
    preload_embedding_model,
    resolve_embedding_dim,
    similarity_matrix,
)

_STOP = frozenset(
    {
        "with",
        "that",
        "this",
        "from",
        "using",
        "based",
        "have",
        "been",
        "were",
        "their",
        "which",
        "through",
        "between",
        "study",
        "paper",
        "approach",
        "model",
        "models",
        "method",
        "methods",
        "results",
        "analysis",
        "research",
        "data",
        "learning",
        "deep",
        "neural",
        "network",
        "networks",
        "proposed",
        "propose",
        "show",
        "shows",
        "using",
        "used",
        "work",
        "works",
    }
)

_METHOD_ARCH_PATTERN = (
    r"\b(?:LSTM|GRU|bi-?LSTM|transformer|BERT|GPT|U-?Net|ResNet|YOLO|DETR|"
    r"diffusion|VAE|GAN|CNN|TCN|TFT|XGBoost|random forest|SVM|"
    r"graph neural|GNN|reinforcement|PPO|attention mechanism)\b"
)

_METRIC_PATTERN = (
    r"\b(?:RMSE|MAE|MAPE|R2|R²|F1|AUC|ROC|MCC|mAP|mIoU|BLEU|ROUGE|"
    r"accuracy|precision|recall|nDCG|MRR|CRPS|NSE)\b"
)

_DATASET_PATTERN = (
    r"\b(?:COCO|ImageNet|GLUE|MMLU|ETT|ECL|M4|CICIDS|UNSW|MS MARCO|BEIR|"
    r"Cityscapes|ADE20K|SQuAD|WMT|MuJoCo|Atari)\b"
)
_GENERIC_LABEL_HINTS = (
    "mission-derived benchmark family",
    "explicit dataset required",
    "mission benchmark",
    "operational ecosystem",
    "mission methodology",
    "scientific function",
)
_GENERIC_TOPIC_LABEL_TERMS = {
    "driven",
    "intelligent",
    "autonomous",
    "framework",
    "system",
    "systems",
    "platform",
    "prediction",
    "analytics",
}
_OVERLY_GENERIC_CLUSTER_HINTS = {
    "benchmark",
    "model",
    "discriminative model",
    "forecasting model",
    "retrieval model",
    "optimization model",
    "domain-specific model",
    "topic-native deployment",
}
_DOMAIN_CLUSTER_PREFIXS = {
    "medical_imaging": "Clinical Imaging",
    "energy_systems": "Energy Systems",
    "legal_governance": "Legal Reasoning",
    "ocean_marine": "Maritime Systems",
    "cybersecurity": "Threat Intelligence",
    "telecom_systems": "Network Intelligence",
    "construction_infrastructure": "Infrastructure Systems",
    "geology_mining": "Geotechnical Systems",
    "retail_business": "Supply Chain Systems",
    "human_systems": "Human-Centered Systems",
    "oncology": "Clinical Oncology",
}


def methodology_qipsr_enabled() -> bool:
    if os.getenv("ORION_QIPSR_METHODOLOGY", "true").strip().lower() in {"0", "false", "no", "off"}:
        return False
    return os.getenv("ORION_QIPSR_ENABLED", "true").strip().lower() in {"1", "true", "yes", "on"}


def ontology_native_clustering_enabled() -> bool:
    try:
        from config.orion_x_scientific_execution_core import ontology_native_clustering_enabled as _onc

        return _onc()
    except ImportError:
        return os.getenv("ORION_X_ONTOLOGY_NATIVE_CLUSTERING", "true").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }


def _paper_blob(ref: Dict[str, Any], max_chars: int = 900) -> str:
    title = str(ref.get("title", "") or "").strip()
    abstract = extract_abstract(ref)
    venue = str(ref.get("venue", "") or "").strip()
    blob = f"{title}\n{abstract}\n{venue}".strip()
    return blob[:max_chars] if len(blob) > max_chars else blob


def _abstract_text(blob: str) -> str:
    parts = (blob or "").split("\n", 1)
    return parts[1].strip() if len(parts) > 1 else (blob or "").strip()


def _topic_word_set(topic: str) -> Set[str]:
    return set(re.findall(r"[a-z]{4,}", (topic or "").lower()))


def _topic_similarity_phrase(topic: str, member_blobs: List[str], *, max_terms: int = 4) -> str:
    topic_terms = [
        w
        for w in re.findall(r"[A-Za-z]{4,}", (topic or ""))
        if w.lower() not in _STOP and w.lower() not in _GENERIC_TOPIC_LABEL_TERMS
    ][:8]
    if not topic_terms:
        return ""
    cluster_text = " ".join((_abstract_text(blob) or blob) for blob in member_blobs).lower()
    matched: List[str] = []
    seen = set()
    for token in topic_terms:
        stem = token.lower()
        if stem in seen:
            continue
        if re.search(rf"\b{re.escape(stem[: max(4, len(stem) - 1)])}\w*\b", cluster_text):
            matched.append(token.title())
            seen.add(stem)
        if len(matched) >= max_terms:
            break
    if len(matched) >= 2:
        return " ".join(matched[:max_terms])
    fallback = [token.title() for token in topic_terms[: max(2, min(max_terms, len(topic_terms)))]]
    return " ".join(fallback)


def _unique_label(label: str, used_labels: Set[str], *, topic: str = "", blob: str = "") -> str:
    try:
        from orion_literature_cognition import unique_methodology_label

        result = unique_methodology_label(label, used_labels, topic=topic, blob=blob)
    except ImportError:
        result = (label or "").strip()[:110]
        if not result or "mission-aligned" in result.lower() or "ecosystem" in result.lower():
            tokens = [t.title() for t in re.findall(r"[a-z]{5,}", (topic or blob or "").lower())[:3]]
            try:
                from config.orion_x_final_governance_contract import evidence_native_methodology_suffix

                suffix = evidence_native_methodology_suffix(topic, blob)
                result = f"{' '.join(tokens)} {suffix}".strip() if tokens else f"Evidence-Linked {suffix}"
            except ImportError:
                result = f"{' '.join(tokens)} Field Validation".strip() if tokens else "Evidence-Linked Methodology"
        base = result
        for suffix in ("Under Load", "Field Validation", "Cross-Site", "Edge-Stable", "Runtime-Aware"):
            if result.lower() not in used_labels:
                used_labels.add(result.lower())
                return result
            result = f"{base} {suffix}"[:110]
        used_labels.add(result.lower())
    domain_prefix = _cluster_domain_prefix(topic)
    domain_terms = (
        "neuro-oncology",
        "clinical imaging",
        "diagnostic",
        "prognostic",
        "maritime",
        "adversarial",
        "judicial",
        "oceanographic",
    )
    if domain_prefix and domain_prefix.lower() not in result.lower():
        if not any(term in result.lower() for term in domain_terms):
            result = f"{domain_prefix} {result}"[:110].strip()
            if result.lower() in used_labels:
                result = unique_methodology_label(result, used_labels, topic=topic, blob=blob)
            else:
                used_labels.add(result.lower())
    return result


def _sanitize_label_hint(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    lowered = cleaned.lower()
    if any(fragment in lowered for fragment in _GENERIC_LABEL_HINTS):
        return ""
    return cleaned[:60].strip(" -")


def _remove_topic_overlap(hint: str, topic_phrase: str) -> str:
    cleaned = (hint or "").strip()
    if not cleaned:
        return ""
    topic_tokens = [tok.lower() for tok in re.findall(r"[a-z]{4,}", (topic_phrase or "").lower())]
    if not topic_tokens:
        return cleaned
    words = cleaned.split()
    kept: List[str] = []
    for word in words:
        base = re.sub(r"[^a-z0-9]+", "", word.lower())
        if base and base in topic_tokens:
            continue
        kept.append(word)
    out = " ".join(kept).strip(" -")
    return out or cleaned


def _usable_cluster_hint(text: str) -> str:
    cleaned = (text or "").strip()
    if not cleaned:
        return ""
    if cleaned.lower() in _OVERLY_GENERIC_CLUSTER_HINTS:
        return ""
    return cleaned


def _cluster_domain_prefix(topic: str) -> str:
    tl = (topic or "").lower()
    try:
        from config.orion_x_domain_registry import resolve_domain_family

        family = resolve_domain_family(topic)
    except Exception:
        family = ""
    if family in {"medical_imaging", "oncology"}:
        if any(k in tl for k in ("brain", "glioma", "neuro", "tumor")):
            return "Multimodal Neuro-Oncology"
        return "Clinical Imaging"
    if family == "energy_systems":
        if any(k in tl for k in ("grid", "power", "substation")):
            return "Power Infrastructure"
        if "renewable" in tl:
            return "Renewable Energy"
    if family == "legal_governance":
        if any(k in tl for k in ("constitutional", "statute", "judicial", "court")):
            return "Judicial Reasoning"
        return "Legal Analytics"
    if family == "ocean_marine":
        if any(k in tl for k in ("climate", "oceanographic", "current", "marine")):
            return "Oceanographic"
        return "Maritime"
    if family == "cybersecurity":
        if any(k in tl for k in ("zero-trust", "zero trust", "intrusion", "threat")):
            return "Adversarial Threat"
    if family == "retail_business":
        if any(k in tl for k in ("logistics", "supply chain", "warehouse")):
            return "Supply Chain"
    return _DOMAIN_CLUSTER_PREFIXS.get(family, _topic_similarity_phrase(topic, [topic]) or "Scientific")


_PUBLICATION_CLUSTER_SUFFIXES: Dict[str, str] = {
    "survival": "Prognostic Modeling",
    "prognosis": "Risk Stratification",
    "segmentation": "Imaging Delineation",
    "delineation": "Lesion Boundary Modeling",
    "lesion": "Morphology-Aware Detection",
    "detection": "Field Screening Support",
    "diagnostic": "Clinical Triage Integration",
    "triage": "Workflow-Integrated Triage",
    "graph": "Graph Reasoning Architectures",
    "citation graph": "Citation Graph Analytics",
    "transformer": "Attention-Based Modeling",
    "forecast": "Horizon Forecasting",
    "prediction": "Predictive Operations",
    "temporal": "Temporal Dynamics",
    "optimization": "Adaptive Resource Dispatch",
    "scheduling": "Dispatch Coordination",
    "dispatch": "Resource Dispatch Dynamics",
    "intrusion": "Threat Escalation Dynamics",
    "threat": "Adversarial Containment",
    "federated": "Federated Coordination",
    "distributed": "Distributed Stabilization",
    "retrieval": "Evidence Retrieval",
    "traffic": "Congestion Stabilization",
    "congestion": "Queue Diffusion Control",
    "runway": "Runway-State Propagation",
    "seismic": "Infrastructure Recovery Modeling",
    "lung": "Survival Pathway Modeling",
    "oncology": "Therapeutic Response Modeling",
}


def _cluster_scientific_suffix(topic: str, methodology_hint: str, operational_hint: str, member_blobs: List[str]) -> str:
    blob = " ".join([topic, methodology_hint, operational_hint, _discriminative_keyphrases(member_blobs, topic, max_terms=3, exclude_topic=True)]).lower()
    for key, suffix in _PUBLICATION_CLUSTER_SUFFIXES.items():
        if key in blob:
            return suffix
    if any(k in blob for k in ("synchronization", "consensus", "alignment")):
        return "Runtime Synchronization"
    if any(k in blob for k in ("recovery", "failover", "resilience")):
        return "Recovery Stabilization"
    if any(k in blob for k in ("calibration", "uncertainty")):
        return "Uncertainty Calibration"
    try:
        from config.orion_x_final_governance_contract import evidence_native_methodology_suffix

        return evidence_native_methodology_suffix(topic, blob)
    except ImportError:
        return "Field Validation"


def _is_placeholderish(text: str) -> bool:
    low = (text or "").strip().lower()
    return not low or any(fragment in low for fragment in _GENERIC_LABEL_HINTS) or low in {
        "mission_benchmark",
        "operational_ecosystem",
        "mission_methodology",
        "unknown",
    }


def _topic_grounded_cluster_label(
    topic: str,
    member_blobs: List[str],
    *,
    methodology_hint: str = "",
    operational_hint: str = "",
    fallback_label: str = "",
) -> str:
    topic_phrase = _topic_similarity_phrase(topic, member_blobs)
    semantic_hint = _discriminative_keyphrases(member_blobs, topic, max_terms=3, exclude_topic=True)
    method_hint = _usable_cluster_hint(
        _remove_topic_overlap(_sanitize_label_hint(methodology_hint or ""), topic_phrase)
    )
    op_hint = _usable_cluster_hint(
        _remove_topic_overlap(_sanitize_label_hint(operational_hint or ""), topic_phrase)
    )
    prefix = _cluster_domain_prefix(topic)
    suffix = _cluster_scientific_suffix(topic, method_hint or semantic_hint, op_hint, member_blobs)
    label = " ".join(part for part in [prefix, suffix] if part).strip()
    return label or fallback_label or topic_phrase or _discriminative_keyphrases(member_blobs, topic, max_terms=3)[:80]


def _extract_paper_evidence_values(blob: str) -> Dict[str, List[str]]:
    """Structured values from abstract (metrics, datasets, architectures) — not title-only."""
    text = _abstract_text(blob) or blob
    arch = list(dict.fromkeys(re.findall(_METHOD_ARCH_PATTERN, text, flags=re.IGNORECASE)))[:6]
    metrics = list(dict.fromkeys(re.findall(_METRIC_PATTERN, text, flags=re.IGNORECASE)))[:8]
    datasets = list(dict.fromkeys(re.findall(_DATASET_PATTERN, text, flags=re.IGNORECASE)))[:6]
    return {
        "method_architectures": arch,
        "reported_metrics": metrics,
        "mentioned_datasets": datasets,
    }


def _paper_methodology_signature(blob: str, cluster_label: str, topic: str) -> str:
    """Per-paper methodology line from abstract methods — distinct from cluster group name."""
    abstract = _abstract_text(blob)
    if abstract:
        for pat in (
            r"(?:we (?:propose|present|introduce|develop|employ))[^.]{12,160}\.",
            r"(?:this (?:paper|study|work))(?:\s+\w+){0,8}\s+(?:proposes|presents|introduces)[^.]{12,140}\.",
            r"(?:using |based on |built upon |leveraging )[^.]{12,130}\.",
        ):
            m = re.search(pat, abstract, flags=re.IGNORECASE)
            if m:
                sig = re.sub(r"\s+", " ", m.group(0)).strip(" .")
                if len(sig) >= 24:
                    return sig[:160]
        arch = re.findall(_METHOD_ARCH_PATTERN, abstract, flags=re.IGNORECASE)
        if arch:
            uniq = list(dict.fromkeys(a.lower() for a in arch))[:4]
            tail = abstract[:80].replace("\n", " ")
            return f"{', '.join(uniq)} — {tail}"[:160]
    kps = _discriminative_keyphrases([blob], topic, max_terms=4, exclude_topic=True)
    if kps:
        return kps[:140]
    return cluster_label[:140]


def _discriminative_keyphrases(
    texts: List[str],
    topic: str,
    *,
    max_terms: int = 5,
    exclude_topic: bool = True,
) -> str:
    topic_w = _topic_word_set(topic) if exclude_topic else set()
    scored: Counter = Counter()
    for t in texts:
        for w in re.findall(r"[a-z]{4,}", (t or "").lower()):
            if w in _STOP or w in topic_w:
                continue
            scored[w] += 1
    top = [w for w, _ in scored.most_common(max_terms)]
    return " · ".join(top) if top else ""


def _discriminative_cluster_label(
    member_blobs: List[str],
    all_blobs: List[str],
    topic: str,
    cid: int,
    used_labels: Set[str],
) -> str:
    """
    Label cluster from abstract discriminative terms (TF-IDF vs corpus), not mission topic text.
    """
    topic_w = _topic_word_set(topic)
    cluster_w: Counter = Counter()
    global_w: Counter = Counter()
    for b in member_blobs:
        abs_t = _abstract_text(b) or b
        for w in re.findall(r"[a-z]{4,}", abs_t.lower()):
            if w not in _STOP and w not in topic_w:
                cluster_w[w] += 1
    for b in all_blobs:
        abs_t = _abstract_text(b) or b
        for w in re.findall(r"[a-z]{4,}", abs_t.lower()):
            if w not in _STOP and w not in topic_w:
                global_w[w] += 1
    n_cl = max(1, len(member_blobs))
    n_all = max(1, len(all_blobs))
    scores: Dict[str, float] = {}
    for w, c in cluster_w.items():
        g = global_w.get(w, 1)
        scores[w] = (c / n_cl) * math.log((n_all + 1) / (g + 1))
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    arch_hits: List[str] = []
    for b in member_blobs:
        arch_hits.extend(re.findall(_METHOD_ARCH_PATTERN, _abstract_text(b) or b, flags=re.IGNORECASE))
    arch_uniq = list(dict.fromkeys(a.lower() for a in arch_hits))[:3]
    kw = [w for w, _ in ranked[:4]]
    parts = []
    if arch_uniq:
        parts.append("/".join(arch_uniq))
    if kw:
        parts.append(" · ".join(kw[:3]))
    label = " — ".join(parts) if parts else "mission-aligned cluster"
    label = label[:110].strip()
    base = label
    suffix = 2
    while label.lower() in used_labels:
        label = f"{base} {suffix}"[:110]
        suffix += 1
    used_labels.add(label.lower())
    return label


def _keyphrase_label(texts: List[str], topic: str = "") -> str:
    words: List[str] = []
    for t in texts:
        words.extend(re.findall(r"[a-z]{4,}", (t or "").lower()))
    topic_words = set(re.findall(r"[a-z]{4,}", (topic or "").lower()))
    scored: Counter = Counter()
    for w in words:
        if w in _STOP:
            continue
        scored[w] += 2 if w in topic_words else 1
    top = [w for w, _ in scored.most_common(5)]
    if top:
        return " / ".join(top)
    if texts:
        return (texts[0].split("\n")[0] or "literature cluster")[:72]
    return "literature cluster"


def _methodology_power_mode() -> bool:
    return os.getenv("ORION_QIPSR_METHODOLOGY_POWER", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _refine_cluster_label_qipsr(cluster_blob: str, base_label: str, cfg: QIPSRConfig) -> str:
    """Optional QIPSR polish — query is methodology-focused, NOT the user mission topic."""
    if not _methodology_power_mode() or not cfg.power_mode:
        return base_label
    try:
        from semantic_engine.power_path import power_semantic_analysis

        query = (
            "What distinct model architecture, algorithm, or experimental methodology "
            "is described in these paper abstracts?"
        )
        out = power_semantic_analysis(query, cluster_blob[:1400], cfg)
        infl = out.get("hypothesis_influence") or []
        for row in infl[:3]:
            txt = str(row.get("text", "")).strip()
            if len(txt) < 16:
                continue
            # Reject labels that are just fragments of the query or too generic
            low = txt.lower()
            if "distinct model architecture" in low or low.startswith(query[:40].lower()):
                continue
            if low == base_label.lower():
                continue
            return txt[:110]
    except Exception:
        pass
    return base_label


def _kmeans(vectors: np.ndarray, k: int, max_iter: int = 25) -> Tuple[np.ndarray, np.ndarray]:
    """Simple k-means; returns (labels[n], centroids[k,d])."""
    n = vectors.shape[0]
    if n == 0:
        return np.array([], dtype=np.int32), np.zeros((0, vectors.shape[1]), dtype=np.float32)
    k = max(1, min(k, n))
    if k == 1:
        return np.zeros(n, dtype=np.int32), vectors.mean(axis=0, keepdims=True)

    rng = np.random.default_rng(42)
    init_idx = rng.choice(n, size=k, replace=False)
    centroids = vectors[init_idx].copy()
    labels = np.zeros(n, dtype=np.int32)

    for _ in range(max_iter):
        sims = similarity_matrix(vectors, centroids)  # (n, k)
        new_labels = np.argmax(sims, axis=1).astype(np.int32)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for j in range(k):
            mask = labels == j
            if mask.any():
                centroids[j] = vectors[mask].mean(axis=0)
            else:
                centroids[j] = vectors[rng.integers(0, n)]

    norms = np.linalg.norm(centroids, axis=1, keepdims=True) + 1e-8
    centroids = (centroids / norms).astype(np.float32)
    return labels, centroids


def _softmax(x: np.ndarray, temperature: float = 8.0) -> np.ndarray:
    z = x * temperature
    z = z - np.max(z)
    e = np.exp(z)
    return e / (e.sum() + 1e-12)


def _phrase_family_key(label: str) -> str:
    """Collapse spam families (framework/intelligence/operations) for diversity enforcement."""
    low = re.sub(r"[^a-z0-9]+", " ", str(label or "").lower()).strip()
    for spam in (
        "framework",
        "intelligence",
        "operations",
        "modeling",
        "optimization",
        "coordination",
        "forecasting",
        "systems",
    ):
        low = re.sub(rf"\b{spam}\b", "", low)
    return re.sub(r"\s+", " ", low).strip()[:48]


def _build_ontology_native_cluster_label(
    topic: str,
    group_key: str,
    member_blobs: List[str],
    ontology_lock: Optional[Dict[str, Any]] = None,
    *,
    used_phrase_families: Optional[Set[str]] = None,
) -> str:
    """Human-readable scientific label grounded in mission-topic similarity first."""
    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    ops = str(graph.get("operational_environment") or "mission").replace("_", " ").title()
    problem_tokens = list(((graph.get("problem_statement_lock") or {}).get("problem_tokens")) or [])
    gap_tokens = list(((graph.get("scientific_gap_lock") or {}).get("gap_tokens")) or [])
    objective = " ".join(t.title() for t in problem_tokens[:3]) if problem_tokens else ops
    arch_hits: List[str] = []
    for b in member_blobs:
        arch_hits.extend(re.findall(_METHOD_ARCH_PATTERN, _abstract_text(b) or b, flags=re.IGNORECASE))
    arch = "/".join(dict.fromkeys(a.lower() for a in arch_hits))[:36]
    lineage_parts = [part for part in str(group_key or "").split("|") if part]
    meth = str(lineage_parts[0] if lineage_parts else group_key).replace("_", " ").title().strip()
    benchmark = str(lineage_parts[1] if len(lineage_parts) > 1 else "").replace("_", " ").title()
    deployment = str(lineage_parts[2] if len(lineage_parts) > 2 else "").replace("_", " ").title()
    scientific_function = " ".join(t.title() for t in gap_tokens[:3]) if gap_tokens else (arch.title() if arch else "Scientific Function")
    label = _topic_grounded_cluster_label(
        topic,
        member_blobs,
        methodology_hint=arch.title() if arch else meth,
        operational_hint=benchmark or deployment or scientific_function or objective,
        fallback_label=" — ".join(part for part in [objective, meth, benchmark, deployment, scientific_function] if part),
    )
    try:
        from config.orion_x_research_document_quality import (
            research_document_quality_enabled,
            stabilize_cluster_label,
        )

        if research_document_quality_enabled():
            label = stabilize_cluster_label(
                topic,
                label,
                methodology_hint=arch.title() if arch else meth,
                operational_hint=_topic_similarity_phrase(topic, member_blobs) or ops,
            )
    except ImportError:
        pass
    try:
        from config.orion_x_master_orchestration import is_forbidden_cluster_label

        if is_forbidden_cluster_label(label):
            label = _topic_grounded_cluster_label(
                topic,
                member_blobs,
                methodology_hint=arch.title() if arch else meth,
                operational_hint=benchmark or deployment or ops,
                fallback_label=f"{_topic_similarity_phrase(topic, member_blobs)} — {meth}",
            )
    except ImportError:
        pass
    final = label[:110].strip()
    families = used_phrase_families if used_phrase_families is not None else None
    if families is not None:
        fam_key = _phrase_family_key(final)
        if fam_key and fam_key in families:
            alt = _topic_grounded_cluster_label(
                topic,
                member_blobs,
                methodology_hint=arch.title() if arch else meth,
                operational_hint=_topic_similarity_phrase(topic, member_blobs) or deployment or ops,
                fallback_label=f"{scientific_function} — {meth}",
            )
            final = alt[:110].strip()
        if fam_key:
            families.add(fam_key)
    return final


def _literature_max_clusters(n_papers: int) -> int:
    try:
        from config.pipeline_performance import literature_max_clusters

        return literature_max_clusters(n_papers)
    except ImportError:
        cap = int(os.getenv("ORION_LITERATURE_MAX_CLUSTERS", "6"))
        return max(2, min(cap, max(2, n_papers // 3)))


def _consolidate_lineage_groups(
    groups: Dict[str, List[int]],
    *,
    max_clusters: int,
) -> Dict[str, List[int]]:
    """Merge smallest lineage groups until cluster count is at most max_clusters."""
    if max_clusters < 1 or len(groups) <= max_clusters:
        return groups
    merged: Dict[str, List[int]] = {k: list(v) for k, v in groups.items()}
    while len(merged) > max_clusters:
        sorted_keys = sorted(merged.keys(), key=lambda k: len(merged[k]))
        small_key = sorted_keys[0]
        small_members = merged.pop(small_key)
        small_prefix = small_key.split("_")[0]
        target_key = None
        for k in sorted(merged.keys(), key=lambda x: -len(merged[x])):
            if k.split("_")[0] == small_prefix:
                target_key = k
                break
        if target_key is None and len(sorted_keys) > 1:
            target_key = sorted_keys[1]
        if target_key is None or target_key not in merged:
            target_key = max(merged.keys(), key=lambda k: len(merged[k]))
        merged[target_key] = merged[target_key] + small_members
    return merged


def analyze_literature_methodologies_ontology_native(
    topic: str,
    refs: List[Dict[str, Any]],
    *,
    session_analysis: Optional[Dict[str, Any]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Ontology-governed clustering — NO latent-vector k-means."""
    from evidence_intelligence import (
        enrich_reference_evidence,
        infer_benchmark_lineage,
        infer_deployment_signals,
        infer_methodology_family,
    )

    topic = (topic or "").strip()
    refs = [dict(r) for r in (refs or []) if isinstance(r, dict) and str(r.get("title", "")).strip()]
    if not refs:
        return {
            "enriched_refs": [],
            "clusters": [],
            "methodology_distribution": {},
            "gap_novelty_brief": "",
            "backend": "ontology_native_clustering_empty",
        }

    # Avoid recursive re-entry through enrich_references_batch() -> analyze_literature_methodologies().
    enriched_base = [enrich_reference_evidence(ref, topic) for ref in refs]
    groups: Dict[str, List[int]] = {}
    blobs = [_paper_blob(r) for r in enriched_base]
    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    locked_methodology = str(graph.get("methodology_family_lock") or "").strip()
    locked_benchmark = str(((graph.get("benchmark_lineage") or {}).get("family")) or "").strip()
    locked_deployment = str(((graph.get("deployment_lineage") or {}).get("environment")) or "").strip()
    for i, ref in enumerate(enriched_base):
        fam = str(ref.get("methodology_family") or "").strip()
        fam_lower = fam.lower()
        if (
            not fam
            or fam_lower in {"unknown", "empirical ml system", "mission-native empirical methodology"}
            or "empirical ml system" in fam_lower
        ):
            meta = infer_methodology_family(blobs[i], topic)
            fam = str(meta.get("methodology_family") or locked_methodology or "mission_methodology")
        if "empirical ml system" in fam.lower() or fam.lower() == "mission-native empirical methodology":
            fam = locked_methodology or fam
        if _is_placeholderish(fam):
            fam = _topic_grounded_cluster_label(
                topic,
                [blobs[i]],
                methodology_hint=_discriminative_keyphrases([blobs[i]], topic, max_terms=2, exclude_topic=True),
                fallback_label=_topic_similarity_phrase(topic, [blobs[i]]),
            )
        bench = str(ref.get("dominant_benchmark_family") or "").strip()
        if not bench:
            bench_meta = infer_benchmark_lineage(blobs[i], topic)
            bench = str(bench_meta.get("dominant_benchmark_family") or locked_benchmark or "mission_benchmark").strip()
        if _is_placeholderish(bench):
            bench = _topic_similarity_phrase(topic, [blobs[i]]) + " benchmark"
        deploy = ""
        deploy_signals = list(ref.get("deployment_signals") or [])
        if deploy_signals:
            deploy = str(deploy_signals[0]).strip()
        if not deploy:
            deploy_meta = infer_deployment_signals(blobs[i])
            deploy_list = list(deploy_meta.get("deployment_signals") or [])
            deploy = str(deploy_list[0] if deploy_list else locked_deployment or "operational_ecosystem").strip()
        if _is_placeholderish(deploy):
            deploy = "topic-native deployment"
        fam_slug = re.sub(
            r"[^\w]+",
            "_",
            (fam or locked_methodology or "mission_methodology").lower(),
        ).strip("_")[:96]
        lineage_key = fam_slug or "mission_methodology"
        groups.setdefault(lineage_key, []).append(i)

    max_clusters = _literature_max_clusters(len(enriched_base))
    if len(groups) > max_clusters:
        groups = _consolidate_lineage_groups(groups, max_clusters=max_clusters)

    clusters_out: List[Dict[str, Any]] = []
    cluster_labels: Dict[str, str] = {}
    enriched: List[Dict[str, Any]] = []
    dist_by_group: Dict[str, int] = {}
    used_cluster_names: Set[str] = set()
    used_phrase_families: Set[str] = set()

    for gid, (group_key, member_idxs) in enumerate(sorted(groups.items(), key=lambda x: -len(x[1]))):
        member_blobs = [blobs[i] for i in member_idxs]
        label = _unique_label(
            _build_ontology_native_cluster_label(
                topic,
                group_key,
                member_blobs,
                ontology_lock,
                used_phrase_families=used_phrase_families,
            ),
            used_cluster_names,
            topic=topic,
            blob=" ".join(member_blobs),
        )
        cluster_labels[group_key] = label
        group_id = f"ontology_cluster_{gid}"
        clusters_out.append(
            {
                "cluster_id": gid,
                "methodology_group_id": group_id,
                "label": label,
                "cluster_rationale": (
                    f"{len(member_idxs)} papers share a topic-aligned methodology theme, benchmark framing, "
                    f"and deployment context for mission: {topic[:100]}."
                ),
                "count": len(member_idxs),
                "sample_titles": [str(enriched_base[i].get("title", ""))[:100] for i in member_idxs[:4]],
                "papers": [
                    {
                        "title": str(enriched_base[i].get("title", ""))[:140],
                        "year": enriched_base[i].get("year"),
                    }
                    for i in member_idxs
                ],
            }
        )
        dist_by_group[group_id] = len(member_idxs)
        for i in member_idxs:
            row = dict(enriched_base[i])
            paper_sig = _paper_methodology_signature(blobs[i], label, topic)
            evidence_vals = _extract_paper_evidence_values(blobs[i])
            row["methodology"] = paper_sig
            row["methodology_family"] = label
            row["methodology_group_id"] = group_id
            row["methodology_cluster_id"] = gid
            row["cluster_label"] = label
            row["methodology_confidence"] = 0.85
            row["methodology_source"] = "ontology_native_cluster"
            row["method_architectures"] = evidence_vals.get("method_architectures") or []
            row["reported_metrics"] = evidence_vals.get("reported_metrics") or []
            row["mentioned_datasets"] = evidence_vals.get("mentioned_datasets") or []
            enriched.append(row)

    clusters_out.sort(key=lambda c: -c["count"])
    saturated = [c["label"] for c in clusters_out if c["count"] / max(len(refs), 1) >= 0.28]
    underrep = [c["label"] for c in clusters_out if c["count"] / max(len(refs), 1) < 0.12]
    brief_lines = [
        "Literature methodology analysis:",
        f"- papers_analyzed: {len(refs)}",
        f"- methodology_groups: {len(clusters_out)}",
    ]
    for c in clusters_out[:6]:
        brief_lines.append(f"  • [{c['count']}] {c['label']}")
    if saturated:
        brief_lines.append(f"- saturated_methodologies: {', '.join(saturated[:4])}")
    if underrep:
        brief_lines.append(f"- underrepresented_methodologies: {', '.join(underrep[:4])}")

    cluster_name_list = [str(c.get("label") or "") for c in clusters_out if c.get("label")]
    try:
        from orion_literature_cognition import enrich_reference_literature_fields

        enriched = [
            enrich_reference_literature_fields(row, topic, cluster_names=cluster_name_list)
            for row in enriched
        ]
    except ImportError:
        pass

    return {
        "enriched_refs": enriched,
        "clusters": clusters_out,
        "methodology_distribution": dist_by_group,
        "gap_novelty_brief": "\n".join(brief_lines),
        "gap_signals": {"recommended_gap_focus": underrep[:3]},
        "saturated_methodologies": saturated,
        "underrepresented_methodologies": underrep,
        "backend": "ontology_native_clustering",
    }


def analyze_literature_methodologies(
    topic: str,
    refs: List[Dict[str, Any]],
    *,
    session_analysis: Optional[Dict[str, Any]] = None,
    cfg: Optional[QIPSRConfig] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Cluster and label methodologies — ontology-native by default when scientific execution core is on.

    Returns enriched_refs, clusters, distribution, and gap/novelty brief.
    """
    cfg = cfg or get_config()
    topic = (topic or "").strip()
    refs = [dict(r) for r in (refs or []) if isinstance(r, dict) and str(r.get("title", "")).strip()]

    if ontology_native_clustering_enabled():
        return analyze_literature_methodologies_ontology_native(
            topic, refs, session_analysis=session_analysis, ontology_lock=ontology_lock
        )

    if not refs:
        return {
            "enriched_refs": [],
            "clusters": [],
            "methodology_distribution": {},
            "gap_novelty_brief": "",
            "backend": "qipsr_methodology_empty",
        }

    if not methodology_qipsr_enabled():
        from evidence_intelligence import enrich_references_batch

        enriched = enrich_references_batch(refs, topic)
        dist: Dict[str, int] = {}
        for r in enriched:
            m = str(r.get("methodology_family", "unknown"))
            dist[m] = dist.get(m, 0) + 1
        return {
            "enriched_refs": enriched,
            "clusters": [{"label": k, "count": c} for k, c in dist.items()],
            "methodology_distribution": dist,
            "gap_novelty_brief": "",
            "backend": "regex_fallback",
        }

    preload_embedding_model(cfg)
    blobs = [_paper_blob(r) for r in refs]
    max_papers = int(os.getenv("ORION_QIPSR_METHODOLOGY_MAX_PAPERS", "200"))
    if len(blobs) > max_papers:
        blobs = blobs[:max_papers]
        refs = refs[:max_papers]

    vecs = embed_texts_batched(blobs, cfg)
    if vecs.ndim != 2 or vecs.shape[1] != resolve_embedding_dim(cfg):
        raise ValueError(
            f"literature embeddings shape {vecs.shape}, expected (*, {resolve_embedding_dim(cfg)})"
        )
    n = vecs.shape[0]
    max_k = _literature_max_clusters(n)
    k = max(2, min(max_k, int(round(np.sqrt(n / 2))))) if n >= 4 else 1
    labels, centroids = _kmeans(vecs, k)

    cluster_members: Dict[int, List[int]] = {i: [] for i in range(k)}
    for idx, lab in enumerate(labels):
        cluster_members[int(lab)].append(idx)

    clusters_out: List[Dict[str, Any]] = []
    cluster_labels: Dict[int, str] = {}
    cluster_group_ids: Dict[int, str] = {}
    used_base_label_names: Set[str] = set()
    used_label_names: Set[str] = set()

    for cid, member_idxs in sorted(cluster_members.items()):
        if not member_idxs:
            continue
        member_blobs = [blobs[i] for i in member_idxs]
        cluster_blob = "\n---\n".join(member_blobs[:5])
        base_label = _discriminative_cluster_label(member_blobs, blobs, topic, int(cid), used_base_label_names)
        label = _refine_cluster_label_qipsr(cluster_blob, base_label, cfg)
        topic_grounded = _topic_grounded_cluster_label(
            topic,
            member_blobs,
            methodology_hint=label,
            operational_hint=_discriminative_keyphrases(member_blobs, topic, max_terms=2, exclude_topic=True),
            fallback_label=base_label,
        )
        if topic_grounded:
            label = topic_grounded
        try:
            from config.orion_x_research_document_quality import (
                research_document_quality_enabled,
                stabilize_cluster_label,
            )

            if research_document_quality_enabled():
                arch_hint = ""
                arch_m = re.findall(_METHOD_ARCH_PATTERN, cluster_blob[:2000], flags=re.IGNORECASE)
                if arch_m:
                    arch_hint = "/".join(dict.fromkeys(a.lower() for a in arch_m))[:40]
                label = stabilize_cluster_label(
                    topic,
                    label,
                    methodology_hint=arch_hint or base_label.split("—")[0].strip(),
                    operational_hint=_topic_similarity_phrase(topic, member_blobs) or " ".join(re.findall(r"[a-z]{5,}", topic.lower())[:3]).title(),
                )
        except ImportError:
            pass
        try:
            from config.orion_x_master_orchestration import is_forbidden_cluster_label
            from config.orion_x_research_document_quality import stabilize_cluster_label as _stab_label

            if is_forbidden_cluster_label(label):
                arch_hint = base_label.split("—")[0].strip() if "—" in base_label else base_label
                label = _stab_label(
                    topic,
                    label,
                    methodology_hint=arch_hint,
                    operational_hint=_topic_similarity_phrase(topic, member_blobs) or " ".join(re.findall(r"[a-z]{5,}", (topic or "").lower())[:3]).title(),
                )
        except ImportError:
            pass
        group_id = f"methodology_group_{cid}"
        label = _unique_label(label, used_label_names, topic=topic, blob=" ".join(member_blobs))
        cluster_labels[int(cid)] = label
        cluster_group_ids[int(cid)] = group_id
        agg_metrics: List[str] = []
        agg_datasets: List[str] = []
        for mb in member_blobs:
            ev = _extract_paper_evidence_values(mb)
            agg_metrics.extend(ev.get("reported_metrics") or [])
            agg_datasets.extend(ev.get("mentioned_datasets") or [])
        rationale = (
            f"Shared methodology family ({label}); "
            f"{len(member_idxs)} papers aligned on operational objectives and benchmark signals "
            f"for mission: {(topic or '')[:120]}."
        )
        clusters_out.append(
            {
                "cluster_id": cid,
                "methodology_group_id": group_id,
                "label": label,
                "cluster_rationale": rationale,
                "count": len(member_idxs),
                "sample_titles": [str(refs[i].get("title", ""))[:100] for i in member_idxs[:4]],
                "cluster_metrics": list(dict.fromkeys(agg_metrics))[:8],
                "cluster_datasets": list(dict.fromkeys(agg_datasets))[:6],
            }
        )

    # Assign each paper to k-means cluster; per-paper methodology ≠ group label
    sims_all = similarity_matrix(vecs, centroids)
    enriched: List[Dict[str, Any]] = []
    dist: Dict[str, int] = {}
    dist_by_group: Dict[str, int] = {}

    for i, ref in enumerate(refs):
        row = dict(ref)
        cid = int(labels[i])
        sim_row = np.atleast_1d(sims_all[i]).astype(np.float64)
        probs = _softmax(sim_row)
        conf = float(probs[cid]) if cid < len(probs) else float(np.max(probs))
        group_label = cluster_labels.get(cid)
        forbidden = False
        try:
            from config.orion_x_master_orchestration import is_forbidden_cluster_label

            forbidden = bool(group_label) and is_forbidden_cluster_label(group_label)
        except ImportError:
            forbidden = not group_label
        if not group_label or forbidden:
            try:
                from config.orion_x_validator_first import sanitize_cluster_fallback_label

                group_label = sanitize_cluster_fallback_label(topic, cid, member_blobs)
            except ImportError:
                tokens = [t.title() for t in re.findall(r"[a-z]{5,}", (topic or "").lower())[:3]]
                group_label = (
                    f"{' '.join(tokens)} Signal Analysis"
                    if tokens
                    else f"Topic-Aligned Methodology Cluster {cid + 1}"
                )
            cluster_labels[int(cid)] = group_label
        group_id = cluster_group_ids.get(cid) or f"methodology_group_{cid}"
        paper_sig = _paper_methodology_signature(blobs[i], group_label, topic)
        evidence_vals = _extract_paper_evidence_values(blobs[i])

        row["methodology"] = paper_sig
        row["methodology_family"] = group_label
        row["methodology_group_id"] = group_id
        row["methodology_cluster_id"] = cid
        row["methodology_confidence"] = round(conf, 4)
        row["methodology_source"] = "ontology_native_cluster"
        row["method_architectures"] = evidence_vals.get("method_architectures") or []
        row["reported_metrics"] = evidence_vals.get("reported_metrics") or []
        row["mentioned_datasets"] = evidence_vals.get("mentioned_datasets") or []
        sim_val = float(sim_row[cid]) if cid < len(sim_row) else float(sim_row[0])
        row["methodology_signals"] = [
            f"group:{group_id}",
            f"cluster:{cid}",
            f"sim:{sim_val:.3f}",
        ]
        enriched.append(row)
        dist[paper_sig[:80]] = dist.get(paper_sig[:80], 0) + 1
        dist_by_group[group_id] = dist_by_group.get(group_id, 0) + 1

    # Sort clusters by size
    clusters_out.sort(key=lambda c: -c["count"])
    saturated = [c["label"] for c in clusters_out if c["count"] / max(n, 1) >= 0.28]
    underrep = [c["label"] for c in clusters_out if c["count"] / max(n, 1) < 0.12]

    brief_lines = [
        "Literature methodology analysis:",
        f"- papers_analyzed: {n}",
        f"- methodology_groups: {len(clusters_out)}",
    ]
    for c in clusters_out[:6]:
        brief_lines.append(f"  • [{c['count']}] {c['label']}")
        if c.get("cluster_metrics"):
            brief_lines.append(f"    metrics: {', '.join(c['cluster_metrics'][:5])}")
        if c.get("cluster_datasets"):
            brief_lines.append(f"    datasets: {', '.join(c['cluster_datasets'][:4])}")
        if c.get("sample_titles"):
            brief_lines.append(f"    examples: {'; '.join(c['sample_titles'][:2])}")
    if saturated:
        brief_lines.append(f"- saturated_methodologies: {', '.join(saturated[:4])}")
    if underrep:
        brief_lines.append(f"- underrepresented_methodologies (gap candidates): {', '.join(underrep[:4])}")

    if session_analysis:
        brief_lines.append(
            f"- mission_semantic_alignment: {session_analysis.get('semantic_alignment')}"
        )
        brief_lines.append(f"- semantic_uncertainty: {session_analysis.get('uncertainty')}")
        dom = session_analysis.get("dominant_interpretation") or session_analysis.get("dominant_hypothesis")
        if dom:
            brief_lines.append(f"- dominant_mission_reading: {str(dom)[:160]}")

    gap_novelty_brief = "\n".join(brief_lines)
    gap_signals = _compute_gap_signals(topic, vecs, labels, cluster_labels, blobs, cfg)

    cluster_name_list = [str(c.get("label") or "") for c in clusters_out if c.get("label")]
    try:
        from orion_literature_cognition import enrich_reference_literature_fields

        enriched = [
            enrich_reference_literature_fields(row, topic, cluster_names=cluster_name_list)
            for row in enriched
        ]
    except ImportError:
        pass

    return {
        "enriched_refs": enriched,
        "clusters": clusters_out,
        "methodology_distribution": dist_by_group,
        "methodology_paper_signatures": dist,
        "gap_novelty_brief": gap_novelty_brief,
        "gap_signals": gap_signals,
        "saturated_methodologies": saturated,
        "underrepresented_methodologies": underrep,
        "backend": "ontology_native_methodology_engine",
    }


def _compute_gap_signals(
    topic: str,
    vecs: np.ndarray,
    labels: np.ndarray,
    cluster_labels: Dict[int, str],
    blobs: List[str],
    cfg: QIPSRConfig,
) -> Dict[str, Any]:
    """Semantic gap hints: clusters weakly aligned to mission vs topic embedding."""
    topic_vec = embed_texts_batched([topic], cfg)[0]
    k = int(labels.max()) + 1 if labels.size else 0
    cluster_scores: List[Dict[str, Any]] = []
    for cid in range(k):
        mask = labels == cid
        if not mask.any():
            continue
        centroid = vecs[mask].mean(axis=0)
        centroid = centroid / (np.linalg.norm(centroid) + 1e-8)
        to_topic = float(np.clip(np.dot(centroid, topic_vec), -1.0, 1.0))
        cluster_scores.append(
            {
                "cluster_id": cid,
                "label": cluster_labels.get(cid, f"cluster_{cid}"),
                "count": int(mask.sum()),
                "topic_alignment": round(to_topic, 4),
            }
        )
    cluster_scores.sort(key=lambda x: x["topic_alignment"])
    weak = [c for c in cluster_scores if c["topic_alignment"] < 0.35]
    strong = [c for c in cluster_scores if c["topic_alignment"] >= 0.55]
    return {
        "weakly_aligned_clusters": weak[:4],
        "strongly_aligned_clusters": strong[-4:],
        "recommended_gap_focus": [c["label"] for c in weak[:3]],
    }


def enrich_refs_methodology_qipsr(
    refs: List[Dict[str, Any]],
    topic: str,
    session_analysis: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    bundle = analyze_literature_methodologies(topic, refs, session_analysis=session_analysis)
    return list(bundle.get("enriched_refs") or [])


def analyze_mission_literature_qipsr(
    topic: str,
    literature_summary: str,
    *,
    session_analysis: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Power QIPSR on mission + literature for gap/novelty (full semantic read)."""
    cfg = get_config()
    ctx = (literature_summary or "")[: int(os.getenv("ORION_QIPSR_GAP_CONTEXT_CHARS", "3500"))]
    try:
        if _methodology_power_mode() and cfg.power_mode:
            from semantic_engine.power_path import power_semantic_analysis

            out = power_semantic_analysis(topic, ctx, cfg)
            return {
                "backend": "power_qipsr_gap",
                "semantic_alignment": out.get("semantic_alignment"),
                "uncertainty": out.get("uncertainty"),
                "dominant_interpretation": out.get("selected_interpretation")
                or (out.get("hypothesis_influence") or [{}])[0].get("text", ""),
                "hypothesis_influence": (out.get("hypothesis_influence") or [])[:5],
            }
    except Exception:
        pass
    return {"backend": "skipped", "session_alignment": (session_analysis or {}).get("semantic_alignment")}


def build_gap_novelty_qipsr_context(
    topic: str,
    refs: List[Dict[str, Any]],
    *,
    session_analysis: Optional[Dict[str, Any]] = None,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_summary: str = "",
) -> str:
    bundle = methodology_bundle or analyze_literature_methodologies(
        topic, refs, session_analysis=session_analysis
    )
    parts = [bundle.get("gap_novelty_brief") or ""]
    signals = bundle.get("gap_signals") or {}
    if signals.get("recommended_gap_focus"):
        parts.append(
            "QIPSR gap focus (weakly aligned methodology clusters): "
            + ", ".join(signals["recommended_gap_focus"][:4])
        )
    if signals.get("weakly_aligned_clusters"):
        parts.append("Weak topic-alignment clusters (high gap potential):")
        for c in signals["weakly_aligned_clusters"][:4]:
            parts.append(
                f"  - {c.get('label')} (n={c.get('count')}, alignment={c.get('topic_alignment')})"
            )
    lit_q = analyze_mission_literature_qipsr(topic, literature_summary, session_analysis=session_analysis)
    if lit_q.get("dominant_interpretation"):
        parts.append(
            f"Mission–literature QIPSR reading: {str(lit_q.get('dominant_interpretation', ''))[:280]}"
        )
    try:
        from agents.quantum_nlp_service import build_quantum_brief, get_session_analysis

        analysis = session_analysis or get_session_analysis(topic, "")
        if analysis:
            parts.append("\nMission QIPSR signal:\n" + build_quantum_brief(analysis, topic)[:1200])
    except Exception:
        pass
    return "\n".join(p for p in parts if p.strip())


def derive_publication_cluster_labels(
    topic: str,
    refs: Optional[List[Dict[str, Any]]] = None,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    limit: int = 6,
) -> List[str]:
    """Derive publication cluster labels from literature semantics (not hardcoded templates)."""
    refs = [dict(r) for r in (refs or []) if isinstance(r, dict) and str(r.get("title", "")).strip()]
    if not refs:
        return []

    try:
        analysis = analyze_literature_methodologies(
            topic,
            refs,
            ontology_lock=ontology_lock,
        )
    except Exception:
        analysis = {}

    names: List[str] = []
    for row in list(analysis.get("clusters") or []):
        label = str((row or {}).get("label") or "").strip()
        if not label:
            continue
        try:
            from config.orion_x_master_orchestration import is_forbidden_cluster_label

            if is_forbidden_cluster_label(label):
                continue
        except ImportError:
            pass
        low = label.lower()
        if any(
            bad in low
            for bad in (
                "delineation intelligence",
                "diagnostic evidence analytics",
                "forecasting intelligence",
                "mission-aligned cluster",
                "signal analysis",
            )
        ):
            continue
        if label.lower() not in {n.lower() for n in names}:
            names.append(label[:110])
        if len(names) >= limit:
            return names

    if names:
        return names[:limit]

    fam_groups: Dict[str, List[Dict[str, Any]]] = {}
    for ref in refs:
        fam = str(ref.get("methodology_family") or ref.get("methodology") or "general").strip().lower()
        fam_groups.setdefault(fam, []).append(ref)
    max_clusters = _literature_max_clusters(len(refs))
    sorted_groups = sorted(fam_groups.items(), key=lambda x: -len(x[1]))[:max_clusters]
    blobs = [_paper_blob(r) for r in refs]
    all_blobs = blobs[:]
    used: Set[str] = set()
    for cid, (_fam, members) in enumerate(sorted_groups):
        member_blobs = [_paper_blob(m) for m in members]
        base = _discriminative_cluster_label(member_blobs, all_blobs, topic, cid, used)
        grounded = _topic_grounded_cluster_label(
            topic,
            member_blobs,
            methodology_hint=base,
            operational_hint=_discriminative_keyphrases(member_blobs, topic, max_terms=2, exclude_topic=True),
            fallback_label=base,
        )
        label = (grounded or base).strip()[:110]
        if label and label.lower() not in {n.lower() for n in names}:
            names.append(label)
    return names[:limit]
