from gemini_client import ask_gemini
from orion_strict_mode import strict_mode_block


def understand_goal(topic: str) -> str:
    """
    Convert a research topic into structured research objectives
    while minimizing hallucinations and enforcing strict formatting.
    """

    prompt = f"""
{strict_mode_block(topic)}

ROLE:
You are a principal research strategist preparing an actionable research mission brief.

TASK:
Convert the topic into a precise research-goal dossier that supports downstream gap analysis,
novelty checks, and experiment planning.

STRICT RULES:
- No hallucinations, fabricated facts, invented datasets, fake benchmarks, or fake citations.
- No speculative performance claims.
- Use only information inferable from the topic.
- Keep content rigorous, concise, and reviewer-ready.
- Use clear research language and avoid overly complex terms.
- Output only the required sections.

TOPIC:
{topic}

OUTPUT FORMAT (EXACT):

1) Domain & Scope
- Domain:
- Sub-domain:
- Scope boundary (in-scope vs out-of-scope):

2) Core Research Problem
- Problem statement (1 sentence):
- Why this matters (1 sentence):

3) Goal Decomposition
- Primary objective (1 sentence):
- Secondary objectives (exactly 3 bullets):
    -
    -
    -

4) Research Questions (exactly 3)
- RQ1:
- RQ2:
- RQ3:

5) Constraints & Assumptions
- Constraints (max 3 bullets):
    -
    -
    -
- Assumptions:

6) Success Criteria
- Must-have evidence signals (exactly 3 bullets):
    -
    -
    -

7) Uniqueness Anchor
- Underexplored angle likely worth testing (1 sentence):
"""

    generation_config = {
        "temperature": 0.06,
        "top_p": 0.6,
        "max_output_tokens": 700
    }

    response = ask_gemini(
        prompt=prompt,
        generation_config=generation_config
    )

    return response