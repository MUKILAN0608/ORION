from __future__ import annotations

import math
import os
import re
from typing import Any, Dict, List, Optional, Tuple


def _tokens(text: str) -> set:
    return set(re.findall(r"[a-zA-Z]{3,}", (text or "").lower()))


def _infer_methodology(title: str, abstract: str = "", topic: str = "") -> str:
    """Fine-grained methodology label from title + abstract (evidence intelligence)."""
    from evidence_intelligence import infer_methodology_family

    if abstract or len(title) > 10:
        meta = infer_methodology_family(f"{title}\n{abstract}", topic)
        family = str(meta.get("methodology_family") or "").strip()
        if family:
            return family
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
    from evidence_intelligence import infer_methodology_family

    return str(infer_methodology_family(title, topic).get("methodology_family", "empirical ML system"))


def _survey_literature_bonus(title_l: str, cites: float) -> float:
    from literature_governance import literature_use_citation_rules

    if not literature_use_citation_rules():
        if any(
            k in title_l
            for k in ("survey", "systematic review", "review article", "taxonomy", "benchmark landscape")
        ):
            return 0.045
        return 0.0
    if cites < 12:
        return 0.0
    if any(k in title_l for k in ("survey", "systematic review", "review article", "taxonomy", "benchmark landscape")):
        return 0.045
    return 0.0


def ensure_methodology_on_reference(ref: Dict[str, Any], topic: str = "") -> Dict[str, Any]:
    """Guarantee methodology fields on any literature row (ranked or raw)."""
    from evidence_intelligence import attach_methodology_fields

    return attach_methodology_fields(dict(ref), topic)


def ensure_all_references_have_methodology(
    refs: List[Dict[str, Any]],
    topic: str = "",
    session_analysis: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    rows = [dict(r) for r in (refs or []) if isinstance(r, dict)]
    if not rows:
        return []
    if all(str(r.get("methodology_family") or r.get("methodology") or "").strip() for r in rows):
        return rows
    try:
        from semantic_engine.literature_methodology_qipsr import (
            analyze_literature_methodologies,
            methodology_qipsr_enabled,
        )

        if methodology_qipsr_enabled():
            missing = [r for r in rows if not str(r.get("methodology_family") or r.get("methodology") or "").strip()]
            if len(missing) >= 2:
                bundle = analyze_literature_methodologies(topic, missing, session_analysis=session_analysis)
                enriched = bundle.get("enriched_refs") or []
                if enriched:
                    enriched_by_title = {
                        str(r.get("title", "")).strip().lower(): dict(r)
                        for r in enriched
                        if str(r.get("title", "")).strip()
                    }
                    merged = []
                    for row in rows:
                        key = str(row.get("title", "")).strip().lower()
                        merged.append({**row, **enriched_by_title.get(key, {})})
                    return merged
    except Exception:
        pass
    return [ensure_methodology_on_reference(r, topic) for r in rows]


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
            "policy gradient",
            "proximal policy",
            "ppo",
            "actor-critic",
            "actor critic",
            "deep rl",
            "offline rl",
            "markov decision process",
            "partially observable markov",
            "pomdp",
            "sequential decision making",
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
    # Soft adaptation / uncertainty / fusion language must NOT auto-escalate to RL.
    soft_only = any(
        k in text
        for k in (
            "adaptive calibration",
            "uncertainty-aware",
            "uncertainty aware",
            "dynamic weighting",
            "multimodal fusion",
            "webcam",
            "eye tracking",
            "driver fatigue",
            "fatigue detection",
            "confidence-aware",
            "temporal transformer",
            "lightweight scheduling",
        )
    )
    primary = (
        "reinforcement learning",
        "deep reinforcement",
        "offline rl",
        "policy gradient",
        "proximal policy",
        "actor-critic",
        "actor critic",
        "q-learning",
        " dqn",
        "dqn ",
        "multi-armed bandit",
        "contextual bandit",
    )
    control_rl_phrases = (
        "markov decision process",
        "partially observable markov",
        "pomdp",
    )
    hits: List[str] = []
    for t in primary:
        if t in text:
            hits.append(t)
    for t in control_rl_phrases:
        if t in text:
            hits.append(t)
    if "sequential decision" in text and any(
        x in text for x in ("policy", "reward", "bellman", "control policy", "mdp", "pomdp", "rl agent")
    ):
        hits.append("sequential_decision_explicit")
    if soft_only and not hits:
        return {
            "rl_required": False,
            "rl_evidence": [],
            "explanation": (
                "RL disabled: mission uses adaptive/uncertainty/fusion language without explicit "
                "reinforcement-learning or MDP/POMDP decision formalism."
            ),
        }
    return {
        "rl_required": len(hits) > 0,
        "rl_evidence": hits,
        "explanation": (
            "RL activation requires explicit RL/control vocabulary (not generic 'optimization' or 'adaptive control')."
            if hits
            else "RL disabled: no explicit reinforcement-learning or MDP/POMDP decision formalism detected."
        ),
    }


def detect_control_theory_necessity(topic: str, constraints: str, goals: str) -> Dict[str, object]:
    """True when operational control / estimation vocabulary is central (permits light POMDP-style wording)."""
    text = f"{topic} {constraints} {goals}".lower()
    triggers = (
        "optimal control",
        "model predictive control",
        "mpc ",
        " lqr",
        "lqr ",
        "feedback control",
        "state estimation",
        "kalman filter",
        "robust control",
        "adaptive controller",
        "process control",
        "setpoint tracking",
    )
    hits = [t for t in triggers if t in text]
    return {
        "control_required": len(hits) > 0,
        "control_evidence": hits,
        "explanation": (
            "Control-theoretic framing allowed: explicit operational-control vocabulary present."
            if hits
            else "Control-theoretic framing not indicated: avoid POMDP/state-action boilerplate unless RL gate also applies."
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
    from orion_strict_mode import mission_native_security_streaming_classification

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
    econ_m = any(
        k in tl for k in ("econometric", "economics", "finance", "macroeconom", "volatility", "stock", "portfolio")
    )
    leak_terms_dm = (
        "diebold",
        "predictive superiority",
        "horizon-wise",
        "persistence superiority",
        "superiority across horizons",
    )
    if mission_native_security_streaming_classification(topic) and any(
        t in pl for t in ("diebold", "psh", "predictive superiority", "l_mem", "atmospheric memory", "e-folding", "openaq", "era5")
    ):
        issues.append("Forecast or atmospheric-evaluation vocabulary appears under a security/IDS mission — remove inherited forecasting templates.")
    if nlp and (any(t in pl for t in leak_terms_dm) or re.search(r"\bpsh\b", pl)):
        issues.append("Forecast-comparison vocabulary in plan conflicts with NLP-oriented mission.")
    if not econ_m and any(k in pl for k in ("garch", "vecm", "cointegration", "vector autoregression")):
        issues.append("Econometric forecasting vocabulary without economics/finance mission anchor.")
    if any(b in tl for b in ("glue", "squad", "commonsenseqa", "multiple choice")) and re.search(
        r"\brmse\b|\bmae\b", pl
    ):
        issues.append("Regression-style metrics (RMSE/MAE) may be misaligned with classification / QA benchmark ontology.")
    if nlp and any(t in pl for t in ("openaq", "era5", "beijing multi-site")) and "air" not in tl and "pollution" not in tl:
        issues.append("Atmospheric monitoring corpora referenced without an air-quality mission anchor.")
    if geo_forecast and any(t in refs_blob for t in ("bert", "squad", "glue", "commonsenseqa")) and not nlp:
        issues.append("NLP-benchmark-heavy titles in references under geophysical mission — verify retrieval.")
    cv = any(k in tl for k in ("computer vision", "object detection", "segmentation", "image classif", "coco", "imagenet"))
    if cv and any(t in pl for t in ("diebold", "psh", "openaq", "era5", "streamflow")):
        issues.append("Geophysical/forecast vocabulary under computer-vision mission — verify ontology.")
    healthcare = any(k in tl for k in ("healthcare", "clinical", "ehr", "medical imaging", "diagnosis", "hipaa"))
    if healthcare and any(t in pl for t in ("ppo", "proximal policy", "pomdp", "reward function")) and not any(
        k in tl for k in ("reinforcement", "policy", "sequential treatment", "dosing")
    ):
        issues.append("RL/control formalism under healthcare mission without explicit sequential-decision anchor.")
    robotics = any(k in tl for k in ("robot", "manipulation", "locomotion", "ros "))
    if robotics and any(t in pl for t in ("glue", "squad", "bleu", "rouge")) and "language" not in tl:
        issues.append("NLP evaluation metrics referenced without language-centric robotics mission.")
    if any(k in pl for k in ("retrieval-augmented", "rag", "dense retrieval")) and any(
        t in pl for t in ("rmse", "mae", "psh", "diebold")
    ):
        issues.append("Forecast/regression metrics paired with retrieval mission — align to MRR/Recall@k/NDCG.")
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


def _literature_ranking_weights() -> Dict[str, float]:
    return {
        "overlap": float(os.getenv("ORION_LIT_WEIGHT_OVERLAP", "0.18")),
        "credibility": float(os.getenv("ORION_LIT_WEIGHT_CREDIBILITY", "0.48")),
        "survey": float(os.getenv("ORION_LIT_WEIGHT_SURVEY", "0.06")),
        "foundation": float(os.getenv("ORION_LIT_WEIGHT_FOUNDATION", "0.08")),
    }


def ensure_minimum_ranked_refs(
    topic: str,
    refs_raw: List[Dict[str, str]],
    ranked: List[Dict[str, object]],
    *,
    min_n: Optional[int] = None,
) -> List[Dict[str, object]]:
    """Backfill ranked list from raw retrieval when strict ranking under-fills (5-year window only)."""
    import os

    from integrations.literature.year_policy import filter_refs_by_recency, is_within_recency_window

    target = min_n if min_n is not None else int(os.getenv("ORION_LITERATURE_MIN_RANKED", "15"))
    ranked_recent, _ = filter_refs_by_recency(list(ranked or []))
    if len(ranked_recent) >= target:
        return ranked_recent
    have = {str(r.get("title", "")).strip().lower() for r in ranked_recent if r.get("title")}
    refs_recent, _ = filter_refs_by_recency(list(refs_raw or []))
    loose = rank_literature_relevance(topic, refs_recent, strict=False)
    merged = list(ranked_recent)
    for row in loose:
        t = str(row.get("title", "")).strip().lower()
        if not t or t in have:
            continue
        entry = {"published": row.get("published") or row.get("year"), "year": row.get("year")}
        if not is_within_recency_window(entry):
            continue
        have.add(t)
        merged.append(row)
        if len(merged) >= target:
            break
    if len(merged) < target:
        for ref in refs_recent:
            t = str(ref.get("title", "")).strip().lower()
            if not t or t in have:
                continue
            have.add(t)
            from evidence_intelligence import enrich_reference_evidence

            enriched = enrich_reference_evidence(ref, topic)
            enriched["relevance_score"] = float(enriched.get("relevance_score", 0.3) or 0.3)
            if not is_within_recency_window(
                {"published": enriched.get("published") or enriched.get("year"), "year": enriched.get("year")}
            ):
                continue
            merged.append(enriched)
            if len(merged) >= target:
                break
    return merged


def _rank_literature_relevance_base(
    topic: str,
    refs: List[Dict[str, str]],
    *,
    strict: bool = True,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, object]]:
    from literature_governance import score_paper_credibility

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
    min_score = float(os.getenv("ORION_LITERATURE_RANK_MIN_SCORE_STRICT", "0.28")) if strict else float(
        os.getenv("ORION_LITERATURE_RANK_MIN_SCORE_RELAXED", "0.22")
    )
    min_cred = float(os.getenv("ORION_LIT_MIN_CREDIBILITY", "0.32"))
    from literature_governance import literature_use_citation_rules

    use_cite_rules = literature_use_citation_rules()
    overlap_min_cites = (8 if strict else 2) if use_cite_rules else 0
    weights = _literature_ranking_weights()
    from integrations.literature.year_policy import is_within_recency_window

    for ref in refs:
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
        if not is_within_recency_window(
            {"published": ref.get("published") or ref.get("year"), "year": ref.get("year")}
        ):
            continue
        text = f"{title} {venue}"
        overlap = len(_tokens(text).intersection(tks))
        cites = float(ref.get("citations", "0") or 0)
        from evidence_intelligence import enrich_reference_evidence

        cred_meta = enrich_reference_evidence(ref, topic)
        credibility = float(cred_meta.get("credibility_score", 0) or 0)
        evidence_strength = float(cred_meta.get("evidence_strength", credibility) or credibility)
        overlap_norm = min(1.0, overlap / 4.0)
        benchmark_bonus = 0.12 if any(k in title_l for k in ["benchmark", "sota", "state-of-the-art", "baseline"]) else 0.0
        foundation_bonus = weights["foundation"] if use_cite_rules and cites >= 100 else 0.0
        survey_b = _survey_literature_bonus(title_l, cites) * weights["survey"]
        w_ev = float(os.getenv("ORION_LIT_WEIGHT_EVIDENCE", "0.12"))
        score = round(
            weights["overlap"] * overlap_norm
            + weights["credibility"] * credibility
            + w_ev * evidence_strength
            + benchmark_bonus
            + foundation_bonus
            + survey_b,
            4,
        )
        if use_cite_rules:
            if credibility < 0.25 and cites < 15:
                continue
            if credibility < min_cred and overlap < 2 and cites < overlap_min_cites:
                continue
            if overlap < 1 and cites < overlap_min_cites and credibility < 0.45:
                continue
        elif credibility < 0.2 and overlap < 1:
            continue
        if score < min_score:
            continue
        enriched = dict(cred_meta)
        enriched["relevance_score"] = score
        enriched["topic_overlap"] = overlap
        abs_txt = str(cred_meta.get("abstract") or cred_meta.get("summary") or "")
        enriched = ensure_methodology_on_reference(enriched, topic)
        enriched["benchmark_importance"] = (
            "High" if float(cred_meta.get("benchmark_influence", 0) or 0) >= 0.5 else "Medium"
        )
        enriched["domain_alignment"] = "High" if overlap >= 2 else "Moderate"
        ranked.append((score, enriched))
    ranked.sort(key=lambda item: (item[1].get("credibility_score", 0), item[0]), reverse=True)
    if ranked:
        return [item[1] for item in ranked]
    return _rank_literature_relaxed(topic, refs)


def rank_literature_relevance(
    topic: str,
    refs: List[Dict[str, str]],
    *,
    strict: bool = True,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, object]]:
    if os.getenv("ORION_LIT_STABILIZATION", "true").strip().lower() in {"1", "true", "yes", "on"}:
        from literature_intelligence_engine import rank_literature_stabilized

        return rank_literature_stabilized(
            topic, list(refs or []), strict=strict, ontology_lock=ontology_lock
        )
    return _rank_literature_relevance_base(
        topic,
        refs,
        strict=strict,
        ontology_lock=ontology_lock,
    )


def _rank_literature_relaxed(topic: str, refs: List[Dict[str, str]], max_n: int = 40) -> List[Dict[str, object]]:
    """When strict gates drop every row, still surface retrievable papers — credibility-weighted, not overlap-only."""
    from evidence_intelligence import enrich_reference_evidence

    tks = _tokens(topic)
    relaxed: List[Tuple[float, Dict[str, object]]] = []
    weights = _literature_ranking_weights()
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
        cred_meta = enrich_reference_evidence(ref, topic)
        credibility = float(cred_meta.get("credibility_score", 0) or 0)
        evidence_strength = float(cred_meta.get("evidence_strength", credibility) or credibility)
        overlap_norm = min(1.0, overlap / 4.0)
        benchmark_bonus = 0.1 if any(k in title_l for k in ["benchmark", "sota", "state-of-the-art", "baseline"]) else 0.0
        score = round(
            weights["overlap"] * overlap_norm
            + weights["credibility"] * credibility
            + float(os.getenv("ORION_LIT_WEIGHT_EVIDENCE", "0.12")) * evidence_strength
            + benchmark_bonus,
            4,
        )
        from literature_governance import literature_use_citation_rules as _use_cite_r

        if _use_cite_r() and overlap < 1 and cites < 2 and credibility < 0.25:
            continue
        if score < 0.25 and overlap < 1 and credibility < 0.3:
            continue
        enriched = dict(cred_meta)
        enriched["relevance_score"] = max(score, 0.35)
        enriched = ensure_methodology_on_reference(enriched, topic)
        enriched["benchmark_importance"] = "High" if benchmark_bonus > 0 else "Medium"
        enriched["domain_alignment"] = "High" if overlap >= 2 else "Moderate" if overlap >= 1 else "Low"
        relaxed.append((score, enriched))
    relaxed.sort(key=lambda item: (item[1].get("credibility_score", 0), item[0]), reverse=True)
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
        abs_txt = str(ref.get("summary") or ref.get("abstract") or "")
        enriched = ensure_methodology_on_reference(enriched, topic)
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


def build_literature_intelligence(
    topic: str,
    ranked_refs: List[Dict[str, object]],
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_stabilization: Optional[Dict[str, Any]] = None,
) -> Dict[str, object]:
    from evidence_intelligence import build_evidence_intelligence_bundle

    evidence = build_evidence_intelligence_bundle(topic, ranked_refs)
    refs = evidence.get("enriched_references") or ranked_refs or []
    qipsr_clusters: List[Dict[str, Any]] = []
    if methodology_bundle:
        qipsr_clusters = list(methodology_bundle.get("clusters") or [])
    method_counts: Dict[str, int] = {}
    if methodology_bundle and methodology_bundle.get("methodology_distribution"):
        method_counts = dict(methodology_bundle["methodology_distribution"])
    year_hist: Dict[str, int] = {}
    for ref in refs:
        if not method_counts:
            method = str(ref.get("methodology") or ref.get("methodology_family") or "unspecified")
            method_counts[method] = method_counts.get(method, 0) + 1
        y = str(ref.get("year", "") or "").strip()
        if y.isdigit():
            year_hist[y] = year_hist.get(y, 0) + 1
    dominant = sorted(method_counts.items(), key=lambda kv: kv[1], reverse=True)[:3]
    total = max(1, len(refs))
    saturation = round(min(1.0, sum(c for _, c in dominant) / total), 3)
    novelty_class = _novelty_class_from_saturation(saturation)

    # Methodology groups: QIPSR semantic clusters when available, else count buckets
    if qipsr_clusters:
        clusters = [
            {
                "label": c.get("label", ""),
                "count": c.get("count", 0),
                "cluster_id": c.get("cluster_id"),
                "methodology_group_id": c.get("methodology_group_id", ""),
                "metrics": c.get("cluster_metrics", []),
                "datasets": c.get("cluster_datasets", []),
            }
            for c in qipsr_clusters[:8]
        ]
    else:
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
        "evidence_intelligence": evidence,
        "mean_evidence_strength": evidence.get("mean_evidence_strength", 0),
        "mean_credibility": evidence.get("mean_credibility", 0),
        "credible_anchors": evidence.get("credible_anchors", []),
        "benchmark_families_detected": evidence.get("benchmark_families", []),
        "methodology_qipsr_backend": (methodology_bundle or {}).get("backend", ""),
        "underrepresented_methodologies": (methodology_bundle or {}).get("underrepresented_methodologies", []),
        "saturated_methodologies_qipsr": (methodology_bundle or {}).get("saturated_methodologies", []),
        "literature_stabilization": literature_stabilization or {},
        "duplicate_resolution": (literature_stabilization or {}).get("duplicate_resolution", {}),
        "cross_paper_consistency": (literature_stabilization or {}).get("cross_paper_consistency", {}),
        "methodology_family_collapse": (literature_stabilization or {}).get("methodology_families", {}),
        "scoring_hierarchy": "benchmark>ontology>reproducibility>deployment>semantic",
    }


def _trim_title(title: str, n: int = 48) -> str:
    t = (title or "").strip()
    if len(t) <= n:
        return t
    return t[: max(1, n - 1)] + "…"


def build_benchmark_intelligence(topic: str, plan: str = "") -> Dict[str, Any]:
    from benchmark_lineage import infer_mission_benchmark_ontology

    card = infer_mission_benchmark_ontology(topic, plan)
    return {
        "ontology": card.get("ontology"),
        "benchmark_families": card.get("benchmark_families", []),
        "mandatory_baselines": card.get("mandatory_baselines", []),
        "native_metrics": card.get("native_metrics", []),
        "evaluation_protocol": card.get("evaluation_protocol", ""),
        "forbidden_inheritance": card.get("forbidden_inheritance", []),
        "saturation_note": card.get("saturation_note", ""),
        "benchmark_risks": [
            "Temporal or document leakage across splits",
            "Weak OOD / rare-regime coverage",
            "Cross-domain metric inheritance",
        ],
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
                "  - Quantify uncertainty and instability by subgroup and evaluation slice",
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


_SATURATED_ARCHITECTURE_COMBOS: Tuple[Tuple[str, str], ...] = (
    (r"multi[- ]?agent", r"reinforcement|marl|\bppo\b|policy gradient"),
    (r"\bppo\b|proximal policy", r"graph neural|\bgnn\b|graph convolution"),
    (r"reinforcement learning|\bmarl\b", r"attention|transformer"),
    (r"communication[- ]aware", r"reinforcement|multi[- ]?agent"),
    (r"multimodal", r"reinforcement|ppo|actor-critic"),
    (r"\bgnn\b|graph neural", r"reinforcement|\bppo\b"),
)

_NOVELTY_FILLER = {
    "with",
    "using",
    "based",
    "study",
    "research",
    "model",
    "system",
    "framework",
    "approach",
    "method",
    "analysis",
}
_DIFFERENTIATION_AXES: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("benchmark delta", ("benchmark", "baseline", "metric", "ablation")),
    ("deployment realism", ("deployment", "latency", "throughput", "workflow", "operator")),
    ("robustness", ("robustness", "stress", "ood", "shift", "perturbation", "failure mode")),
    ("uncertainty and calibration", ("uncertainty", "calibration", "confidence", "risk score")),
    ("compute efficiency", ("compute", "memory", "flops", "efficiency", "edge", "quantization")),
    ("data regime", ("few-shot", "imbalance", "rare-event", "multisite", "multimodal", "sparse")),
)


def detect_architecture_stacking_novelty(text: str) -> Tuple[float, List[str]]:
    """Return saturation penalty in [0,1] and human-readable flags."""
    blob = (text or "").lower()
    flags: List[str] = []
    hits = 0
    for a, b in _SATURATED_ARCHITECTURE_COMBOS:
        if re.search(a, blob) and re.search(b, blob):
            hits += 1
            flags.append(f"saturated_combo:{a[:24]}+{b[:24]}")
    branded = len(re.findall(r"\b[A-Z]{2,5}(?:Net|Former|Flow|Guard|Core)\b", text or ""))
    if branded >= 3:
        hits += 1
        flags.append("synthetic_module_branding")
    penalty = min(1.0, hits * 0.22 + (0.12 if branded >= 2 else 0.0))
    return penalty, flags


def _focus_terms(text: str, *, limit: int = 6) -> List[str]:
    terms: List[str] = []
    seen = set()
    for tok in re.findall(r"[a-z]{4,}", (text or "").lower()):
        if tok in _NOVELTY_FILLER or tok in seen:
            continue
        seen.add(tok)
        terms.append(tok)
        if len(terms) >= limit:
            break
    return terms


def _gap_coverage(gap_text: str, plan_text: str) -> Tuple[float, List[str]]:
    gap_terms = _focus_terms(gap_text, limit=8)
    if not gap_terms:
        return 0.0, []
    plan_blob = (plan_text or "").lower()
    matched = [term for term in gap_terms if term in plan_blob]
    return round(len(matched) / max(len(gap_terms), 1), 4), matched[:6]


def _plan_differentiation_axes(plan_text: str, gap_text: str) -> List[str]:
    blob = f"{gap_text}\n{plan_text}".lower()
    axes: List[str] = []
    for axis, markers in _DIFFERENTIATION_AXES:
        if any(marker in blob for marker in markers):
            axes.append(axis)
    return axes[:6]


def _contrastive_anchor_summaries(ranked_refs: Optional[List[Dict[str, object]]]) -> List[str]:
    def _safe_num(value: object) -> float:
        try:
            return float(value or 0)
        except Exception:
            return 0.0

    anchors = sorted(
        list(ranked_refs or []),
        key=lambda ref: (
            _safe_num(ref.get("credibility_score", 0)),
            _safe_num(ref.get("evidence_strength", 0)),
            _safe_num(ref.get("citations", 0)),
        ),
        reverse=True,
    )[:3]
    summaries: List[str] = []
    for ref in anchors:
        title = str(ref.get("title") or "").strip()
        meth = str(ref.get("methodology_family") or ref.get("methodology") or "").strip()
        bench = str(ref.get("dominant_benchmark_family") or "").strip()
        venue = str(ref.get("venue") or "").strip()
        if not title:
            continue
        parts = [title]
        if meth:
            parts.append(f"method: {meth}")
        if bench:
            parts.append(f"benchmark: {bench}")
        if venue:
            parts.append(f"venue: {venue}")
        summaries.append(" | ".join(parts)[:240])
    return summaries


def estimate_novelty_realism(
    topic: str,
    gap_text: str,
    plan_text: str = "",
    ranked_refs: Optional[List[Dict[str, object]]] = None,
    literature_intelligence: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    """Saturation-aware novelty estimate — penalizes architecture stacking and weak-literature SOTA."""
    from literature_governance import literature_credibility_summary

    blob = f"{topic}\n{gap_text}\n{plan_text}"
    stack_penalty, stack_flags = detect_architecture_stacking_novelty(blob)
    lit = literature_intelligence or {}
    field_saturation = float(lit.get("research_saturation_estimate", 0) or 0)
    cred = literature_credibility_summary(list(ranked_refs or []))

    operational_signals = sum(
        1
        for k in (
            "latency",
            "throughput",
            "deployment",
            "robustness",
            "rare-event",
            "uncertainty",
            "compute budget",
            "scalability threshold",
            "communication overhead",
            "memory budget",
            "inference cost",
        )
        if k in blob.lower()
    )
    operational_bonus = min(0.25, operational_signals * 0.04)
    gap_coverage_score, matched_gap_terms = _gap_coverage(gap_text, plan_text)
    differentiation_axes = _plan_differentiation_axes(plan_text, gap_text)
    differentiation_bonus = min(0.2, 0.05 * len(differentiation_axes))
    gap_penalty = 0.18 if gap_coverage_score < 0.35 else 0.0
    contrastive_anchors = _contrastive_anchor_summaries(ranked_refs)

    base = max(0.0, 1.0 - field_saturation - stack_penalty - gap_penalty)
    realism = round(min(1.0, base + operational_bonus + differentiation_bonus), 4)
    if not cred.get("credible_for_sota", False):
        realism = round(min(realism, 0.55), 4)

    if realism >= 0.62:
        label = "operationally differentiated"
    elif realism >= 0.4:
        label = "moderate — benchmark delta required"
    else:
        label = "incremental / saturated — conservative framing required"

    return {
        "novelty_realism_score": realism,
        "novelty_realism_label": label,
        "field_saturation": field_saturation,
        "architecture_stacking_penalty": stack_penalty,
        "stacking_flags": stack_flags,
        "literature_credibility": cred,
        "operational_signal_count": operational_signals,
        "sota_from_weak_literature_blocked": not cred.get("credible_for_sota", False),
        "gap_coverage_score": gap_coverage_score,
        "matched_gap_terms": matched_gap_terms,
        "differentiation_axes": differentiation_axes,
        "contrastive_anchors": contrastive_anchors,
    }


def validate_novelty_strength(
    gap_text: str,
    ranked_refs: List[Dict[str, object]],
    *,
    topic: str = "",
    plan_text: str = "",
    literature_intelligence: Optional[Dict[str, object]] = None,
) -> str:
    estimate = estimate_novelty_realism(
        topic, gap_text, plan_text, ranked_refs, literature_intelligence
    )
    credible_refs = [
        r for r in (ranked_refs or []) if float(r.get("credibility_score", 0) or 0) >= 0.4
    ]
    top_titles = [str(ref.get("title", "")) for ref in (credible_refs or ranked_refs)[:3]]
    lines = [
        "Novelty Validation (ORION FINAL — saturation-aware, evidence-grounded)",
        f"- Novelty realism score: {estimate['novelty_realism_score']} ({estimate['novelty_realism_label']})",
        f"- Field saturation estimate: {estimate['field_saturation']}",
        f"- Architecture-stacking penalty: {estimate['architecture_stacking_penalty']}",
        f"- Gap coverage score: {estimate.get('gap_coverage_score')}",
        f"- Mean literature credibility: {estimate['literature_credibility'].get('mean_credibility', 'n/a')}",
        f"- SOTA from weak literature blocked: {estimate['sota_from_weak_literature_blocked']}",
        f"- Required differentiation axes: {estimate.get('differentiation_axes') or ['benchmark delta', 'deployment realism', 'robustness']}",
        "- Forbidden: novelty from acronym changes, module stacking, or superficial MARL+CV+PPO recombination alone.",
        f"- Credible reference anchors: {top_titles}",
    ]
    if estimate.get("stacking_flags"):
        lines.append(f"- Saturation flags: {estimate['stacking_flags'][:6]}")
    if estimate.get("matched_gap_terms"):
        lines.append(f"- Gap terms carried into the plan: {estimate['matched_gap_terms'][:6]}")
    if estimate.get("contrastive_anchors"):
        lines.append("- Contrastive anchor papers:")
        for anchor in list(estimate.get("contrastive_anchors") or [])[:3]:
            lines.append(f"  * {anchor}")
    lines.append(f"- Gap anchor excerpt: {(gap_text or '')[:500]}")
    return "\n".join(lines)
