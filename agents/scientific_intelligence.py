from __future__ import annotations

import math
import re
from typing import Dict, List, Tuple


def _tokens(text: str) -> set:
    return set(re.findall(r"[a-zA-Z]{3,}", (text or "").lower()))


def _infer_methodology(title: str) -> str:
    t = (title or "").lower()
    if "convlstm" in t:
        return "ConvLSTM"
    if "lstm" in t:
        return "LSTM"
    if "transformer" in t:
        return "Transformer"
    if "graph" in t or "gnn" in t:
        return "Graph Model"
    if "physics" in t:
        return "Physics-Informed"
    return "Other"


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


def rank_literature_relevance(topic: str, refs: List[Dict[str, str]]) -> List[Dict[str, object]]:
    tks = _tokens(topic)
    ranked: List[Tuple[float, Dict[str, str]]] = []
    topic_l = (topic or "").lower()
    topic_domain = "flood" if any(k in topic_l for k in ["flood", "hydrology", "runoff", "watershed"]) else ""
    blocked_terms = {"pm2.5", "air quality", "aqi", "pollution"}
    seen_titles = set()
    for ref in refs:
        title = str(ref.get("title", ""))
        venue = str(ref.get("venue", ""))
        title_l = title.lower().strip()
        if not title_l or title_l in seen_titles:
            continue
        seen_titles.add(title_l)
        # Domain whitelist + topic purity
        if topic_domain == "flood" and any(term in title_l for term in blocked_terms):
            continue
        text = f"{title} {venue}"
        overlap = len(_tokens(text).intersection(tks))
        cites = float(ref.get("citations", "0") or 0)
        cite_score = min(1.0, math.log10(max(1.0, cites + 1.0)) / 3.0)
        benchmark_bonus = 0.15 if any(k in title_l for k in ["benchmark", "sota", "state-of-the-art", "baseline"]) else 0.0
        foundation_bonus = 0.1 if cites >= 100 else 0.0
        score = round(0.6 * overlap + 0.25 * cite_score + benchmark_bonus + foundation_bonus, 4)
        if overlap < 1 and cites < 10:
            continue
        if score < 0.75:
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
    topic_domain = "flood" if any(k in topic_l for k in ["flood", "hydrology", "runoff", "watershed"]) else ""
    blocked_terms = {"pm2.5", "air quality", "aqi", "pollution"}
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
        text = f"{title} {venue}"
        overlap = len(_tokens(text).intersection(tks))
        cites = float(ref.get("citations", "0") or 0)
        cite_score = min(1.0, math.log10(max(1.0, cites + 1.0)) / 3.0)
        benchmark_bonus = 0.15 if any(k in title_l for k in ["benchmark", "sota", "state-of-the-art", "baseline"]) else 0.0
        foundation_bonus = 0.1 if cites >= 100 else 0.0
        score = round(0.6 * overlap + 0.25 * cite_score + benchmark_bonus + foundation_bonus, 4)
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
    topic_domain = "flood" if any(k in topic_l for k in ["flood", "hydrology", "runoff", "watershed"]) else ""
    blocked_terms = {"pm2.5", "air quality", "aqi", "pollution"}
    for ref in refs or []:
        title = str(ref.get("title", "")).strip()
        title_l = title.lower()
        if not title:
            continue
        if topic_domain == "flood" and any(term in title_l for term in blocked_terms):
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


def build_literature_intelligence(topic: str, ranked_refs: List[Dict[str, object]]) -> Dict[str, object]:
    refs = ranked_refs or []
    method_counts: Dict[str, int] = {}
    for ref in refs:
        method = str(ref.get("methodology", "Other"))
        method_counts[method] = method_counts.get(method, 0) + 1
    dominant = sorted(method_counts.items(), key=lambda kv: kv[1], reverse=True)[:3]
    total = max(1, len(refs))
    saturation = round(min(1.0, sum(c for _, c in dominant) / total), 3)
    return {
        "dominant_architectures": [k for k, _ in dominant],
        "methodology_distribution": method_counts,
        "research_saturation_estimate": saturation,
        "common_failure_modes": [
            "Extreme-event generalization weakness",
            "Distribution shift sensitivity",
            "Missing/corrupted sensor instability",
        ],
        "benchmark_weaknesses": [
            "Leakage-prone chronological split handling",
            "Insufficient low-compute latency reporting",
        ],
        "unexplored_gaps": [
            "Robustness under catastrophic rainfall spikes",
            "Compute-aware adaptation under online constraints",
        ],
        "oversaturated_methodologies": [k for k, c in dominant if c / total >= 0.35],
        "sota_ranking_titles": [str(r.get("title", "Unknown")) for r in refs[:5]],
        "topic": topic,
    }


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
    return (
        "Failure Diagnostics Protocol\n"
        f"- Topic: {topic}\n"
        f"- Constraints: {constraints or 'Not specified'}\n"
        "- Simulate extreme/outlier events and abrupt distribution shifts.\n"
        "- Test noisy/missing sensor corruption robustness.\n"
        "- Localize instability by horizon, region, and signal family.\n"
        "- Quantify uncertainty propagation under stress scenarios."
    )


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
