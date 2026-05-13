from __future__ import annotations

import math
import os
import re
from typing import Dict, List, Optional, Tuple


def _tokens(text: str) -> set:
    return set(re.findall(r"[a-zA-Z]{3,}", (text or "").lower()))


def _infer_methodology(title: str) -> str:
    """Fine-grained, literature-facing label (no generic 'Other')."""
    t = (title or "").lower()
    if "retrieval" in t and ("augment" in t or "rag" in t):
        return "retrieval-augmented generation"
    if "diffusion" in t:
        return "diffusion generative modeling"
    if "contrastive" in t or "simclr" in t or "clip" in t:
        return "contrastive representation learning"
    if "graph" in t or "gnn" in t or "graph neural" in t:
        return "graph neural network modeling"
    if "conv" in t and "lstm" in t:
        return "ConvLSTM spatiotemporal architecture"
    if "convlstm" in t:
        return "ConvLSTM spatiotemporal architecture"
    if "temporal fusion" in t or " tft" in t or t.endswith("tft") or "tft " in t:
        return "temporal fusion transformer forecasting"
    if "bidirectional" in t and "lstm" in t:
        return "bidirectional LSTM sequence modeling"
    if "lstm" in t or "gru" in t or "rnn" in t:
        return "recurrent neural sequence modeling (LSTM/GRU family)"
    if "encoder" in t and "decoder" in t:
        return "transformer encoder-decoder"
    if "bert" in t or "gpt" in t or "llm" in t or "large language" in t:
        return "large language model / transformer LM"
    if "transformer" in t or "attention" in t:
        return "transformer attention architecture"
    if "xgboost" in t or "lightgbm" in t or "gradient boost" in t:
        return "gradient-boosted decision trees"
    if "random forest" in t or "randomForest" in t:
        return "random forest ensemble"
    if "tcn" in t or "temporal convolution" in t:
        return "temporal convolutional network"
    if "physics" in t or "physics-informed" in t or "pinn" in t:
        return "physics-informed neural modeling"
    if "variational" in t and "bayes" in t:
        return "variational Bayesian modeling"
    if "bayesian" in t:
        return "Bayesian probabilistic modeling"
    if "cnn" in t or "convolutional neural" in t:
        return "convolutional neural network"
    if "resnet" in t or "u-net" in t or "unet" in t:
        return "deep residual or encoder-decoder CNN"
    if "cluster" in t or "topic model" in t or "lda" in t:
        return "topic or clustering-oriented representation learning"
    if "summar" in t:
        return "abstractive or extractive summarization framework"
    if "question answer" in t or re.search(r"\bqa\b", t):
        return "question-answering neural architecture"
    if "reinforcement" in t or "policy gradient" in t or "ppo" in t or "mdp" in t:
        return "reinforcement or sequential decision learning"
    if "meta-learning" in t or "few-shot" in t:
        return "meta-learning or few-shot adaptation"
    if "knowledge graph" in t or "knowledge-graph" in t:
        return "knowledge-graph-enhanced NLP"
    if "mamba" in t or "state space" in t:
        return "structured state-space / long-sequence model"
    if "long context" in t or "long-context" in t or "context length" in t or "128k" in t or "1m token" in t:
        return "long-context transformers"
    if "hierarchical attention" in t or re.search(r"\bhan\b", t):
        return "hierarchical attention networks"
    if "citation" in t and ("bert" in t or "transformer" in t or "language" in t):
        return "citation-aware transformers"
    if ("graph" in t or "gnn" in t) and "summar" in t:
        return "graph neural summarization"
    if "topic" in t and "summar" in t:
        return "topic-aware summarization"
    if "semantic cluster" in t or "embedding cluster" in t:
        return "semantic clustering frameworks"
    if "multimodal" in t or "vision-language" in t or "vlp" in t:
        return "vision-language or multimodal transformer"
    if "instruction" in t and "tun" in t:
        return "instruction-tuned language modeling"
    if "lora" in t or "low-rank adaptation" in t:
        return "low-rank adaptation (LoRA) fine-tuning"
    if "encoder-only" in t or "encoder only" in t:
        return "transformer encoder-only architecture"
    if "decoder-only" in t or "decoder only" in t or "gpt-style" in t:
        return "transformer decoder-only architecture"
    return "empirical neural architecture (specialize using venue + abstract; title-only taxonomy inconclusive)"


_RL_TITLE_TERMS = (
    "reinforcement learning",
    "deep reinforcement",
    "policy gradient",
    "proximal policy",
    "ppo",
    "actor-critic",
    "actor critic",
    "q-learning",
    "dqn",
    "markov decision",
    "mdp",
    "pomdp",
    "multi-armed bandit",
    "contextual bandit",
    "rl-based",
    "offline rl",
    "batch reinforcement",
)


def apply_rl_literature_gate(
    topic: str,
    base_gate: Optional[Dict[str, object]],
    ranked_refs: Optional[List[Dict[str, object]]],
) -> Dict[str, object]:
    """
    Veto RL synthesis unless ranked literature (titles) supports RL-heavy methodology.
    Topic-only triggers are insufficient under ORION vNext policy.
    """
    base = dict(base_gate or {})
    topic_wants = bool(base.get("rl_required"))
    hits = 0
    anchors: List[str] = []
    for r in ranked_refs or []:
        tl = str(r.get("title", "")).lower()
        if any(term in tl for term in _RL_TITLE_TERMS):
            hits += 1
            anchors.append(str(r.get("title", ""))[:200])
    min_papers = int(os.getenv("ORION_RL_LIT_MIN_PAPERS", "2"))
    min_weak = int(os.getenv("ORION_RL_LIT_MIN_PAPERS_WEAK_TOPIC", "1"))
    topic_blob = (topic or "").lower()
    strong_topic = any(
        x in topic_blob
        for x in (
            "reinforcement learning",
            "policy optimization",
            "mdp",
            "pomdp",
            "ppo",
            "sequential decision",
            "online control",
            "markov decision",
        )
    )
    literature_justified = (hits >= min_papers) or (strong_topic and hits >= min_weak)
    rl_confidence = round(min(1.0, hits / max(min_papers, 1)), 4)
    conf_min = float(os.getenv("ORION_RL_CONFIDENCE_MIN", "0.35"))
    rl_required = topic_wants and literature_justified
    exp_parts = [str(base.get("explanation") or "").strip()]
    if topic_wants and not literature_justified:
        exp_parts.append(
            f"RL vetoed: topic or constraints suggested RL, but only {hits} ranked paper titles "
            f"supported RL (need >= {min_papers}, or strong RL topic with >= {min_weak})."
        )
    elif topic_wants and rl_confidence < conf_min:
        rl_required = False
        literature_justified = False
        exp_parts.append(
            f"RL rejected: literature confidence {rl_confidence:.2f} < ORION_RL_CONFIDENCE_MIN ({conf_min:.2f})."
        )
    elif rl_required:
        exp_parts.append(f"RL retained: {hits} ranked titles contain RL methodology signals.")
    out = {
        **base,
        "rl_required": rl_required,
        "literature_justified": literature_justified,
        "rl_confidence": rl_confidence,
        "rl_literature_hit_count": hits,
        "rl_literature_anchor_titles": anchors[:10],
        "explanation": " ".join(p for p in exp_parts if p),
    }
    return out


def detect_rl_necessity(topic: str, constraints: str, goals: str) -> Dict[str, object]:
    text = f"{topic} {constraints} {goals}".lower()
    triggers = [
        "sequential decision",
        "policy optimization",
        "adaptive control",
        "agent-environment",
        "online control",
        "autonomous optimization",
        "reinforcement learning",
        "mdp",
        "pomdp",
    ]
    hits = [t for t in triggers if t in text]
    return {
        "rl_required": len(hits) > 0,
        "rl_evidence": hits,
        "explanation": (
            "RL activated due to explicit sequential-control/policy-optimization signals."
            if hits
            else "RL disabled: no explicit sequential-control requirement detected."
        ),
    }


def _venue_quality_bonus(venue: str) -> float:
    v = (venue or "").lower()
    tiers = (
        ("acl", 0.11),
        ("emnlp", 0.11),
        ("naacl", 0.1),
        ("coling", 0.09),
        ("tacl", 0.1),
        ("neurips", 0.12),
        ("nips", 0.12),
        ("icml", 0.11),
        ("iclr", 0.1),
        ("aaai", 0.09),
        ("ijcai", 0.08),
        ("cvpr", 0.1),
        ("iccv", 0.09),
        ("eccv", 0.08),
        ("jmlr", 0.09),
    )
    bonus = 0.0
    for key, b in tiers:
        if key in v:
            bonus = max(bonus, b)
    return bonus


def _reproducibility_title_bonus(title_l: str) -> float:
    if any(
        k in title_l
        for k in (
            "github",
            "open source",
            "open-source",
            "code release",
            "pytorch",
            "tensorflow",
            "reproducibility",
        )
    ):
        return 0.06
    return 0.0


def build_ontology_alignment_summary(
    topic: str,
    ranked_refs: List[Dict[str, object]],
    plan_excerpt: str,
) -> str:
    """Lightweight symbolic checks — complements embedding scores."""
    tl = (topic or "").lower()
    pl = (plan_excerpt or "").lower()
    refs_blob = " ".join(str(r.get("title", "")).lower() for r in (ranked_refs or [])[:12])
    lines = ["Ontology-aware consistency (symbolic heuristics — not embedding-only):", ""]
    issues: List[str] = []
    nlp = any(
        k in tl
        for k in (
            "nlp",
            "natural language",
            "llm",
            "language model",
            "summar",
            "rag",
            "retrieval augmented",
            "question answer",
            "text classif",
        )
    )
    geo_forecast = any(
        k in tl for k in ("flood", "hydrology", "runoff", "rainfall", "air quality", "pm2.5", "forecast", "streamflow")
    )
    leak_terms_dm = ("diebold", "predictive superiority", "horizon-wise")
    if nlp and (any(t in pl for t in leak_terms_dm) or re.search(r"\bpsh\b", pl)):
        issues.append("Forecast-comparison vocabulary in plan conflicts with NLP-oriented mission.")
    if nlp and any(t in pl for t in ("openaq", "era5", "beijing multi-site")) and "air" not in tl and "pollution" not in tl:
        issues.append("Atmospheric monitoring corpora referenced without an air-quality mission anchor.")
    if geo_forecast and any(t in refs_blob for t in ("bert", "squad", "glue", "commonsenseqa")) and not nlp:
        issues.append("NLP-benchmark-heavy titles in references under geophysical mission — verify retrieval.")
    if not issues:
        lines.append("- No hard ontology contradictions flagged between topic, plan excerpt, and top reference titles.")
    else:
        for it in issues:
            lines.append(f"- FLAG: {it}")
    lines.append("")
    lines.append("Recommendation: resolve FLAGS before claiming benchmark alignment or SOTA novelty.")
    return "\n".join(lines)


def enforce_domain_relevance(topic: str, routed_agents: List[str], strict_lock: bool) -> List[str]:
    if not strict_lock:
        return routed_agents
    lowered = (topic or "").lower()
    allowed_by_topic: List[str] = []
    if any(x in lowered for x in ["flood", "hydrology", "runoff", "watershed", "rainfall", "meteorology"]):
        allowed_by_topic = [
            "hydrology",
            "flood_prediction",
            "climate_science",
            "geospatial_analysis",
            "remote_sensing",
            "atmospheric_systems",
            "machine_learning",
            "deep_learning",
            "data_science",
        ]
    elif any(x in lowered for x in ["air quality", "air pollution", "pm2.5", "aqi"]):
        allowed_by_topic = [
            "air_pollution",
            "atmospheric_systems",
            "climate_science",
            "geospatial_analysis",
            "remote_sensing",
            "machine_learning",
            "deep_learning",
            "data_science",
        ]
    if not allowed_by_topic:
        return routed_agents
    filtered = [a for a in routed_agents if a in allowed_by_topic]
    return filtered if filtered else routed_agents[:6]


def rank_literature_relevance(
    topic: str,
    refs: List[Dict[str, str]],
    *,
    strict: bool = True,
) -> List[Dict[str, object]]:
    tks = _tokens(topic)
    ranked: List[Tuple[float, Dict[str, str]]] = []
    topic_l = (topic or "").lower()
    topic_domain = ""
    blocked_terms: set[str] = set()
    if any(k in topic_l for k in ["flood", "hydrology", "runoff", "watershed"]):
        topic_domain = "flood"
        blocked_terms = {"pm2.5", "air quality", "aqi", "pollution", "particulate"}
    elif any(k in topic_l for k in ["air quality", "air pollution", "pm2.5", "aqi", "atmospheric pollut"]):
        topic_domain = "air"
        blocked_terms = {"flood", "hydrology", "runoff", "watershed", "streamflow"}
    seen_titles = set()
    min_score = 0.75 if strict else float(os.getenv("ORION_LITERATURE_RANK_MIN_SCORE_RELAXED", "0.38"))
    overlap_min_cites = (10 if strict else 2)
    for ref in refs:
        title = str(ref.get("title", ""))
        venue = str(ref.get("venue", ""))
        title_l = title.lower().strip()
        if not title_l or title_l in seen_titles:
            continue
        seen_titles.add(title_l)
        # Domain purity: reject obvious cross-domain titles when topic is narrow
        if topic_domain == "flood" and any(term in title_l for term in blocked_terms):
            continue
        if topic_domain == "air" and any(term in title_l for term in blocked_terms):
            continue
        text = f"{title} {venue}"
        overlap = len(_tokens(text).intersection(tks))
        cites = float(ref.get("citations", "0") or 0)
        cite_score = min(1.0, math.log10(max(1.0, cites + 1.0)) / 3.0)
        benchmark_bonus = 0.15 if any(k in title_l for k in ["benchmark", "sota", "state-of-the-art", "baseline"]) else 0.0
        foundation_bonus = 0.1 if cites >= 100 else 0.0
        venue_b = _venue_quality_bonus(venue)
        repro_b = _reproducibility_title_bonus(title_l)
        vl = (venue or "").strip().lower()
        venue_penalty = (
            0.04 if (not vl or vl in {"arxiv", "preprint", "unknown", "none"}) and cites < 5 else 0.0
        )
        score = round(
            0.52 * overlap
            + 0.2 * cite_score
            + benchmark_bonus
            + foundation_bonus
            + venue_b
            + repro_b
            - venue_penalty,
            4,
        )
        if overlap < 1 and cites < overlap_min_cites:
            continue
        if score < min_score:
            continue
        enriched = dict(ref)
        enriched["relevance_score"] = score
        enriched["methodology"] = _infer_methodology(title)
        enriched["benchmark_importance"] = "High" if benchmark_bonus > 0 else "Medium"
        enriched["domain_alignment"] = "High" if overlap >= 2 else "Moderate"
        ranked.append((score, enriched))
    ranked.sort(key=lambda item: item[0], reverse=True)
    if ranked:
        return [item[1] for item in ranked]
    return _rank_literature_relaxed(topic, refs)


def _rank_literature_relaxed(topic: str, refs: List[Dict[str, str]], max_n: int = 40) -> List[Dict[str, object]]:
    """When strict gates drop every row, still surface retrievable papers for dashboards and downstream checks."""
    tks = _tokens(topic)
    relaxed: List[Tuple[float, Dict[str, object]]] = []
    topic_l = (topic or "").lower()
    topic_domain = ""
    blocked_terms: set[str] = set()
    if any(k in topic_l for k in ["flood", "hydrology", "runoff", "watershed"]):
        topic_domain = "flood"
        blocked_terms = {"pm2.5", "air quality", "aqi", "pollution", "particulate"}
    elif any(k in topic_l for k in ["air quality", "air pollution", "pm2.5", "aqi", "atmospheric pollut"]):
        topic_domain = "air"
        blocked_terms = {"flood", "hydrology", "runoff", "watershed", "streamflow"}
    seen_titles = set()
    for ref in refs or []:
        title = str(ref.get("title", ""))
        venue = str(ref.get("venue", ""))
        title_l = title.lower().strip()
        if not title_l or title_l in seen_titles:
            continue
        seen_titles.add(title_l)
        if topic_domain == "flood" and any(term in title_l for term in blocked_terms):
            continue
        if topic_domain == "air" and any(term in title_l for term in blocked_terms):
            continue
        text = f"{title} {venue}"
        overlap = len(_tokens(text).intersection(tks))
        cites = float(ref.get("citations", "0") or 0)
        cite_score = min(1.0, math.log10(max(1.0, cites + 1.0)) / 3.0)
        benchmark_bonus = 0.15 if any(k in title_l for k in ["benchmark", "sota", "state-of-the-art", "baseline"]) else 0.0
        foundation_bonus = 0.1 if cites >= 100 else 0.0
        venue_b = _venue_quality_bonus(venue)
        repro_b = _reproducibility_title_bonus(title_l)
        vl = (venue or "").strip().lower()
        venue_penalty = (
            0.04 if (not vl or vl in {"arxiv", "preprint", "unknown", "none"}) and cites < 5 else 0.0
        )
        score = round(
            0.52 * overlap
            + 0.2 * cite_score
            + benchmark_bonus
            + foundation_bonus
            + venue_b
            + repro_b
            - venue_penalty,
            4,
        )
        if overlap < 1 and cites < 2:
            continue
        if score < 0.25 and overlap < 1:
            continue
        enriched = dict(ref)
        enriched["relevance_score"] = max(score, 0.35)
        enriched["methodology"] = _infer_methodology(title)
        enriched["benchmark_importance"] = "High" if benchmark_bonus > 0 else "Medium"
        enriched["domain_alignment"] = "High" if overlap >= 2 else "Moderate" if overlap >= 1 else "Low"
        relaxed.append((score, enriched))
    relaxed.sort(key=lambda item: item[0], reverse=True)
    if relaxed:
        return [item[1] for item in relaxed[:max_n]]
    last_resort: List[Dict[str, object]] = []
    topic_l = (topic or "").lower()
    topic_domain = ""
    blocked_terms: set[str] = set()
    if any(k in topic_l for k in ["flood", "hydrology", "runoff", "watershed"]):
        topic_domain = "flood"
        blocked_terms = {"pm2.5", "air quality", "aqi", "pollution", "particulate"}
    elif any(k in topic_l for k in ["air quality", "air pollution", "pm2.5", "aqi", "atmospheric pollut"]):
        topic_domain = "air"
        blocked_terms = {"flood", "hydrology", "runoff", "watershed", "streamflow"}
    for ref in refs or []:
        title = str(ref.get("title", "")).strip()
        title_l = title.lower()
        if not title:
            continue
        if topic_domain == "flood" and any(term in title_l for term in blocked_terms):
            continue
        if topic_domain == "air" and any(term in title_l for term in blocked_terms):
            continue
        enriched = dict(ref)
        enriched["relevance_score"] = 0.35
        enriched["methodology"] = _infer_methodology(title)
        enriched["benchmark_importance"] = "Emerging"
        enriched["domain_alignment"] = "Low"
        last_resort.append(enriched)
        if len(last_resort) >= max_n:
            break
    return last_resort


def _jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    u = a | b
    if not u:
        return 0.0
    return round(len(a & b) / len(u), 4)


def _title_tokens(title: str) -> set:
    return set(re.findall(r"[a-zA-Z]{3,}", (title or "").lower()))


def _novelty_class_from_saturation(saturation: float) -> str:
    if saturation >= 0.55:
        return "incremental"
    if saturation >= 0.35:
        return "moderate"
    return "disruptive"


def build_literature_intelligence(topic: str, ranked_refs: List[Dict[str, object]]) -> Dict[str, object]:
    refs = ranked_refs or []
    method_counts: Dict[str, int] = {}
    year_hist: Dict[str, int] = {}
    for ref in refs:
        method = str(ref.get("methodology") or "unspecified")
        method_counts[method] = method_counts.get(method, 0) + 1
        y = str(ref.get("year", "") or "").strip()
        if y.isdigit():
            year_hist[y] = year_hist.get(y, 0) + 1
    dominant = sorted(method_counts.items(), key=lambda kv: kv[1], reverse=True)[:3]
    total = max(1, len(refs))
    saturation = round(min(1.0, sum(c for _, c in dominant) / total), 3)
    novelty_class = _novelty_class_from_saturation(saturation)

    # Lightweight "clustering": methodology buckets
    clusters = [{"label": k, "count": c} for k, c in sorted(method_counts.items(), key=lambda kv: -kv[1])[:6]]

    # Trend line: top years by count
    trend_years = sorted(year_hist.items(), key=lambda kv: (-kv[1], kv[0]))[:5]

    # Tiny semantic similarity matrix (title-token Jaccard) on top-N for auditability
    top_n = min(6, len(refs))
    labels = [_trim_title(str(refs[i].get("title", f"P{i+1}"))) for i in range(top_n)]
    sim_rows: List[List[float]] = []
    token_sets = [_title_tokens(str(refs[i].get("title", ""))) for i in range(top_n)]
    for i in range(top_n):
        row: List[float] = []
        for j in range(top_n):
            row.append(_jaccard(token_sets[i], token_sets[j]) if i <= j else sim_rows[j][i])
        sim_rows.append(row)

    lowered = (topic or "").lower()
    failure_modes = [
        "Extreme-event generalization weakness",
        "Distribution shift sensitivity",
        "Missing/corrupted sensor instability",
    ]
    if any(k in lowered for k in ["nlp", "language", "llm", "text"]):
        failure_modes = ["Hallucination under long-context drift", "Benchmark contamination", "Weak out-of-domain OOD"]
    if any(k in lowered for k in ["vision", "image", "segmentation"]):
        failure_modes = ["Domain shift across sensors", "Annotation noise sensitivity", "Calibration drift"]

    return {
        "dominant_architectures": [k for k, _ in dominant],
        "methodology_distribution": method_counts,
        "research_saturation_estimate": saturation,
        "novelty_class_estimate": novelty_class,
        "literature_clusters": clusters,
        "year_trend_counts": [{"year": y, "count": c} for y, c in trend_years],
        "title_similarity_matrix": {"labels": labels, "matrix": sim_rows},
        "common_failure_modes": failure_modes,
        "benchmark_weaknesses": [
            "Leakage-prone chronological split handling",
            "Insufficient low-compute latency reporting",
        ],
        "unexplored_gaps": [
            "Robustness under rare regime shifts",
            "Compute-aware adaptation under online constraints",
        ],
        "oversaturated_methodologies": [k for k, c in dominant if c / total >= 0.35],
        "sota_ranking_titles": [str(r.get("title", "Unknown")) for r in refs[:5]],
        "topic": topic,
    }


def _trim_title(title: str, n: int = 48) -> str:
    t = (title or "").strip()
    if len(t) <= n:
        return t
    return t[: max(1, n - 1)] + "…"


def build_benchmark_intelligence(topic: str) -> Dict[str, List[str]]:
    lowered = (topic or "").lower()
    if any(x in lowered for x in ["flood", "hydrology", "rainfall", "runoff"]):
        return {
            "mandatory_baselines": [
                "LSTM Flood Forecasting",
                "ConvLSTM",
                "Graph Flood Networks",
                "Physics-Informed Hydrology Models",
                "Transformer Forecasting Systems",
            ],
            "benchmark_risks": [
                "Temporal leakage across train/validation/test split",
                "Weak extreme-event coverage",
                "Unfair comparison across different data horizons",
            ],
        }
    return {
        "mandatory_baselines": [
            "Strong statistical baseline",
            "Strong neural temporal baseline",
            "Domain-informed baseline",
        ],
        "benchmark_risks": ["Leakage risk", "Selection bias", "Insufficient stress testing"],
    }


def build_failure_diagnostics(topic: str, constraints: str) -> str:
    lowered = (topic or "").lower()
    lines = [
        "Failure Diagnostics Protocol",
        f"- Topic: {topic}",
        f"- Constraints: {constraints or 'Not specified'}",
    ]
    if any(
        k in lowered
        for k in (
            "nlp",
            "llm",
            "language model",
            "transformer",
            "token",
            "summarization",
            "rag",
            "retrieval augmented",
            "question answering",
        )
    ):
        lines.extend(
            [
                "- NLP / LLM risk focus:",
                "  - Hallucination drift and citation hallucination under long context",
                "  - Benchmark leakage and train/test contamination in public leaderboards",
                "  - Topic drift and retrieval corruption from stale or off-domain corpora",
                "  - Semantic collapse / truncation from aggressive context compression",
            ]
        )
        lines.extend(
            [
                "- Stress protocol:",
                "  - Long-context and adversarial/OOD document slices with retrieval corruption probes",
                "  - Consistency checks under paraphrase and entity swap perturbations",
            ]
        )
    elif any(
        k in lowered
        for k in (
            "flood",
            "hydrology",
            "runoff",
            "watershed",
            "rainfall",
            "streamflow",
            "pm2.5",
            "air quality",
            "aqi",
            "pollution",
            "atmospheric",
        )
    ):
        lines.extend(
            [
                "- Earth-system / sensing risk focus:",
                "  - Sensor dropout, missing data, and corruption under extreme events",
                "  - Distribution shift across regions, seasons, and regimes",
                "  - Spatiotemporal leakage and covariate misalignment in splits",
            ]
        )
        lines.extend(
            [
                "- Stress protocol:",
                "  - Simulate extreme/outlier regimes and abrupt distribution shifts",
                "  - Quantify uncertainty and instability by subgroup and forecast horizon where applicable",
            ]
        )
    else:
        lines.extend(
            [
                "- General scientific ML risk focus:",
                "  - Overfitting and optimistic metrics from weak baselines",
                "  - OOD robustness and calibration under shift",
                "  - Reproducibility gaps (seeds, data versioning, compute budgets)",
            ]
        )
        lines.extend(
            [
                "- Stress protocol:",
                "  - Simulate extreme/outlier regimes and abrupt distribution shifts",
                "  - Quantify uncertainty and instability by subgroup and evaluation slice",
            ]
        )
    return "\n".join(lines)


def build_explainability_trace(
    routed_agents: List[str],
    debate_consensus: str,
    benchmark_intel: Dict[str, List[str]],
) -> str:
    return (
        "Explainability Trace\n"
        f"- Active Domain Agents: {routed_agents}\n"
        f"- Benchmark Baselines: {benchmark_intel.get('mandatory_baselines', [])}\n"
        f"- Debate/Consensus Summary: {debate_consensus[:800]}\n"
        "- Rejected Hypothesis Policy: preserve minority hypothesis if evidence score remains non-trivial."
    )


def validate_novelty_strength(gap_text: str, ranked_refs: List[Dict[str, object]]) -> str:
    top_titles = [str(ref.get("title", "")) for ref in ranked_refs[:3]]
    return (
        "Novelty Validation\n"
        "- Compare proposed method against top-ranked prior work.\n"
        f"- Top reference anchors: {top_titles}\n"
        "- Provide explicit capability difference, saturation risk, and originality confidence.\n"
        f"- Gap anchor excerpt: {(gap_text or '')[:600]}"
    )
