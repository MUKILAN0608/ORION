from gemini_client import ask_gemini


def understand_goal(topic: str) -> str:
    """
    Convert a research topic into structured research objectives
    while minimizing hallucinations and enforcing strict formatting.
    """

    prompt = f"""
ROLE:
You are a professional research planning assistant.

TASK:
Transform the topic into a clear, conservative research objective brief.

STRICT RULES:
- No hallucinations, no fabricated facts, no invented datasets, no fake benchmarks.
- No performance claims or speculative outcomes.
- Use only information inferable from the topic text.
- Keep wording formal, concise, and unambiguous.
- Output only the required sections; do not add extra sections.

TOPIC:
{topic}

OUTPUT FORMAT (EXACT):

Research Domain:
<one line>

Core Problem:
<one to two lines>

Research Objectives (exactly 3 bullets):
- <objective 1>
- <objective 2>
- <objective 3>

Assumptions:
<"None" or short statement>

Expected Outcome:
<conceptual only, one to two lines>
"""

    generation_config = {
        "temperature": 0.05,
        "top_p": 0.6,
        "max_output_tokens": 420
    }

    response = ask_gemini(
        prompt=prompt,
        generation_config=generation_config
    )

    return response