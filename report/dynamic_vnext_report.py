from __future__ import annotations

from typing import Any, Dict

from report.research_proposal_format import build_research_proposal_markdown


def build_dynamic_vnext_report(result: Dict[str, Any]) -> str:
    """
    Build the visible scientific report.

    The dynamic synthesis view intentionally reuses the same publication-grade
    sectioned builder as the proposal artifact so that the visible output stays
    scientific and never falls back to middleware-oriented scaffolds.
    """
    return build_research_proposal_markdown(result)
