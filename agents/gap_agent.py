from gemini_client import ask_gemini


# =====================================================
# GEMINI CONFIG — RESEARCH EVALUATION MODE
# =====================================================



# =====================================================
# NOVELTY SCORING AGENT
# =====================================================

def evaluate_novelty(summary: str, gaps: str):
    """
    Evaluates research novelty and publishability potential.
    """

    prompt = f"""
ROLE:
You are a Research Novelty Evaluation Agent similar to an academic reviewer.

OBJECTIVE:
Evaluate how novel and impactful the identified research gaps are,
STRICTLY based on the provided literature analysis.

CRITICAL RULES:
- Do NOT introduce external knowledge.
- Do NOT claim real-world performance improvements.
- Judge novelty RELATIVELY based on described limitations.
- Use conservative academic reasoning.
- If uncertainty exists, state it explicitly.

INPUT LITERATURE SUMMARY:
========================
{summary}
========================

IDENTIFIED RESEARCH GAPS:
========================
{gaps}
========================

TASK:
Evaluate novelty and feasibility.

OUTPUT FORMAT (STRICT):

1. Novelty Assessment
- Novelty Level: (Low / Moderate / High / Very High)
- Innovation Type:
  (Incremental / Methodological / Cross-domain / Paradigm-shifting)

2. Why This Is Novel
- <reason derived from limitations>
- <reason>

3. Research Impact Potential
- Academic Impact: (Low / Medium / High)
- Practical Impact: (Low / Medium / High)

4. Feasibility Analysis
- Technical Difficulty: (Low / Medium / High)
- Data Availability Risk: (Low / Medium / High)
- Implementation Complexity: (Low / Medium / High)

5. Publishability Estimate
- Workshop / Conference / Journal Potential
- Required Validation Level

6. Risk Factors
- <risk>
- <risk>

7. Recommended Research Positioning
(How the research should be framed academically)
"""

    generation_config = {
        "temperature": 0.2,
        "top_p": 0.8,
        "top_k": 40,
        "max_output_tokens": 1400,
    }
    return ask_gemini(prompt=prompt, generation_config=generation_config)


def find_gap(summary: str):
    """
    Extract a concise research gap from the literature summary.
    """
    prompt = f"""
ROLE:
You are a professional research-gap identification agent.

TASK:
Extract clear and actionable research gaps strictly from the literature summary.

STRICT RULES:
- No hallucinations, no fabricated datasets, no invented evidence.
- Use only statements grounded in the provided summary.
- Keep wording precise, formal, and concise.
- Return exactly 2 or 3 gaps (not more).
- Do not add sections beyond the requested template.

LITERATURE SUMMARY:
====================
{summary}
====================

OUTPUT FORMAT (EXACT):

Gap 1:
- Statement: <one sentence>
- Evidence from summary: <one sentence>
- Why unresolved: <one sentence>

Gap 2:
- Statement: <one sentence>
- Evidence from summary: <one sentence>
- Why unresolved: <one sentence>

[Optional only if strongly supported]
Gap 3:
- Statement: <one sentence>
- Evidence from summary: <one sentence>
- Why unresolved: <one sentence>
"""

    generation_config = {
        "temperature": 0.05,
        "top_p": 0.7,
        "top_k": 40,
        "max_output_tokens": 700,
    }
    return ask_gemini(prompt=prompt, generation_config=generation_config)


# =====================================================
# EXAMPLE RUN
# =====================================================

if __name__ == "__main__":
    summary = "Paste literature summary here"
    gaps = "Paste identified gaps here"

    result = evaluate_novelty(summary, gaps)
    print(result)