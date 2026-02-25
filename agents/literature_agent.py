import requests
import feedparser
import google.generativeai as genai


# =====================================================
# GEMINI CONFIGURATION (BEST FOR LITERATURE AGENTS)
# =====================================================


MODEL_NAME = "gemini-3-flash-preview"   # best speed + reasoning balance

generation_config = {
    "temperature": 0.15,        # LOW = minimal hallucination
    "top_p": 0.8,
    "top_k": 40,
    "max_output_tokens": 1800,
}

safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]

model = genai.GenerativeModel(
    MODEL_NAME,
    generation_config=generation_config,
    safety_settings=safety_settings
)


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
You are a scientific literature analysis agent.

OBJECTIVE:
Analyze ONLY the provided abstracts and produce a grounded
literature review suitable for academic research planning.

CRITICAL RULES:
- Do NOT introduce external knowledge.
- Do NOT fabricate datasets, results, or performance numbers.
- If information is missing → write "Not specified".
- Prefer conservative interpretation over speculation.
- Derive insights ONLY from given text.

Research Topic:
{topic}

Literature Data:
====================
{context}
====================

OUTPUT FORMAT (STRICT):

1. Paper-wise Analysis
Paper 1:
- Methodology:
- Key Contribution:
- Limitation:

(repeat for all papers)

2. Common Research Directions
- ...

3. Shared Technical Limitations
- ...

4. Identified Research Gap
(derived ONLY from limitations)

5. Future Research Opportunities
(conceptual and realistic)
"""

    # -----------------------------
    # 4. Gemini Call (with retry)
    # -----------------------------
    try:
        response = model.generate_content(prompt)
        return response.text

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