"""
ORION — scientific evidence intelligence.

Transforms literature records into methodology-aware, benchmark-grounded evidence
profiles using title + abstract (not embedding similarity alone).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

# (pattern, family, confidence_boost_when_in_abstract)
_METHODOLOGY_RULES: Tuple[Tuple[str, str, float], ...] = (
    (r"retrieval[- ]augment|rag\b|dense passage", "retrieval-augmented generation", 0.15),
    (r"diffusion model|denoising diffusion|ddpm|score[- ]based generative", "diffusion generative modeling", 0.15),
    (r"contrastive learning|simclr|clip\b|moco\b", "contrastive representation learning", 0.12),
    (r"graph neural|gnn\b|graph convolution|message passing", "graph neural network modeling", 0.12),
    (r"convlstm|conv[- ]?lstm", "ConvLSTM spatiotemporal architecture", 0.14),
    (r"temporal fusion transformer|\btft\b", "temporal fusion transformer forecasting", 0.14),
    (r"bidirectional lstm|bi[- ]?lstm", "bidirectional LSTM sequence modeling", 0.1),
    (r"\blstm\b|\bgru\b|recurrent neural", "recurrent neural sequence modeling (LSTM/GRU family)", 0.08),
    (r"encoder[- ]decoder|seq2seq", "transformer encoder-decoder", 0.1),
    (r"\bgpt\b|large language model|llm\b|instruction[- ]tun", "large language model / transformer LM", 0.12),
    (r"transformer|self[- ]attention|multi[- ]head attention", "transformer attention architecture", 0.08),
    (r"xgboost|lightgbm|gradient boost", "gradient-boosted decision trees", 0.12),
    (r"random forest", "random forest ensemble", 0.1),
    (r"temporal convolution|\btcn\b", "temporal convolutional network", 0.1),
    (r"physics[- ]informed|pinn\b", "physics-informed neural modeling", 0.14),
    (r"variational autoencoder|vae\b|variational bayes", "variational Bayesian / VAE modeling", 0.1),
    (r"u-net|unet|resnet|convolutional neural|\bcnn\b", "convolutional neural network (incl. U-Net/ResNet)", 0.1),
    (r"semantic segmentation|mask r-cnn|deeplab", "semantic/instance segmentation", 0.14),
    (r"object detection|yolo|faster r-cnn|detr\b", "object detection architecture", 0.14),
    (r"anomaly detection|outlier detection|isolation forest", "anomaly detection system", 0.12),
    (r"intrusion detection|network intrusion|\bids\b", "intrusion detection / network security ML", 0.14),
    (r"proximal policy|ppo\b|actor[- ]critic|policy gradient|deep reinforcement", "reinforcement / policy optimization", 0.14),
    (r"quantization|int8|edge deployment|on-device|mobile inference", "quantized / edge inference deployment", 0.12),
    (r"knowledge distillation|model compression|pruning", "model compression / distillation", 0.1),
    (r"meta[- ]learning|few[- ]shot|maml\b", "meta-learning or few-shot adaptation", 0.12),
    (r"mamba|state space model|ssm\b", "structured state-space / long-sequence model", 0.12),
    (r"vision[- ]language|multimodal|clip\b", "vision-language or multimodal transformer", 0.12),
    (r"question answering|\bsquad\b|\bglue\b", "question-answering / NLU benchmark system", 0.1),
    (r"summarization|abstractive|extractive summary", "summarization framework", 0.1),
    (r"ranking|learning to rank|mrr\b|ndcg|recall@", "learning-to-rank / retrieval evaluation", 0.12),
    (r"forecast|nowcast|multi[- ]horizon|time series predict", "multi-horizon forecasting system", 0.12),
    (r"scheduling|combinatorial optim|mixed[- ]integer", "combinatorial optimization / scheduling", 0.12),
    (r"federated learning|privacy[- ]preserving", "federated / privacy-preserving ML", 0.1),
)

_BENCHMARK_PATTERNS: Tuple[Tuple[str, str, Tuple[str, ...]], ...] = (
    (r"\bcoco\b|mscoco|panoptic", "vision_detection_segmentation", ("mAP", "mask AP", "bbox AP")),
    (r"\bimagenet\b|ilsvrc", "image_classification", ("top-1 accuracy", "top-5 accuracy")),
    (r"\bglue\b|\bsuperglue\b|\bmmlu\b", "nlp_understanding", ("accuracy", "F1", "EM")),
    (r"\bsquad\b|natural questions|triviaqa", "question_answering", ("EM", "F1")),
    (r"\bcicids\b|\bnsl-kdd\b|unsw-nb15|bot-iot", "intrusion_detection", ("F1", "ROC-AUC", "MCC")),
    (r"\bpm2\.5\b|openaq|air quality index|\baqi\b", "atmospheric_forecasting", ("RMSE", "MAE", "R2")),
    (r"era5|ecmwf|streamflow|hydrology|flood", "geophysical_forecasting", ("RMSE", "MAE", "NSE")),
    (r"\bms marco\b|beir\b|natural questions retrieval", "information_retrieval", ("MRR", "Recall@k", "nDCG")),
    (r"\bwmt\b|bleu|machine translation", "machine_translation", ("BLEU", "chrF")),
    (r"\batari\b|mujoco|procgen|dm_control", "rl_environment", ("return", "success rate")),
    (r"\bcityscapes\b|ade20k|pascal voc", "semantic_segmentation", ("mIoU", "pixel accuracy")),
    (r"\bmlperf\b|mlperf inference|datacenter", "systems_inference_benchmark", ("latency", "throughput", "energy")),
)


def extract_abstract(ref: Dict[str, Any]) -> str:
    for key in ("abstract", "summary", "snippet", "description"):
        val = str(ref.get(key, "") or "").strip()
        if len(val) > 40 and "not specified" not in val.lower()[:80]:
            return val[:12000]
    return ""


def _blob(ref: Dict[str, Any]) -> str:
    title = str(ref.get("title", ""))
    abstract = extract_abstract(ref)
    venue = str(ref.get("venue", ""))
    return f"{title}\n{abstract}\n{venue}".strip()


def infer_methodology_family(text: str, topic: str = "") -> Dict[str, Any]:
    """Infer methodology from title+abstract with confidence — never returns 'inconclusive' if signals exist."""
    blob = f"{text}\n{topic}".lower()
    has_abstract = len(text) > 200
    best_family = ""
    best_score = 0.0
    hits: List[str] = []
    for pattern, family, boost in _METHODOLOGY_RULES:
        if re.search(pattern, blob, flags=re.IGNORECASE):
            score = 0.55 + boost + (0.1 if has_abstract else 0.0)
            hits.append(family)
            if score > best_score:
                best_score = score
                best_family = family
    if not best_family:
        tl = blob[:400]
        if any(k in tl for k in ("classif", "detection", "segment")):
            best_family = "supervised discriminative learning (classification/detection family)"
        elif "forecast" in tl or "time series" in tl:
            best_family = "temporal supervised forecasting"
        elif "optim" in tl or "schedul" in tl:
            best_family = "optimization-based decision system"
        else:
            best_family = "empirical ML system (family inferred from mission context — refine with benchmark card)"
        best_score = 0.35
    return {
        "methodology_family": best_family,
        "methodology_confidence": round(min(1.0, best_score), 4),
        "methodology_signals": hits[:5],
        "abstract_used": has_abstract,
    }


def infer_benchmark_lineage(text: str, topic: str = "") -> Dict[str, Any]:
    blob = f"{text}\n{topic}".lower()
    families: List[str] = []
    metrics: List[str] = []
    for pattern, family, mets in _BENCHMARK_PATTERNS:
        if re.search(pattern, blob, flags=re.IGNORECASE):
            families.append(family)
            metrics.extend(mets)
    dominant = families[0] if families else "mission-derived benchmark family (explicit dataset required)"
    return {
        "benchmark_families": families[:6],
        "dominant_benchmark_family": dominant,
        "benchmark_native_metrics": list(dict.fromkeys(metrics))[:8],
        "benchmark_lineage_confidence": round(min(1.0, 0.3 + 0.15 * len(families)), 4),
    }


def infer_deployment_signals(text: str) -> Dict[str, Any]:
    blob = (text or "").lower()
    signals = []
    for k, label in (
        ("latency", "latency_constraints"),
        ("throughput", "throughput_analysis"),
        ("memory", "memory_budget"),
        ("edge", "edge_deployment"),
        ("gpu", "compute_budget"),
        ("flops", "compute_complexity"),
        ("real-time", "real_time_claim"),
        ("communication overhead", "communication_cost"),
        ("energy", "energy_constraint"),
        ("batch size", "serving_configuration"),
    ):
        if k in blob:
            signals.append(label)
    vague = any(v in blob for v in ("scalable", "production-grade", "enterprise", "low-latency")) and len(signals) < 2
    return {
        "deployment_signals": signals,
        "deployment_vague_only": vague,
        "deployment_realism_score": round(min(1.0, len(signals) * 0.18), 4),
    }


def infer_metric_compatibility(methodology: str, benchmark_family: str, topic: str) -> List[str]:
    mf = (methodology or "").lower()
    bf = (benchmark_family or "").lower()
    tl = (topic or "").lower()
    if "forecast" in bf or "forecast" in tl:
        return ["RMSE", "MAE", "MAPE", "R2"]
    if "intrusion" in bf or "intrusion" in tl or "cyber" in tl:
        return ["F1", "ROC-AUC", "MCC", "Precision", "Recall"]
    if "retrieval" in bf or "retrieval" in mf:
        return ["MRR", "Recall@k", "nDCG"]
    if "segmentation" in bf or "segmentation" in mf:
        return ["mIoU", "pixel accuracy"]
    if "detection" in bf or "detection" in mf:
        return ["mAP", "AP50", "AP75"]
    if "nlp" in bf or "question" in bf or "llm" in mf:
        return ["F1", "EM", "accuracy", "BLEU/ROUGE if generative"]
    if "rl_environment" in bf:
        return ["episode return", "success rate", "sample efficiency"]
    return ["task-native primary metric (max 2)", "secondary diagnostic metric (max 2)"]


def attach_methodology_fields(ref: Dict[str, Any], topic: str = "") -> Dict[str, Any]:
    """Ensure every reference has methodology + methodology_family labels."""
    out = dict(ref)
    if str(out.get("methodology_source", "")).startswith("qipsr"):
        family = str(out.get("methodology_family") or out.get("methodology") or "").strip()
        if family:
            return out
    try:
        from semantic_engine.literature_methodology_qipsr import (
            analyze_literature_methodologies,
            methodology_qipsr_enabled,
        )

        if methodology_qipsr_enabled():
            bundle = analyze_literature_methodologies(topic, [out])
            enriched = bundle.get("enriched_refs") or []
            if enriched:
                return dict(enriched[0])
    except Exception:
        pass
    blob = _blob(out)
    meth = infer_methodology_family(blob, topic)
    family = str(meth.get("methodology_family") or "").strip()
    if not family:
        family = "empirical ML system (topic-context inference)"
    out["methodology_family"] = family
    out["methodology"] = str(out.get("methodology") or family)
    out["methodology_confidence"] = meth.get("methodology_confidence", 0.35)
    out["methodology_signals"] = meth.get("methodology_signals", [])
    return out


def enrich_reference_evidence(ref: Dict[str, Any], topic: str = "") -> Dict[str, Any]:
    """Attach evidence profile to a single reference."""
    from literature_governance import score_paper_credibility

    out_pre = dict(ref)
    if str(out_pre.get("methodology_source", "")).startswith("qipsr"):
        meth = {
            "methodology_family": out_pre.get("methodology_family"),
            "methodology_confidence": out_pre.get("methodology_confidence", 0.5),
            "methodology_signals": out_pre.get("methodology_signals", []),
        }
        blob = _blob(out_pre)
    else:
        blob = _blob(ref)
        try:
            from semantic_engine.literature_methodology_qipsr import (
                analyze_literature_methodologies,
                methodology_qipsr_enabled,
            )

            if methodology_qipsr_enabled():
                enriched = (analyze_literature_methodologies(topic, [dict(ref)]).get("enriched_refs") or [])
                if enriched:
                    out_pre = enriched[0]
                    meth = {
                        "methodology_family": out_pre.get("methodology_family"),
                        "methodology_confidence": out_pre.get("methodology_confidence", 0.5),
                        "methodology_signals": out_pre.get("methodology_signals", []),
                    }
                    blob = _blob(out_pre)
                else:
                    meth = infer_methodology_family(blob, topic)
            else:
                meth = infer_methodology_family(blob, topic)
        except Exception:
            meth = infer_methodology_family(blob, topic)
    bench = infer_benchmark_lineage(blob, topic)
    deploy = infer_deployment_signals(blob)
    cred = score_paper_credibility(ref)
    metrics = infer_metric_compatibility(
        meth["methodology_family"], bench.get("dominant_benchmark_family", ""), topic
    )
    out = dict(out_pre)
    out.update(cred)
    if isinstance(meth, dict) and "methodology_family" in meth:
        out.update({k: v for k, v in meth.items() if k.startswith("methodology")})
    else:
        out.update(meth)
    out.update(bench)
    out.update(deploy)
    family = str(meth.get("methodology_family") or "empirical ML system").strip()
    out["methodology"] = str(out.get("methodology") or family)
    out["methodology_family"] = family
    out["compatible_metrics"] = metrics
    out["evidence_strength"] = round(
        0.45 * float(cred.get("credibility_score", 0))
        + 0.35 * float(meth.get("methodology_confidence", 0))
        + 0.2 * float(bench.get("benchmark_lineage_confidence", 0)),
        4,
    )
    return out


def enrich_references_batch(
    refs: List[Dict[str, Any]],
    topic: str = "",
    session_analysis: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    rows = [dict(r) for r in (refs or [])]
    if not rows:
        return []
    try:
        from semantic_engine.literature_methodology_qipsr import (
            analyze_literature_methodologies,
            methodology_qipsr_enabled,
        )

        if methodology_qipsr_enabled():
            bundle = analyze_literature_methodologies(topic, rows, session_analysis=session_analysis)
            rows = list(bundle.get("enriched_refs") or rows)
    except Exception:
        pass
    return [enrich_reference_evidence(r, topic) for r in rows]


def build_evidence_intelligence_bundle(topic: str, ranked_refs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate evidence intelligence for gap/novelty/planning."""
    enriched = enrich_references_batch(ranked_refs, topic)
    if not enriched:
        return {
            "topic": topic,
            "reference_count": 0,
            "methodology_distribution": {},
            "benchmark_families": [],
            "mean_evidence_strength": 0.0,
            "mean_credibility": 0.0,
            "credible_anchors": [],
            "weak_literature_fraction": 1.0,
        }
    meth_dist: Dict[str, int] = {}
    bench_fams: Dict[str, int] = {}
    for r in enriched:
        m = str(r.get("methodology_family", "unknown"))
        meth_dist[m] = meth_dist.get(m, 0) + 1
        for bf in r.get("benchmark_families") or []:
            bench_fams[str(bf)] = bench_fams.get(str(bf), 0) + 1
    cred_scores = [float(r.get("credibility_score", 0) or 0) for r in enriched]
    ev_scores = [float(r.get("evidence_strength", 0) or 0) for r in enriched]
    weak = sum(1 for r in enriched if r.get("weak_literature")) / max(len(enriched), 1)
    credible = [r for r in enriched if float(r.get("credibility_score", 0) or 0) >= 0.4]
    credible.sort(key=lambda x: float(x.get("evidence_strength", 0) or 0), reverse=True)
    return {
        "topic": topic,
        "reference_count": len(enriched),
        "enriched_references": enriched,
        "methodology_distribution": meth_dist,
        "benchmark_families": sorted(bench_fams.items(), key=lambda kv: -kv[1])[:8],
        "mean_evidence_strength": round(sum(ev_scores) / len(ev_scores), 4),
        "mean_credibility": round(sum(cred_scores) / len(cred_scores), 4),
        "credible_anchors": [
            {
                "title": str(r.get("title", ""))[:140],
                "methodology": r.get("methodology_family"),
                "benchmark_family": r.get("dominant_benchmark_family"),
                "credibility": r.get("credibility_score"),
            }
            for r in credible[:8]
        ],
        "weak_literature_fraction": round(weak, 4),
    }
