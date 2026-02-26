from gemini_client import ask_gemini


# =====================================================
# EXPERIMENT PLANNER AGENT
# =====================================================

def create_plan(gap: str):
    """
    Converts approved research gaps into a rigorous experimental plan.
    """

    prompt = f"""
ROLE:
You are a professional research methodology planner.

TASK:
Create a clear, executable, publication-grade plan from the provided validated research gaps.

STRICT RULES:
- No hallucinations or fabricated resources.
- No performance claims or predicted numerical gains.
- No extra sections beyond the required output format.
- Keep language concise, formal, and reviewer-ready.

DATASET POLICY (MANDATORY):
- Include datasets only if they are publicly available on the internet.
- If public availability is uncertain from evidence, write: "Not confirmed publicly available".
- Do not invent dataset names.

RESEARCH GAPS:
====================
{gap}
====================

OUTPUT FORMAT (EXACT):

1. Research Hypothesis
- Main hypothesis: <one sentence>
- Supporting hypotheses: <max 2 bullets>

2. Problem Formulation
- Task definition:
- Inputs:
- Outputs:
- Learning objective:

3. Dataset Strategy
- Dataset type required:
- Public internet datasets (max 3):
  - <name + one-line reason> OR "Not confirmed publicly available"
- Data preprocessing steps (max 3 bullets):

4. Model Strategy
- Baseline models (exactly 2):
- Proposed approach:
- Key experimental variable:

5. Evaluation Protocol
- Primary metrics (max 2):
- Secondary metrics (max 2):
- Validation strategy:
- Statistical comparison method:

6. Ablation Study Plan
- Component ablation:
- Sensitivity analysis:
- Error-case analysis:

7. Experimental Workflow
- Step 1:
- Step 2:
- Step 3:
- Step 4:
- Step 5:
- Step 6:

8. Risk and Mitigation
- Technical risk + mitigation:
- Data risk + mitigation:
- Experimental risk + mitigation:

9. Reproducibility Plan
- Environment setup:
- Seed control:
- Version tracking:
- Reporting protocol:

10. Expected Scientific Contribution
- Contribution 1:
- Contribution 2:
"""

    generation_config = {
        "temperature": 0.08,
        "top_p": 0.75,
        "top_k": 40,
        "max_output_tokens": 1500,
    }
    return ask_gemini(prompt=prompt, generation_config=generation_config)


if __name__ == "__main__":
    gap_text = "Paste validated research gaps here"
    print(create_plan(gap_text))
