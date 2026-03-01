import requests
import feedparser
import re
from gemini_client import ask_gemini
from orion_strict_mode import strict_mode_block


GENERATION_CONFIG = {
    "temperature": 0.08,
    "top_p": 0.7,
    "top_k": 40,
    "max_output_tokens": 1300,
}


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
    required_hits = 2 if len(keywords) >= 3 else 1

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


# =====================================================
# LITERATURE AGENT PIPELINE
# =====================================================

def literature_agent(topic: str, max_results: int = 5):

    # -----------------------------
    # 1. Fetch arXiv Papers
    # -----------------------------
    url = (
        "http://export.arxiv.org/api/query?"
        f"search_query=all:{topic}&start=0&max_results={max_results}"
    )

    response = requests.get(url, timeout=20)
    feed = feedparser.parse(response.text)

    if not feed.entries:
        return "No literature found."

    relevant_entries = [
        entry for entry in feed.entries
        if _is_relevant_entry(
            topic,
            str(_entry_value(entry, "title", "")),
            str(_entry_value(entry, "summary", "")),
        )
    ]

    if not relevant_entries:
        return (
            "No strongly relevant literature found for this topic in current retrieval. "
            "Please refine the topic with clearer domain keywords."
        )

    selected_entries = relevant_entries[:max_results]

    # -----------------------------
    # 2. Build Grounded Context
    # -----------------------------
    context = ""

    for i, entry in enumerate(selected_entries, 1):
        title = str(_entry_value(entry, "title", "Not specified"))
        summary = str(_entry_value(entry, "summary", "Not specified"))
        published = str(_entry_value(entry, "published", "Not specified"))
        authors = _format_authors(entry)

        context += f"""
Paper {i}
    Title: {title}
Authors: {authors}
    Published: {published}

Abstract:
    {summary}

--------------------------------
"""

    # -----------------------------
    # 3. Research-Agent Prompt
    # -----------------------------
    prompt = f"""
{strict_mode_block(topic)}

ROLE:
You are a professional literature synthesis agent.

OBJECTIVE:
Produce a clear, non-hallucinated, reviewer-grade synthesis based only on the provided abstracts.

STRICT RULES:
- Use only the supplied literature data.
- No external facts, no fabricated numbers, no invented methods.
- If a detail is missing, write "Not specified".
- Keep each section concise, clear, and professional.
- Use simple research language; avoid overly complex terms.
- Do not add extra sections beyond the required format.
- Keep all analysis tightly aligned to the topic domain.
- If the topic is air pollution / air quality forecasting, do not center the summary around frameworks that are not standard for AI-based air-quality forecasting unless multiple papers in the provided set explicitly support them.

RESEARCH TOPIC:
{topic}

LITERATURE DATA:
====================
{context}
====================

OUTPUT FORMAT (EXACT):

1) Paper-wise Evidence Table
For each paper:
- Methodology:
- Core contribution:
- Reported limitation:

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
        return ask_gemini(prompt=prompt, generation_config=GENERATION_CONFIG)

    except Exception as e:
        return f"Literature Agent Error: {e}"


def fetch_and_summarize(topic: str, past_context: str = "", max_results: int = 5):
    """
    Compatibility wrapper used by the coordinator.
    """
    summary = literature_agent(topic, max_results=max_results)
    if past_context and isinstance(past_context, str) and past_context.strip():
        return f"Historical Context:\n{past_context}\n\nLatest Literature Summary:\n{summary}"
    return summary


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":
    topic = "reinforcement learning for traffic prediction"
    result = literature_agent(topic)
    print(result)