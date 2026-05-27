import logging
import os
import re
from typing import List

from gemini_client import ask_gemini
from integrations.literature.orchestrator import retrieve_evidence_bundle
from orion_strict_mode import strict_mode_block


GENERATION_CONFIG = {
    "temperature": 0.04,
    "top_p": 0.65,
    "top_k": 32,
    "max_output_tokens": 1400,
}


def _literature_generation_config() -> dict:
    cfg = dict(GENERATION_CONFIG)
    if os.getenv("ORION_LITERATURE_STOCHASTIC", "false").strip().lower() in {"1", "true", "yes", "on"}:
        cfg["temperature"] = float(os.getenv("ORION_LITERATURE_TEMPERATURE", "0.22"))
        cfg["top_p"] = float(os.getenv("ORION_LITERATURE_TOP_P", "0.82"))
    return cfg


logger = logging.getLogger("orion.literature")


def _entry_value(entry, key: str, default: str = ""):
    if isinstance(entry, dict):
        value = entry.get(key, default)
    else:
        value = getattr(entry, key, default)
    return value if value is not None else default


def _format_authors(entry) -> str:
    authors = _entry_value(entry, "authors", []) or []
    names = []
    for author in authors:
        if isinstance(author, dict):
            name = author.get("name")
        else:
            name = getattr(author, "name", None)
        if name:
            names.append(str(name))
    return ", ".join(names) if names else "Not specified"


def _topic_keywords(topic: str):
    stopwords = {
        "the", "and", "for", "with", "from", "into", "using", "based",
        "this", "that", "study", "research", "model", "models", "analysis",
    }
    tokens = re.findall(r"[a-zA-Z]{3,}", (topic or "").lower())
    return {token for token in tokens if token not in stopwords}


def _is_relevant_entry(topic: str, title: str, summary: str) -> bool:
    keywords = _topic_keywords(topic)
    if not keywords:
        return True

    text = f"{title} {summary}".lower()
    hits = sum(1 for keyword in keywords if keyword in text)
    # Single hit is enough unless the topic yields many keywords (reduces false empty retrieval).
    required_hits = 2 if len(keywords) >= 10 else 1

    topic_lower = (topic or "").lower()
    is_air_quality_topic = (
        "air pollution" in topic_lower
        or "air quality" in topic_lower
        or ("atmospheric" in topic_lower and "prediction" in topic_lower)
    )

    if is_air_quality_topic:
        domain_anchors = ["air quality", "air pollution", "pm2.5", "pm10", "aqi", "ozone", "no2", "so2"]
        forecasting_anchors = ["forecast", "forecasting", "prediction", "time series", "spatiotemporal"]
        has_domain_anchor = any(anchor in text for anchor in domain_anchors)
        has_forecasting_anchor = any(anchor in text for anchor in forecasting_anchors)
        if not (has_domain_anchor and has_forecasting_anchor):
            return False

    return hits >= required_hits


def _extractive_literature_fallback(topic: str, entries: List[dict]) -> str:
    """Deterministic summary when the LLM is unavailable — avoids generative hallucination."""
    if not entries:
        return (
            "LITERATURE DIGEST (extractive): No paper rows were available to summarize. "
            "See log line `literature_retrieval metrics=...` for per-provider outcomes."
        )
    lines = [
        "LITERATURE DIGEST (extractive; retrieved metadata and abstracts only — no model paraphrase beyond trimming).",
        f"Topic: {topic}",
        "",
    ]
    for i, entry in enumerate(entries, 1):
        title = str(_entry_value(entry, "title", "Not specified"))
        published = str(_entry_value(entry, "published", "Not specified"))
        authors = _format_authors(entry)
        src = str(_entry_value(entry, "source", "unknown"))
        url = str(_entry_value(entry, "url", ""))
        cites = str(_entry_value(entry, "citations", ""))
        summary = str(_entry_value(entry, "summary", "Not specified"))
        if len(summary) > 1200:
            summary = summary[:1197] + "..."
        lines.append(f"Paper {i} [{src}]")
        lines.append(f"  Title: {title}")
        lines.append(f"  Authors: {authors}")
        lines.append(f"  Published: {published}")
        if cites:
            lines.append(f"  Citations (Semantic Scholar): {cites}")
        if url:
            lines.append(f"  URL: {url}")
        lines.append(f"  Text: {summary}")
        lines.append("")
    lines.append(
        "Note: For methodology claims, rely only on lines labeled Text above; "
        "where Text states metadata-only, do not assume experimental details."
    )
    return "\n".join(lines)


# =====================================================
# LITERATURE AGENT PIPELINE
# =====================================================

def literature_agent(topic: str, max_results: int = 5):

    # -----------------------------
    # 1. Production retrieval (cache + tier2 parallel + tier3 + persistence)
    # -----------------------------
    entries, lit_metrics = retrieve_evidence_bundle(topic, max_results=max_results)
    logger.info("literature_retrieval metrics=%s", lit_metrics)

    if not entries:
        return (
            "Literature retrieval produced an empty evidence bundle after all configured tiers "
            "(local cache/store, Semantic Scholar, arXiv, optional Crossref/Europe PMC/PubMed). "
            "Check logs for provider_failures; configure SEMANTIC_SCHOLAR_API_KEY, SEMANTIC_SCHOLAR_CONTACT, "
            "ORION_PUBMED_EMAIL (PubMed tier), and verify outbound HTTPS to scholarly APIs."
        )

    relevant_entries = [
        entry
        for entry in entries
        if _is_relevant_entry(
            topic,
            str(_entry_value(entry, "title", "")),
            str(_entry_value(entry, "summary", "")),
        )
    ]

    relaxed_note = ""
    if not relevant_entries and entries:
        relevant_entries = entries[: max(max_results, 4)]
        relaxed_note = (
            "\n[Retrieval note: strict keyword overlap was low; using top-ranked merged results from cache, "
            "Semantic Scholar, arXiv, and optional tier-3 bibliographic APIs—verify domain fit.]\n"
        )

    if not relevant_entries:
        return (
            "No strongly relevant literature found for this topic in current retrieval. "
            "Please refine the topic with clearer domain keywords."
        )

    selected_entries = relevant_entries[:max_results]

    # -----------------------------
    # 2. Build Grounded Context
    # -----------------------------
    context = relaxed_note

    for i, entry in enumerate(selected_entries, 1):
        title = str(_entry_value(entry, "title", "Not specified"))
        summary = str(_entry_value(entry, "summary", "Not specified"))
        published = str(_entry_value(entry, "published", "Not specified"))
        authors = _format_authors(entry)
        src = str(_entry_value(entry, "source", "unknown"))
        url = str(_entry_value(entry, "url", ""))
        cites = str(_entry_value(entry, "citations", ""))

        meta = f"    Source: {src}\n"
        if cites and cites != "0":
            meta += f"    Citations (Semantic Scholar index): {cites}\n"
        if url:
            meta += f"    URL: {url}\n"

        context += f"""
Paper {i}
{meta}    Title: {title}
Authors: {authors}
    Published: {published}

Abstract / provided text:
    {summary}

--------------------------------
"""

    # -----------------------------
    # 3. Research-Agent Prompt
    # -----------------------------
    rdq_depth = ""
    ox_binding = ""
    try:
        from config.orion_x_validator_first import orion_x_stage_binding_block

        ox_binding = orion_x_stage_binding_block(topic, compact=True)
    except ImportError:
        pass
    try:
        from config.orion_x_research_document_quality import literature_synthesis_depth_block

        rdq_depth = literature_synthesis_depth_block()
    except ImportError:
        pass
    prompt = f"""
{strict_mode_block(topic)}
{ox_binding}
{rdq_depth}

ROLE:
You are a professional literature synthesis agent operating as a scientific review board — NOT a title collector or semantic neighbor expander.

OBJECTIVE:
Produce a clear, reviewer-grade synthesis grounded strictly in the provided paper blocks (Semantic Scholar, arXiv, and/or tier-3 bibliographic sources).

STRICT RULES (anti-hallucination):
- Use ONLY sentences that can be traced to the "Abstract / provided text" block for that paper number.
- If a block says there is no abstract or metadata-only, write "Not inferable from provided text" for methodology, numbers, and datasets—do not guess from the title.
- Every row in the Paper-wise Evidence Table must reference "Paper N" (matching numbers above).
- No external facts, no fabricated statistics, no invented citations or authors.
- If a detail is missing, write "Not specified".
- Do not add sections beyond the required format below.
- Keep all analysis aligned to the research topic.
- If several retrieved papers are off-topic versus the query, state that explicitly in Evidence Confidence Notes.

RESEARCH TOPIC:
{topic}

LITERATURE DATA:
====================
{context}
====================

OUTPUT FORMAT (EXACT):

1) Paper-wise Evidence Table
For each paper (cite as Paper 1, Paper 2, ... matching LITERATURE DATA):
- Paper ID:
- Scientific Objective (operational problem; trace to abstract or "Not inferable"):
- Architecture Design Logic (pipeline, modules, fusion; trace to abstract or "Not inferable"):
- Representation Learning Strategy (trace to abstract or "Not inferable"):
- Optimization Strategy (trace to abstract or "Not inferable"):
- Benchmark Protocol (datasets, metrics, baselines; trace to abstract or "Not inferable"):
- Evaluation Methodology (splits, statistical testing; trace to abstract or "Not inferable"):
- Deployment Assumptions (edge/cloud, ops context; trace to abstract or "Not inferable"):
- Hardware Constraints (trace to abstract or "Not inferable"):
- Computational Tradeoffs (trace to abstract or "Not inferable"):
- Robustness Characteristics (trace to abstract or "Not inferable"):
- Calibration Characteristics (trace to abstract or "Not inferable"):
- Failure Modes (trace to abstract or "Not inferable"):
- Scalability Constraints (trace to abstract or "Not inferable"):
- Operational Survivability (stress, latency, sensor degradation; trace to abstract or "Not inferable"):
- Remaining Scientific Gap (trace to abstract or "Not inferable"):

2) Cross-Paper Convergence (max 3 bullets)
- ...

3) Cross-Paper Contradictions or Tensions (max 3 bullets)
- ... or "Not clearly observable from provided abstracts"

4) Unresolved Technical Gaps (exactly 3 bullets)
- ...
- ...
- ...

5) Evidence Confidence Notes
- What is strongly supported by abstracts (max 2 bullets)
- What remains uncertain (max 2 bullets)
"""

    # -----------------------------
    # 4. Gemini Call (with retry)
    # -----------------------------
    try:
        return ask_gemini(prompt=prompt, generation_config=_literature_generation_config())

    except Exception as e:
        logger.warning("Literature LLM synthesis failed; using extractive fallback: %s", e)
        return _extractive_literature_fallback(topic, selected_entries)


def fetch_and_summarize(
    topic: str,
    past_context: str = "",
    max_results: int = 5,
    *,
    include_historical_context: bool = False,
):
    """
    Compatibility wrapper used by the coordinator.
    """
    summary = literature_agent(topic, max_results=max_results)
    if include_historical_context and past_context and isinstance(past_context, str) and past_context.strip():
        return f"Historical Context:\n{past_context}\n\nLatest Literature Summary:\n{summary}"
    return summary


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":
    topic = "reinforcement learning for traffic prediction"
    result = literature_agent(topic)
    print(result)