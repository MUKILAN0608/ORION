from typing import Any, Dict, List, Optional

from gemini_client import ask_gemini
from orion_evidence_ledger import (
    build_gap_dossier_from_evidence,
    build_novelty_from_evidence,
)
from orion_strict_mode import strict_mode_block


def _quantum_methodology_prefix(
    topic: str,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    session_analysis: Optional[Dict[str, Any]] = None,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_summary: str = "",
) -> str:
    try:
        from semantic_engine.literature_methodology_qipsr import (
            build_gap_novelty_qipsr_context,
            methodology_qipsr_enabled,
        )

        if not methodology_qipsr_enabled():
            return ""
        return (
            build_gap_novelty_qipsr_context(
                topic,
                ranked_refs or [],
                session_analysis=session_analysis,
                methodology_bundle=methodology_bundle,
                literature_summary=literature_summary,
            )
            + "\n\n"
        )
    except Exception:
        return ""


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
{strict_mode_block()}

ROLE:
You are a Research Novelty Evaluation Agent similar to an academic reviewer.

OBJECTIVE:
Evaluate novelty, uniqueness, and publication value of the identified gaps,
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

8. Uniqueness Opportunities (exactly 3 bullets)
- <distinct angle 1>
- <distinct angle 2>
- <distinct angle 3>
"""

    generation_config = {
        "temperature": 0.2,
        "top_p": 0.8,
        "top_k": 40,
        "max_output_tokens": 1400,
    }
    return ask_gemini(prompt=prompt, generation_config=generation_config)


def evaluate_novelty_quantum(
    summary: str,
    gaps: str,
    topic: str = "",
    *,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    session_analysis: Optional[Dict[str, Any]] = None,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_summary: str = "",
    evidence_ledger: Optional[Dict[str, Any]] = None,
) -> str:
    if evidence_ledger:
        return build_novelty_from_evidence(topic or summary, evidence_ledger)
    prefix = _quantum_methodology_prefix(
        topic, ranked_refs, session_analysis, methodology_bundle, literature_summary
    )
    enhanced = f"{prefix}Use the quantum methodology clusters above to judge novelty relative to saturated vs underrepresented approaches.\n\n{summary}"
    return evaluate_novelty(enhanced, gaps)


def find_gap(summary: str, topic: str = ""):
    """
    Extract a rigorous evidence-backed gap dossier from the literature summary.
    """
    ox_gap = ""
    try:
        from config.orion_x_validator_first import orion_x_stage_binding_block

        ox_gap = orion_x_stage_binding_block(topic, compact=True)
    except ImportError:
        pass
    if not ox_gap:
        try:
            from config.orion_x_orchestration import orion_x_gap_governance_block

            ox_gap = orion_x_gap_governance_block()
        except ImportError:
            ox_gap = ""
    prompt = f"""
{strict_mode_block()}
{ox_gap}

ROLE:
You are a professional research-gap identification agent.

TASK:
Extract actionable research gaps strictly from the literature summary and map each gap
to explicit evidence and likely resolution direction.

STRICT RULES:
- No hallucinations, no fabricated datasets, no invented evidence.
- Use only statements grounded in the provided summary.
- Keep wording precise, formal, and concise.
- Return exactly 3 gaps.
- Use clear research language and avoid overly complex terms.
- Do not introduce unrelated domains or methods (for example graph anomaly detection, Mul-GAD, DEQ, or differentiable Gauss Elimination) unless they are explicitly present in the provided summary.
- Do not add sections beyond the requested template.

LITERATURE SUMMARY:
====================
{summary}
====================

OUTPUT FORMAT (EXACT):

1) Gap Dossier

Gap 1:
- Statement:
- Evidence from summary:
- Why unresolved:
- Candidate solution direction:

Gap 2:
- Statement:
- Evidence from summary:
- Why unresolved:
- Candidate solution direction:

Gap 3:
- Statement:
- Evidence from summary:
- Why unresolved:
- Candidate solution direction:

2) Priority Ranking
- Highest-priority gap:
- Rationale (1 sentence):

3) Gap-to-Solution Trace (exactly 3 bullets)
- <Gap 1 -> approach direction>
- <Gap 2 -> approach direction>
- <Gap 3 -> approach direction>
"""

    generation_config = {
        "temperature": 0.05,
        "top_p": 0.7,
        "top_k": 40,
        "max_output_tokens": 950,
    }
    return ask_gemini(prompt=prompt, generation_config=generation_config)


def find_gap_quantum(
    summary: str,
    topic: str = "",
    *,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    session_analysis: Optional[Dict[str, Any]] = None,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_summary: str = "",
    evidence_ledger: Optional[Dict[str, Any]] = None,
) -> str:
    if evidence_ledger:
        return build_gap_dossier_from_evidence(topic or summary, evidence_ledger)
    prefix = _quantum_methodology_prefix(
        topic, ranked_refs, session_analysis, methodology_bundle, literature_summary
    )
    enhanced = (
        f"{prefix}"
        "Ground every gap in the methodology groups and underrepresented clusters above. "
        "Do not invent methods absent from the summary or cluster analysis.\n\n"
        f"{summary}"
    )
    return find_gap(enhanced, topic=topic)


# =====================================================
# EXAMPLE RUN
# =====================================================

if __name__ == "__main__":
    summary = "Paste literature summary here"
    gaps = "Paste identified gaps here"

    result = evaluate_novelty(summary, gaps)
    print(result)