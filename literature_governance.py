"""
ORION — literature credibility governance.

Ranks and filters references by scientific trustworthiness (venue, citations,
benchmark influence, reproducibility) rather than semantic overlap alone.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple


def literature_use_citation_rules() -> bool:
    """When false, citations do not filter or weight literature ranking/credibility."""
    return os.getenv("ORION_LIT_USE_CITATION_RULES", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }

# Reuse venue tiers from scientific_intelligence via local mirror (avoid circular import at module load).
_VENUE_TIERS: Tuple[Tuple[str, float], ...] = (
    ("neurips", 1.0),
    ("nips", 1.0),
    ("icml", 0.95),
    ("iclr", 0.92),
    ("cvpr", 0.95),
    ("iccv", 0.9),
    ("eccv", 0.88),
    ("acl", 0.92),
    ("emnlp", 0.92),
    ("naacl", 0.88),
    ("coling", 0.82),
    ("tacl", 0.9),
    ("aaai", 0.85),
    ("ijcai", 0.82),
    ("jmlr", 0.9),
    ("nature", 0.98),
    ("science", 0.98),
    ("lancet", 0.95),
    ("ieee transactions", 0.88),
    ("transactions on", 0.85),
)

_WEAK_VENUE_MARKERS = ("unknown", "none", "preprint", "arxiv", "biorxiv", "medrxiv", "ssrn", "repository")

_BENCHMARK_TITLE = (
    "benchmark",
    "leaderboard",
    "state-of-the-art",
    "state of the art",
    " sota",
    "baseline comparison",
    "evaluation protocol",
)

_REPRO_TITLE = (
    "github",
    "open source",
    "open-source",
    "code release",
    "pytorch",
    "tensorflow",
    "reproducib",
    "artifact",
    "huggingface",
)


def venue_prestige_score(venue: str) -> float:
    v = (venue or "").strip().lower()
    if not v:
        return 0.15
    best = 0.2
    for key, score in _VENUE_TIERS:
        if key in v:
            best = max(best, score)
    if any(m in v for m in _WEAK_VENUE_MARKERS):
        return min(best, 0.35)
    if "journal" in v or "proceedings" in v or "conference" in v:
        best = max(best, 0.45)
    return best


def citation_strength_score(citations: float) -> float:
    c = max(0.0, float(citations or 0))
    if c >= 500:
        return 1.0
    if c >= 100:
        return 0.88
    if c >= 30:
        return 0.72
    if c >= 10:
        return 0.55
    if c >= 3:
        return 0.38
    if c >= 1:
        return 0.22
    return 0.05


def benchmark_influence_score(title: str) -> float:
    tl = (title or "").lower()
    hits = sum(1 for k in _BENCHMARK_TITLE if k in tl)
    return min(1.0, 0.25 + 0.25 * hits)


def reproducibility_score(title: str, venue: str) -> float:
    tl = (title or "").lower()
    vl = (venue or "").lower()
    score = 0.15
    if any(k in tl for k in _REPRO_TITLE):
        score += 0.45
    if "github.com" in vl or "gitlab" in vl:
        score += 0.2
    return min(1.0, score)


def experimental_rigor_heuristic(title: str, citations: float) -> float:
    tl = (title or "").lower()
    rigor = 0.25
    if any(k in tl for k in ("ablation", "controlled", "randomized", "cross-validation", "held-out", "statistical")):
        rigor += 0.25
    if any(k in tl for k in ("large-scale", "multi-site", "longitudinal", "prospective", "retrospective cohort")):
        rigor += 0.15
    if literature_use_citation_rules() and citations >= 20:
        rigor += 0.2
    return min(1.0, rigor)


def score_paper_credibility(ref: Dict[str, Any]) -> Dict[str, Any]:
    """
    Composite credibility in [0, 1]. Embedding/title overlap must NOT dominate this score.
    """
    title = str(ref.get("title", ""))
    venue = str(ref.get("venue", ""))
    cites = float(ref.get("citations", "0") or 0)
    vl = venue.strip().lower()

    venue_s = venue_prestige_score(venue)
    cite_s = citation_strength_score(cites)
    bench_s = benchmark_influence_score(title)
    repro_s = reproducibility_score(title, venue)
    rigor_s = experimental_rigor_heuristic(title, cites)

    w_venue = float(os.getenv("ORION_LIT_W_VENUE", "0.28"))
    w_cite = float(os.getenv("ORION_LIT_W_CITE", "0.26")) if literature_use_citation_rules() else 0.0
    w_bench = float(os.getenv("ORION_LIT_W_BENCHMARK", "0.18"))
    w_repro = float(os.getenv("ORION_LIT_W_REPRO", "0.14"))
    w_rigor = float(os.getenv("ORION_LIT_W_RIGOR", "0.14"))
    if not literature_use_citation_rules():
        # Redistribute citation weight to venue + benchmark signals
        w_venue += float(os.getenv("ORION_LIT_W_CITE", "0.26")) * 0.55
        w_bench += float(os.getenv("ORION_LIT_W_CITE", "0.26")) * 0.45

    raw = w_venue * venue_s + w_cite * cite_s + w_bench * bench_s + w_repro * repro_s + w_rigor * rigor_s

    penalty = 0.0
    if literature_use_citation_rules():
        if cites < 1 and any(m in vl for m in _WEAK_VENUE_MARKERS):
            penalty += 0.35
        elif cites < 3 and (not vl or vl in _WEAK_VENUE_MARKERS):
            penalty += 0.22
    if re.search(r"\b(unnamed|untitled|test paper)\b", title.lower()):
        penalty += 0.5

    credibility = round(max(0.0, min(1.0, raw - penalty)), 4)
    tier = "high" if credibility >= 0.62 else "medium" if credibility >= 0.4 else "low"

    return {
        "credibility_score": credibility,
        "credibility_tier": tier,
        "venue_prestige": round(venue_s, 4),
        "citation_strength": round(cite_s, 4),
        "benchmark_influence": round(bench_s, 4),
        "reproducibility_signal": round(repro_s, 4),
        "experimental_rigor": round(rigor_s, 4),
        "weak_literature": credibility < float(os.getenv("ORION_LIT_MIN_CREDIBILITY", "0.32")),
    }


def literature_credibility_summary(ranked_refs: List[Dict[str, Any]]) -> Dict[str, Any]:
    refs = ranked_refs or []
    if not refs:
        return {
            "mean_credibility": 0.0,
            "high_tier_count": 0,
            "low_tier_count": 0,
            "weak_fraction": 1.0,
            "credible_for_sota": False,
            "top_anchor_titles": [],
        }
    scores = [float(r.get("credibility_score", 0) or 0) for r in refs]
    tiers = [str(r.get("credibility_tier", "low")) for r in refs]
    high = sum(1 for t in tiers if t == "high")
    low = sum(1 for t in tiers if t == "low")
    mean_c = sum(scores) / max(len(scores), 1)
    weak_frac = sum(1 for s in scores if s < 0.35) / max(len(scores), 1)
    min_high = int(os.getenv("ORION_LIT_MIN_HIGH_TIER", "2"))
    return {
        "mean_credibility": round(mean_c, 4),
        "high_tier_count": high,
        "low_tier_count": low,
        "weak_fraction": round(weak_frac, 4),
        "credible_for_sota": high >= min_high and mean_c >= float(os.getenv("ORION_LIT_MEAN_CRED_MIN", "0.42")),
        "top_anchor_titles": [str(r.get("title", ""))[:120] for r in refs[:5]],
    }


def validate_literature_governance(ranked_refs: List[Dict[str, Any]]) -> Tuple[bool, List[str]]:
    """Gate: sufficient credible literature for SOTA/novelty reasoning."""
    summary = literature_credibility_summary(ranked_refs)
    issues: List[str] = []
    min_refs = int(os.getenv("ORION_GATE_MIN_REFS", "12"))
    if len(ranked_refs or []) < min_refs:
        issues.append("insufficient_reference_count")
    if summary["mean_credibility"] < float(os.getenv("ORION_LIT_MEAN_CRED_MIN", "0.42")):
        issues.append("mean_literature_credibility_below_threshold")
    if summary["high_tier_count"] < int(os.getenv("ORION_LIT_MIN_HIGH_TIER", "2")):
        issues.append("insufficient_high_tier_venues")
    if summary["weak_fraction"] > float(os.getenv("ORION_LIT_MAX_WEAK_FRACTION", "0.55")):
        issues.append("too_many_low_credibility_papers")
    return (len(issues) == 0, issues)
