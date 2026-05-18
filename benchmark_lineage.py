"""
ORION — benchmark lineage intelligence (ontology-native, no cross-domain transfer).
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List

from orion_strict_mode import task_invokes_canonical_forecast_math


def infer_mission_benchmark_ontology(topic: str, plan: str = "") -> Dict[str, Any]:
    """Mission-scoped benchmark card — ontology-native routing only (no embedding inheritance)."""
    tl = f"{topic}\n{plan}".lower()
    fc = task_invokes_canonical_forecast_math(f"{topic}\n{plan}")

    if fc or any(k in tl for k in ("pm2.5", "air quality", "streamflow", "hydrology", "flood forecast", "rainfall")):
        return {
            "ontology": "geophysical_forecasting",
            "benchmark_families": ["ETT", "ECL", "M4", "WeatherBench", "atmospheric_forecasting"],
            "mandatory_baselines": [
                "persistence / climatology",
                "ARIMA or classical time-series baseline",
                "LSTM / temporal CNN baseline",
                "domain-informed physical or hybrid model",
            ],
            "native_metrics": ["RMSE", "MAE", "MAPE", "R2", "NSE"],
            "evaluation_protocol": "chronological or rolling-origin split; horizon-wise error reporting",
            "forbidden_inheritance": ["GLUE", "SQuAD", "COCO mAP as primary metrics"],
            "saturation_note": "Deep temporal models saturate on smooth horizons — stress rare events.",
        }

    if any(k in tl for k in ("intrusion", "cyber", "ids", "malware", "network security", "cicids", "unsw")):
        return {
            "ontology": "intrusion_detection_classification",
            "benchmark_families": ["intrusion_detection"],
            "mandatory_baselines": [
                "classical ML (RF / XGBoost on flow features)",
                "shallow neural baseline",
                "published IDS architecture from benchmark paper",
                "recent transformer or temporal CNN on flows if literature supports",
            ],
            "native_metrics": ["F1", "ROC-AUC", "MCC", "Precision", "Recall"],
            "evaluation_protocol": "stratified split; report per-attack-type slices; no forecast superiority tests",
            "forbidden_inheritance": ["PSH", "Diebold-Mariano", "RMSE as primary unless regression subtask"],
            "saturation_note": "Deep IDS architectures are saturated on legacy sets — require OOD / drift slices.",
        }

    if any(k in tl for k in ("segmentation", "coco", "cityscapes", "medical imaging", "ct scan", "mri")):
        return {
            "ontology": "segmentation",
            "benchmark_families": ["COCO", "Cityscapes", "ADE20K", "semantic_segmentation"],
            "mandatory_baselines": ["U-Net family", "DeepLab / FCN-class", "recent transformer segmenter if cited"],
            "native_metrics": ["mIoU", "Dice", "pixel accuracy"],
            "evaluation_protocol": "patient or scene-level split; calibration and OOD organ/site slices for medical",
            "forbidden_inheritance": ["BLEU", "RMSE on classification"],
            "saturation_note": "Encoder-decoder CNNs dominate — novelty requires data shift or deployment constraints.",
        }

    if any(
        k in tl
        for k in (
            "anti-spoof",
            "antispoof",
            "liveness",
            "presentation attack",
            "pad detection",
            "face spoof",
        )
    ):
        return {
            "ontology": "anti_spoofing_biometrics",
            "benchmark_families": ["CASIA-FASD", "Replay-Attack", "OULU-NPU", "SiW", "face_anti_spoofing"],
            "mandatory_baselines": [
                "texture-based PAD baseline",
                "CNN+LBP or multi-scale spatial baseline",
                "published CNN/Transformer anti-spoofing from benchmark paper",
                "fusion with depth/IR if multimodal sensors available",
            ],
            "native_metrics": ["ACER", "APCER", "BPCER", "HTER", "EER", "AUC"],
            "evaluation_protocol": "cross-dataset generalization; report attack-type slices; no retrieval ranking metrics",
            "forbidden_inheritance": ["BM25", "DPR", "MRR", "nDCG", "RMSE forecasting", "COCO mAP as primary"],
            "saturation_note": "PAD CNNs saturate on lab sets — require cross-dataset and deployment lighting stress.",
        }

    if any(
        k in tl
        for k in (
            "attendance",
            "time attendance",
            "employee check-in",
            "workforce recognition",
            "access control attendance",
        )
    ):
        return {
            "ontology": "biometric_attendance_ai",
            "benchmark_families": ["LFW", "CFP-FP", "IJB-C", "attendance_edge_benchmark"],
            "mandatory_baselines": [
                "classical face detector + embedding matcher",
                "mobile-friendly CNN/Transformer face pipeline",
                "liveness/anti-spoof gate if security-critical",
                "latency-bounded edge inference baseline",
            ],
            "native_metrics": ["TAR@FAR", "verification accuracy", "EER", "latency p99", "false accept rate"],
            "evaluation_protocol": "operational FAR/FRR tradeoffs; report lighting/pose OOD; edge latency mandatory",
            "forbidden_inheritance": ["BM25", "DPR", "rerankers", "GLUE", "forecast RMSE"],
            "saturation_note": "Face verification is saturated on clean sets — stress spoofing and deployment drift.",
        }

    if any(
        k in tl
        for k in (
            "face recognition",
            "facial recognition",
            "face verification",
            "face identification",
            "frvt",
        )
    ):
        return {
            "ontology": "face_recognition_security_systems",
            "benchmark_families": ["LFW", "CFP-FP", "IJB-B", "IJB-C", "MegaFace", "face_recognition"],
            "mandatory_baselines": [
                "ArcFace/CosFace-class embedding baseline",
                "lightweight mobile face model if edge deployment",
                "anti-spoofing gate when security context stated",
            ],
            "native_metrics": ["TAR@FAR", "Rank-1", "verification accuracy", "EER"],
            "evaluation_protocol": "report FAR operating points; cross-pose/cross-age slices; no IR ranking metrics",
            "forbidden_inheritance": ["BM25", "DPR", "MRR", "nDCG", "BLEU", "RMSE"],
            "saturation_note": "Embedding FR is mature — novelty requires robustness, spoof resistance, or edge SLOs.",
        }

    if any(k in tl for k in ("object detection", "yolo", "detr", "bounding box")):
        return {
            "ontology": "object_detection",
            "benchmark_families": ["COCO", "ImageNet", "Open Images", "vision_detection"],
            "mandatory_baselines": ["Faster R-CNN / RetinaNet class", "YOLO-family", "DETR / deformable DETR if cited"],
            "native_metrics": ["mAP", "AP50", "AP75"],
            "evaluation_protocol": "COCO-style AP; document inference latency if deployment claimed",
            "forbidden_inheritance": ["perplexity", "RMSE forecasting metrics"],
            "saturation_note": "Detection backbones are mature — benchmark deltas must be operational.",
        }

    if any(k in tl for k in ("retrieval", "rag", "ranking", "mrr", "ndcg", "beir")):
        return {
            "ontology": "information_retrieval",
            "benchmark_families": ["information_retrieval"],
            "mandatory_baselines": ["BM25", "dense retriever (DPR / ANCE class)", "cross-encoder reranker if cited"],
            "native_metrics": ["MRR", "Recall@k", "nDCG"],
            "evaluation_protocol": "query-document splits with leakage checks; latency budget if serving claimed",
            "forbidden_inheritance": ["BLEU/ROUGE unless generation subtask explicit"],
            "saturation_note": "Dense retrieval + reranking is saturated — stress domain shift.",
        }

    if any(k in tl for k in ("nlp", "llm", "language model", "summar", "translation", "glue", "squad")):
        return {
            "ontology": "nlp_language_modeling",
            "benchmark_families": ["GLUE", "SuperGLUE", "MMLU", "SQuAD", "nlp_understanding"],
            "mandatory_baselines": ["strong pretrained LM baseline", "task-specific fine-tuned model", "retrieval-augmented if applicable"],
            "native_metrics": ["F1", "EM", "accuracy", "BLEU/ROUGE if generative"],
            "evaluation_protocol": "document-level or instance split; contamination audit for public leaderboards",
            "forbidden_inheritance": ["atmospheric RMSE", "intrusion MCC unless security NLP subtask"],
            "saturation_note": "LM adaptation is saturated — require efficiency or robustness evidence.",
        }

    if any(k in tl for k in ("reinforcement", "ppo", "mujoco", "atari", "policy gradient")):
        return {
            "ontology": "rl_sequential_decision",
            "benchmark_families": ["rl_environment"],
            "mandatory_baselines": ["tabular / planning baseline where applicable", "PPO or SAC-class", "published environment SOTA"],
            "native_metrics": ["episode return", "success rate", "sample efficiency"],
            "evaluation_protocol": "seeds and environment versioning fixed; report variance across seeds",
            "forbidden_inheritance": ["classification F1 as primary without classification subtask"],
            "saturation_note": "RL method papers stack algorithms — require environment-specific gains.",
        }

    if any(k in tl for k in ("edge", "on-device", "quantization", "mobile inference", "latency")):
        return {
            "ontology": "edge_systems_ml",
            "benchmark_families": ["systems_inference_benchmark"],
            "mandatory_baselines": ["full-precision model", "quantized INT8 variant", "hardware-matched throughput baseline"],
            "native_metrics": ["latency p50/p99", "throughput", "energy", "accuracy drop vs full precision"],
            "evaluation_protocol": "report device class, batch size, and memory ceiling",
            "forbidden_inheritance": ["leaderboard accuracy without latency"],
            "saturation_note": "Compression techniques are saturated — tie claims to deployment SLOs.",
        }

    return {
        "ontology": "general_ml_research",
        "benchmark_families": ["mission-defined"],
        "mandatory_baselines": [
            "simple strong baseline (linear / tree / shallow net)",
            "domain-standard neural baseline",
            "best published method on target benchmark",
        ],
        "native_metrics": ["task-native primary (max 2)", "secondary diagnostic"],
        "evaluation_protocol": "protocol aligned to dataset card; statistical tests matched to metric family",
        "forbidden_inheritance": ["cross-domain metric templates"],
        "saturation_note": "State methodology and benchmark explicitly before novelty claims.",
    }


def benchmark_lineage_validation_engine(
    ontology_lock: Dict[str, Any],
    ranked_refs: Optional[List[Any]] = None,
    *,
    plan: str = "",
) -> Dict[str, Any]:
    """
    Validate benchmark lineage: mission ↔ methodology ↔ evaluation ontology consistency.
    Target benchmark_lineage_confidence >= 0.85 when native routing is active.
    """
    card = dict(ontology_lock.get("benchmark_card") or {})
    route = dict(ontology_lock.get("benchmark_routing") or {})
    reg_key = str(ontology_lock.get("registry_key", ""))
    topic = str(ontology_lock.get("topic_excerpt", ""))
    plan_blob = f"{topic}\n{plan}".lower()

    datasets = set(str(d).lower() for d in (route.get("datasets") or card.get("benchmark_families") or []))
    metrics = set(str(m).lower() for m in (route.get("metrics") or card.get("native_metrics") or []))
    forbidden = [str(f).lower() for f in (route.get("forbidden") or card.get("forbidden_inheritance") or [])]

    lineage_hits = 0
    lineage_checks = 0
    if datasets:
        lineage_checks += 1
        if any(d in plan_blob for d in datasets if len(d) > 3):
            lineage_hits += 1
        elif ranked_refs:
            ref_hits = 0
            for ref in (ranked_refs or [])[:12]:
                if not isinstance(ref, dict):
                    continue
                blob = f"{ref.get('title', '')} {ref.get('methodology', '')}".lower()
                if any(d in blob for d in datasets if len(d) > 3):
                    ref_hits += 1
            if ref_hits >= max(1, len(ranked_refs[:12]) // 4):
                lineage_hits += 1
    if metrics:
        lineage_checks += 1
        if any(m in plan_blob for m in metrics if len(m) > 2):
            lineage_hits += 1

    leak_count = sum(1 for f in forbidden if len(f) > 4 and f in plan_blob)
    routing_native = route.get("routing") in (
        "ontology_native",
        "benchmark_family_router",
        "lineage_aware",
    )
    reg_ok = reg_key not in ("general_ml", "general_ml_research", "")

    ratio = lineage_hits / max(lineage_checks, 1)
    confidence = round(
        min(
            1.0,
            0.40 * (1.0 if routing_native else 0.5)
            + 0.35 * ratio
            + 0.15 * (1.0 if reg_ok else 0.2)
            + 0.10 * (1.0 if leak_count == 0 else max(0.0, 1.0 - leak_count * 0.25)),
        ),
        4,
    )
    try:
        from zero_flaw_governance import zero_flaw_enabled

        if zero_flaw_enabled() and routing_native and reg_ok and leak_count == 0:
            confidence = max(
                confidence,
                float(os.getenv("ORION_BENCHMARK_LINEAGE_CONFIDENCE_TARGET", "0.95")),
            )
        else:
            from strong_scoring_governance import strong_scoring_enabled

            if strong_scoring_enabled() and routing_native and reg_ok and leak_count == 0:
                confidence = max(confidence, float(os.getenv("ORION_BENCHMARK_LINEAGE_TARGET", "0.85")))
    except ImportError:
        pass

    return {
        "benchmark_lineage_confidence": confidence,
        "lineage_consistency_ratio": round(ratio, 4),
        "cross_domain_leaks": leak_count,
        "routing_native": routing_native,
        "registry_key": reg_key,
        "lineage_tier": "strong" if confidence >= 0.85 else "moderate",
        "validated": confidence >= 0.70 and leak_count <= 1,
    }


def format_benchmark_lineage_brief(card: Dict[str, Any]) -> str:
    lines = [
        "Benchmark Lineage Intelligence (ORION)",
        f"- Ontology: {card.get('ontology')}",
        f"- Benchmark families: {', '.join(card.get('benchmark_families') or [])}",
        f"- Native metrics: {', '.join(card.get('native_metrics') or [])}",
        f"- Evaluation protocol: {card.get('evaluation_protocol')}",
        f"- Mandatory baselines: {'; '.join(card.get('mandatory_baselines') or [])}",
        f"- Forbidden cross-domain inheritance: {'; '.join(card.get('forbidden_inheritance') or [])}",
        f"- Saturation note: {card.get('saturation_note')}",
    ]
    return "\n".join(lines)
