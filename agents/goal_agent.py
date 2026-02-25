from gemini_client import ask_gemini


def understand_goal(topic: str) -> str:
    """
    Convert a research topic into structured research objectives
    while minimizing hallucinations and enforcing strict formatting.
    """

    prompt = f"""
You are a STRICT research planning assistant.

Your task is to transform a given research topic into structured
research objectives WITHOUT inventing facts, datasets, results,
technologies, or achievements.

==================== RULES ====================
- Do NOT assume real-world results or statistics.
- Do NOT fabricate datasets, benchmarks, or systems.
- Do NOT claim performance improvements.
- Stay conceptual and methodological only.
- Base reasoning ONLY on the provided topic.
- If something is unclear, explicitly state assumptions.
- Prefer conservative interpretation over creativity.
================================================

Topic:
\"\"\"{topic}\"\"\"

Produce the output EXACTLY in the following format.

Research Domain:
<General academic or technical field only>

Core Problem:
<A logically inferred problem statement>

Research Objectives:
- <Objective 1>
- <Objective 2>
- <Objective 3>

Assumptions:
<Write "None" if no assumptions are required>

Expected Outcome:
<Conceptual outcome only — no metrics or claims>

Constraints:
- No numerical claims
- No citations
- No invented benchmarks
- No speculative achievements
"""

    generation_config = {
        "temperature": 0.1,      # lower = more deterministic
        "top_p": 0.7,
        "max_output_tokens": 600
    }

    response = ask_gemini(
        prompt=prompt,
        generation_config=generation_config
    )

    return response