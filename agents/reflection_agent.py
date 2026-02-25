from gemini_client import ask_gemini


def reflect(results: dict):
    """
    Research Reflection Agent

    Interprets experimental evaluation results using
    conservative academic reasoning.
    """

    prompt = f"""
ROLE:
You are an academic research reviewer analyzing experimental results.

OBJECTIVE:
Provide a critical and realistic interpretation of the results.

IMPORTANT RULES:
- Base reasoning ONLY on the provided metrics.
- Do NOT invent datasets, experiments, or outcomes.
- Do NOT exaggerate performance.
- If uncertainty exists, state it explicitly.
- Use conservative academic judgement.

EXPERIMENT RESULTS:
====================
{results}
====================

TASK:
Evaluate the research outcome.

OUTPUT FORMAT (STRICT):

1. Result Interpretation
- What the metrics indicate
- Overall performance assessment

2. Confidence Score (0–1)
- Confidence_Level:
- Justification:

3. Identified Limitations
- Methodological limitations
- Evaluation limitations
- Data-related risks

4. Feasibility Assessment
- Technical feasibility: (Low / Medium / High)
- Scalability feasibility:
- Real-world applicability:

5. Recommended Next Steps
- Immediate improvements
- Additional experiments needed
- Validation requirements

CONSTRAINTS:
- No performance predictions.
- No speculative claims.
- No invented benchmarks.
"""

    return ask_gemini(prompt)