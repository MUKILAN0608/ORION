from gemini_client import ask_gemini
from orion_strict_mode import strict_mode_block


def reflect(results: dict):
    """
    Research Reflection Agent

    Interprets experimental evaluation results using
    conservative academic reasoning.
    """

    prompt = f"""
{strict_mode_block()}

ROLE:
You are a professional academic reviewer.

TASK:
Interpret the provided results with strict factual discipline.

STRICT RULES:
- Use only the given results.
- No hallucinations, no invented experiments, no speculative claims.
- Keep output concise and professional.
- Do not add extra sections.

EXPERIMENT RESULTS:
====================
{results}
====================

OUTPUT FORMAT (EXACT):

1. Result Interpretation
- What is directly supported by the results:
- What cannot be concluded from current evidence:

2. Confidence Score (0–1)
- Confidence level:
- Justification:

3. Key Limitations (exactly 3 bullets)
- Methodological limitation:
- Evaluation limitation:
- Data-related limitation:

4. Feasibility Assessment
- Technical feasibility: (Low / Medium / High)
- Scalability feasibility: (Low / Medium / High)
- Real-world applicability: (Low / Medium / High)

5. Recommended Next Steps (max 3 bullets)
- ...
"""

    generation_config = {
        "temperature": 0.05,
        "top_p": 0.7,
        "top_k": 40,
        "max_output_tokens": 700,
    }
    return ask_gemini(prompt=prompt, generation_config=generation_config)