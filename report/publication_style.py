from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


_FORBIDDEN_VISIBLE_TERMS = (
    "immutable execution order",
    "validator block",
    "validator-first",
    "validator",
    "governance",
    "governance scaffold",
    "runtime ledger",
    "execution ledger",
    "orchestration runtime",
    "orchestration layer",
    "enforcement language",
    "execution gate",
    "trust gate",
    "pipeline warning",
    "plan synthesis blocked",
    "blocked",
    "halted",
    "reroute",
    "suppression",
    "governance advisory",
    "rollback incompatible modules",
    "reload mission ontology",
    "execution halted before synthesis",
    "methodology_backend",
    "ontology_native_clustering",
    "pipeline_power",
    "trust_or_ontology_violation",
    "universal stabilization",
    "pre_synthesis_block",
    "semantic_alignment_low",
    "benchmark_forbidden_leak",
    "orion x",
    "orion vultimate",
    "orion structured synthesis",
)

_LINE_PREFIXES = (
    "[ORION",
    "[EXECUTION_GATE",
    "[SCIENTIFIC CONSTRAINTS]",
    "Governor failures:",
    "Critical failures:",
    "Required actions:",
)

_HEADING_REWRITES = {
    "topic and mission": "Problem Framing",
    "routing and agents": "Scientific Scope",
    "literature (ranked; recency-filtered upstream)": "Literature Synthesis",
    "benchmarks and rigor hooks": "Benchmark And Evaluation Framing",
    "semantic consistency and novelty": "Scientific Gap And Novelty Positioning",
    "explainability and failure diagnostics": "Operational And Failure Analysis",
    "integrity, hallucination checks, scientific council": "Robustness, Limitations, And Review Considerations",
    "execution profile": "Operational Constraints",
    "pipeline warnings": "Scientific Limitations",
    "governor report (primary manuscript artifact)": "Primary Scientific Narrative",
    "executive summary (model-generated)": "Executive Summary",
}


def infer_publication_profile(topic: str, ontology_lock: Optional[Dict[str, Any]] = None) -> str:
    blob = f"{topic}\n{(ontology_lock or {}).get('registry_key', '')}".lower()
    if any(k in blob for k in ("marine", "ocean", "climate", "biology", "molecular", "genomic")):
        return "nature"
    if any(k in blob for k in ("telecom", "network", "control", "signal", "sensor", "embedded", "robot")):
        return "ieee_systems"
    if any(k in blob for k in ("defense", "autonomy", "mission", "surveillance", "warfighter")):
        return "darpa"
    return "industrial_rd"


def detect_governance_leakage(text: str) -> List[str]:
    lowered = (text or "").lower()
    hits = [term for term in _FORBIDDEN_VISIBLE_TERMS if term in lowered]
    if re.search(r"\bphase[_ -]?\d+\b", lowered):
        hits.append("phase_narration")
    return list(dict.fromkeys(hits))


def sanitize_visible_governance_artifacts(audit: Dict[str, Any]) -> Dict[str, Any]:
    violations = [str(v) for v in (audit.get("violations") or [])[:12]]
    scientific_limitations = []
    for item in violations:
        cleaned = item.replace("execution_phase:", "").replace("methodology_hard_fail:", "")
        cleaned = cleaned.replace("benchmark_firewall:", "").replace("cluster_forbidden:", "")
        cleaned = cleaned.replace("_", " ").strip()
        if cleaned:
            scientific_limitations.append(cleaned[:160])
    status = "pass" if audit.get("passed", True) else "constrained"
    return {
        "status": status,
        "scientific_limitations": scientific_limitations[:8],
        "evidence_floor_ok": bool(audit.get("passed", True) and not audit.get("hard_fail_non_bypassable")),
    }


def _strip_forbidden_lines(text: str) -> str:
    kept = []
    for line in (text or "").splitlines():
        if any(line.strip().startswith(prefix) for prefix in _LINE_PREFIXES):
            continue
        lowered = line.lower()
        if any(term in lowered for term in _FORBIDDEN_VISIBLE_TERMS):
            continue
        kept.append(line)
    return "\n".join(kept)


def _rewrite_headings(text: str) -> str:
    out = text or ""
    for src, dst in _HEADING_REWRITES.items():
        out = re.sub(
            rf"(?im)^##+\s+{re.escape(src)}\s*$",
            f"## {dst}",
            out,
        )
    return out


def _profile_preface(profile: str) -> str:
    if profile == "nature":
        return (
            "This report is framed as a concise scientific manuscript emphasizing empirical evidence, "
            "operational realism, and conservative interpretation of claims."
        )
    if profile == "ieee_systems":
        return (
            "This report is framed as a systems-oriented technical document emphasizing deployment context, "
            "benchmark validity, and measurable engineering trade-offs."
        )
    if profile == "darpa":
        return (
            "This report is framed as a mission-oriented technical analysis emphasizing capability gaps, "
            "operational constraints, and testable programmatic milestones."
        )
    return (
        "This report is framed as an industrial R&D technical review emphasizing reproducibility, "
        "benchmark grounding, and deployable systems reasoning."
    )


def apply_publication_naturalization(
    text: str,
    topic: str,
    *,
    profile: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> str:
    chosen = profile or infer_publication_profile(topic, ontology_lock)
    out = _strip_forbidden_lines(text)
    out = _rewrite_headings(out)
    out = re.sub(r"(?im)^#\s+orion[^\n]*$", "# Scientific Report", out)
    out = re.sub(r"(?im)^this document is assembled from live pipeline outputs.*$", "", out)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    if not out:
        return out
    preface = _profile_preface(chosen)
    if preface.lower() not in out.lower():
        out = f"{preface}\n\n{out}"
    return out.strip()
