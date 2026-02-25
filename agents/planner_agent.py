from gemini_client import ask_gemini


# =====================================================
# GEMINI CONFIG — RESEARCH PLANNING MODE
# =====================================================



# =====================================================
# EXPERIMENT PLANNER AGENT
# =====================================================

def create_plan(gap: str):
    """
    Converts an approved research gap into a
    rigorous experimental research plan.
    """

    prompt = f"""
ROLE:
You are a senior research scientist designing experiments
after a research gap has already been validated.

IMPORTANT:
- The research gap is assumed valid.
- DO NOT evaluate novelty.
- DO NOT redefine the problem.
- Focus ONLY on execution planning.

RESEARCH GAP:
====================
{gap}
====================

OBJECTIVE:
Produce a realistic, publication-quality experimental plan.

RULES:
- No fabricated datasets or benchmarks.
- No accuracy or performance predictions.
- Prefer reproducible and feasible designs.
- Use academically accepted methodology.

OUTPUT FORMAT (STRICT):

--------------------------------------------------
1. Research Hypothesis
--------------------------------------------------
- Main hypothesis
- Supporting hypotheses

--------------------------------------------------
2. Problem Formulation
--------------------------------------------------
- Task definition
- Inputs
- Outputs
- Learning objective

--------------------------------------------------
3. Dataset Strategy
--------------------------------------------------
- Dataset type required
- Possible public datasets
- Data preprocessing steps

--------------------------------------------------
4. Model Strategy
--------------------------------------------------
- Minimum two baseline models
- Proposed approach
- Key experimental variable

--------------------------------------------------
5. Evaluation Protocol
--------------------------------------------------
Metrics:
- Primary metrics
- Secondary metrics

Validation:
- Data split strategy
- Statistical comparison approach

--------------------------------------------------
6. Ablation Study Plan
--------------------------------------------------
- Component ablation
- Sensitivity analysis
- Error case analysis

--------------------------------------------------
7. Experimental Workflow
--------------------------------------------------
Step 1: Data collection
Step 2: Baseline implementation
Step 3: Proposed method design
Step 4: Training
Step 5: Evaluation
Step 6: Result analysis

--------------------------------------------------
8. Risk & Mitigation
--------------------------------------------------
- Technical risks
- Data risks
- Experimental risks
- Mitigation plans

--------------------------------------------------
9. Reproducibility Plan
--------------------------------------------------
- Environment setup
- Random seed control
- Version tracking
- Reporting protocol

--------------------------------------------------
10. Expected Scientific Contribution
--------------------------------------------------
(Conceptual contributions only) 

Design experiments that would satisfy a top-tier conference reviewer.
"""

    generation_config = {
        "temperature": 0.25,
        "top_p": 0.9,
        "top_k": 40,
        "max_output_tokens": 2000,
    }
    return ask_gemini(prompt=prompt, generation_config=generation_config)


# =====================================================
# Example
# =====================================================

if __name__ == "__main__":
    gap_text = "Paste validated research gap here"
    print(create_plan(gap_text))