import requests
import feedparser
from gemini_client import ask_gemini


GENERATION_CONFIG = {
    "temperature": 0.08,
    "top_p": 0.7,
    "top_k": 40,
    "max_output_tokens": 1300,
}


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

    # -----------------------------
    # 2. Build Grounded Context
    # -----------------------------
    context = ""

    for i, entry in enumerate(feed.entries, 1):
        authors = ", ".join(a.name for a in entry.authors)

        context += f"""
Paper {i}
Title: {entry.title}
Authors: {authors}
Published: {entry.published}

Abstract:
{entry.summary}

--------------------------------
"""

    # -----------------------------
    # 3. Research-Agent Prompt
    # -----------------------------
    prompt = f"""
ROLE:
You are a professional literature synthesis agent.

OBJECTIVE:
Produce a clear, non-hallucinated, concise review based only on the provided abstracts.

STRICT RULES:
- Use only the supplied literature data.
- No external facts, no fabricated numbers, no invented methods.
- If a detail is missing, write "Not specified".
- Keep each section concise and professional.
- Do not add extra sections beyond the required format.

RESEARCH TOPIC:
{topic}

LITERATURE DATA:
====================
{context}
====================

OUTPUT FORMAT (EXACT):

1) Paper-wise Analysis
For each paper:
- Methodology: <one line>
- Key Contribution: <one line>
- Limitation: <one line>

2) Common Research Directions (max 3 bullets)
- ...

3) Shared Technical Limitations (max 3 bullets)
- ...

4) Evidence-based Gap Signals (exactly 2 bullets)
- ...
- ...

5) Immediate Research Opportunities (exactly 2 bullets)
- ...
- ...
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