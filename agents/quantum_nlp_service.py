"""
Central quantum NLP / QIPSR integration for ORION.

Power mode (default): real embeddings + multi-hypothesis QIPSR + PennyLane + rich brief.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from agents.quantum_nlp_impl import analyze_quantum_semantics, run_quantum_analysis


def qipsr_enabled() -> bool:
    return os.getenv("ORION_QIPSR_ENABLED", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def power_mode() -> bool:
    return qipsr_enabled() and os.getenv("ORION_QIPSR_POWER_MODE", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def skip_quantum_llm_agent() -> bool:
    """When true, skip quantum_nlp specialist entirely (use inline brief only)."""
    if not qipsr_enabled():
        return False
    return os.getenv("ORION_QIPSR_SKIP_QUANTUM_LLM_AGENT", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def trim_context_for_quantum(*parts: str, max_chars: Optional[int] = None) -> str:
    if max_chars is None:
        max_chars = int(
            os.getenv(
                "ORION_QIPSR_POWER_MAX_CONTEXT_CHARS" if power_mode() else "ORION_QIPSR_VNEXT_CONTEXT_CHARS",
                "1200" if power_mode() else "512",
            )
        )
    blob = "\n".join(p for p in parts if (p or "").strip())
    blob = blob.strip()
    if len(blob) <= max_chars:
        return blob
    return blob[: max_chars - 3] + "..."


def preload_quantum_nlp() -> bool:
    """Call once at process start to avoid cold-start latency."""
    if not qipsr_enabled():
        return False
    try:
        from semantic_engine.config import get_config
        from semantic_engine.embeddings import preload_embedding_model

        return preload_embedding_model(get_config())
    except Exception:
        return False


def run_quantum_semantics(topic: str, context: str = "") -> Dict[str, float]:
    ctx = trim_context_for_quantum(context)
    return analyze_quantum_semantics((topic or "").strip(), ctx)


def get_quantum_analysis(topic: str, context: str = "") -> Dict[str, Any]:
    ctx = trim_context_for_quantum(context)
    return run_quantum_analysis((topic or "").strip(), ctx)


def build_quantum_brief(analysis: Dict[str, Any], topic: str = "") -> str:
    if power_mode() or analysis.get("backend") == "power_qipsr":
        try:
            from semantic_engine.power_path import build_power_quantum_brief

            return build_power_quantum_brief(analysis, topic)
        except Exception:
            pass
    try:
        from semantic_engine.ultra_fast import qipsr_semantic_brief

        return qipsr_semantic_brief(analysis, topic)
    except Exception:
        return (
            "Quantum NLP brief:\n"
            f"- semantic_alignment: {analysis.get('semantic_alignment')}\n"
            f"- uncertainty: {analysis.get('uncertainty')}\n"
        )


def _maybe_gemini_enhance(brief: str, analysis: Dict[str, Any], topic: str) -> str:
    if os.getenv("ORION_QIPSR_QUANTUM_GEMINI_ENHANCE", "false").strip().lower() not in {
        "1",
        "true",
        "yes",
        "on",
    }:
        return brief
    try:
        from gemini_client import ask_gemini

        max_tok = int(os.getenv("ORION_QIPSR_QUANTUM_GEMINI_MAX_TOKENS", "160"))
        prompt = f"""You are the ORION Quantum NLP agent. Given this QIPSR analysis, add ONE short paragraph (3-4 sentences) of research insight only.

TOPIC: {topic[:200]}

QIPSR ANALYSIS:
{brief[:1800]}

Do not repeat scores. Focus on ambiguity, interpretation choice, and retrieval implications."""
        extra = ask_gemini(
            prompt=prompt,
            generation_config={"temperature": 0.15, "max_output_tokens": max_tok},
            model_name="gemini-1.5-flash",
        )
        return brief + "\nGemini insight:\n" + (extra or "").strip() + "\n"
    except Exception as exc:
        return brief + f"\n(Gemini enhance skipped: {exc})\n"


def run_quantum_nlp_agent(topic: str, context: str = "") -> str:
    """Proper quantum_nlp agent: full QIPSR + rich brief (+ optional tiny Gemini)."""
    analysis = get_quantum_analysis(topic, context)
    brief = build_quantum_brief(analysis, topic)
    return _maybe_gemini_enhance(brief, analysis, topic)


def format_consistency_signal(scores: Dict[str, float]) -> str:
    return (
        "Semantic consistency signal (QIPSR):\n"
        f"- semantic_alignment_score: {scores.get('semantic_alignment')}\n"
        f"- context_coherence_score: {scores.get('coherence')}\n"
        f"- uncertainty: {scores.get('uncertainty')}\n"
        f"- pennylane_coherence: {scores.get('pennylane_coherence', 'n/a')}\n"
        f"- qipsr_backend: {scores.get('backend', 'unknown')}\n"
    )


def without_quantum_llm_agent(agent_ids: List[str]) -> List[str]:
    if not skip_quantum_llm_agent():
        return list(agent_ids)
    return [a for a in agent_ids if a != "quantum_nlp"]


def alignment_from_scores(scores: Dict[str, float]) -> float:
    try:
        return float(scores.get("semantic_alignment") or 0.0)
    except (TypeError, ValueError):
        return 0.0


VNEXT_SEMANTIC_AGENT_POOL = [
    "quantum_nlp",
    "semantic_similarity",
    "concept_linking",
    "semantic_compression",
    "memory_intelligence",
]

COORDINATOR_MANDATORY_INTEL_AGENTS = [
    "web_intelligence",
    "citation_analysis",
    "trend_detection",
    "quantum_nlp",
    "semantic_similarity",
    "knowledge_graph",
    "graph_reasoning",
    "concept_linking",
    "interdisciplinary_fusion",
    "dataset_discovery",
    "retrieval_ranking",
]

# Session cache: vNext scores step → quantum_nlp agent reuses same analysis
_SESSION: Dict[str, Any] = {"key": "", "analysis": {}}


def prime_session_analysis(topic: str, context: str) -> Dict[str, Any]:
    ctx = trim_context_for_quantum(context)
    key = f"{topic}|{ctx}"
    try:
        from config.pipeline_performance import pipeline_power_execution, pipeline_skip_qipsr_prime

        if pipeline_skip_qipsr_prime() and not pipeline_power_execution():
            from agents.quantum_nlp_impl import _fallback_quantum_score

            score = _fallback_quantum_score(topic, ctx)
            analysis = {
                "semantic_alignment": round(score, 4),
                "coherence": round(score, 4),
                "uncertainty": round(1.0 - score, 4),
                "backend": "qipsr_prime_skipped_stub",
            }
            _SESSION["key"] = key
            _SESSION["analysis"] = analysis
            return analysis
    except ImportError:
        pass
    analysis = get_quantum_analysis(topic, ctx)
    _SESSION["key"] = key
    _SESSION["analysis"] = analysis
    return analysis


def get_session_analysis(topic: str, context: str) -> Dict[str, Any]:
    ctx = trim_context_for_quantum(context)
    key = f"{topic}|{ctx}"
    if _SESSION.get("key") == key and _SESSION.get("analysis"):
        return dict(_SESSION["analysis"])
    return prime_session_analysis(topic, context)


def enrich_literature_methodologies(
    topic: str,
    refs: List[Dict[str, Any]],
    session_analysis: Optional[Dict[str, Any]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Batch methodology labeling + ontology-native grouping for ranked literature."""
    from semantic_engine.literature_methodology_qipsr import analyze_literature_methodologies

    analysis = session_analysis
    if analysis is None:
        try:
            analysis = get_session_analysis(topic, "")
        except Exception:
            analysis = None
    return analyze_literature_methodologies(
        topic, refs, session_analysis=analysis, ontology_lock=ontology_lock
    )
