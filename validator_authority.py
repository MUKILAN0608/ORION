"""
ORION — validator authority over generators.

When governance gates reject RL/control/symbolic patterns but generated text still
contains them, validators MUST override (strip/replace), not merely append warnings.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from orion_strict_mode import task_invokes_canonical_forecast_math

_RL_PATTERNS = (
    r"\bppo\b",
    r"proximal policy",
    r"policy gradient",
    r"actor[- ]critic",
    r"\bdqn\b",
    r"deep q[- ]network",
    r"reinforcement learning formalization",
    r"reward (?:engineering|shaping|function|signal)",
    r"bellman",
    r"\bcmdp\b",
    r"constrained markov",
    r"policy optimization",
    r"mdp formalization",
    r"intervention policy",
    r"policy agent",
    r"sequential control policy",
    r"rl[- ]driven",
    r"rl[- ]based adaptation",
)

_RL_SOFT_ESCALATION = (
    r"adaptive policy layer",
    r"policy layer",
    r"reward shaping",
    r"state[- ]action (?:space|formalization)",
    r"action space",
    r"transition model",
    r"observation model",
    r"q[- ]network",
)

_FORECAST_PATTERNS = (
    r"predictive superiority",
    r"\bpsh\b",
    r"diebold",
    r"horizon[- ]wise",
    r"persistence superiority",
    r"\bl_mem\b",
    r"atmospheric memory",
    r"e-folding",
    r"forecast superiority",
    r"long[- ]horizon reasoning",
    r"fatigue progression forecast",
    r"temporal superiority",
)

_RETRIEVAL_LEAK_PATTERNS = (
    r"\bbm25\b",
    r"\bdpr\b",
    r"dense passage",
    r"reranker",
    r"\bmrr\b",
    r"\bndcg\b",
    r"recall@",
    r"colbert",
    r"ance\b",
)

_CONTROL_PATTERNS = (
    r"\bpomdp\b",
    r"partially observable markov",
    r"belief[- ]state",
    r"state[- ]action",
    r"optimal control formalization",
)

_BRANDED_NOISE = re.compile(
    r"\b([A-Z]{2,5}(?:Net|Former|Flow|Guard|Core|Mind|Forge|Synth|Stack|Hub|Lens|Gate|Mesh|Vault|Pulse|Axis|Nexus))\b"
)


def _strip_lines_matching(text: str, patterns: Tuple[str, ...]) -> Tuple[str, int]:
    removed = 0
    lines_out: List[str] = []
    for line in (text or "").splitlines():
        drop = any(re.search(pat, line, flags=re.IGNORECASE) for pat in patterns)
        if drop:
            removed += 1
            continue
        lines_out.append(line)
    return "\n".join(lines_out).strip(), removed


def _find_violations(text: str, patterns: Tuple[str, ...]) -> List[str]:
    found: List[str] = []
    for pat in patterns:
        if re.search(pat, text or "", flags=re.IGNORECASE):
            found.append(pat)
    return found


def detect_generator_validator_mismatch(
    text: str,
    *,
    rl_required: bool = False,
    control_required: bool = False,
) -> Dict[str, Any]:
    blob = text or ""
    rl_hits = [] if rl_required else _find_violations(blob, _RL_PATTERNS + _RL_SOFT_ESCALATION)
    ctrl_hits = [] if (control_required or rl_required) else _find_violations(blob, _CONTROL_PATTERNS)
    branded = _BRANDED_NOISE.findall(blob)
    mismatch = bool(rl_hits or ctrl_hits)
    return {
        "mismatch": mismatch,
        "rl_violations": rl_hits,
        "control_violations": ctrl_hits,
        "branded_module_count": len(branded),
        "validator_authority_required": mismatch or len(branded) >= 3,
    }


def enforce_forecast_suppression(text: str, *, forecasting_mission: bool) -> Tuple[str, Dict[str, Any]]:
    if forecasting_mission:
        return text or "", {"enforced": False, "lines_removed": 0}
    cleaned, removed = _strip_lines_matching(text or "", _FORECAST_PATTERNS)
    return cleaned, {"enforced": removed > 0, "lines_removed": removed}


def enforce_cross_domain_suppression(
    text: str,
    *,
    ontology: Dict[str, Any],
    topic: str = "",
) -> Tuple[str, Dict[str, Any]]:
    """Strip retrieval/NLP benchmark leakage from CV/edge missions."""
    if not ontology.get("forbid_retrieval_baselines"):
        return text or "", {"enforced": False, "lines_removed": 0}
    cleaned, removed = _strip_lines_matching(text or "", _RETRIEVAL_LEAK_PATTERNS)
    if removed:
        cleaned += (
            "\n\n[VALIDATOR AUTHORITY — cross-domain suppression]\n"
            f"- Removed retrieval/NLP-ranking baselines incompatible with mission: {(topic or '')[:160]}\n"
            "- Use vision-native benchmarks (e.g., detection/classification metrics, calibration, latency/FPS).\n"
        )
    return cleaned, {"enforced": removed > 0, "lines_removed": removed}


def enforce_validator_over_generator(
    text: str,
    *,
    rl_required: bool = False,
    control_required: bool = False,
    topic: str = "",
) -> Tuple[str, Dict[str, Any]]:
    """
    Strip disallowed RL/control formalism; replace with task-native guidance.
    Returns (corrected_text, enforcement_report).
    """
    original = text or ""
    corrected, _ = enforce_forecast_suppression(
        original, forecasting_mission=task_invokes_canonical_forecast_math(f"{topic}\n{original}")
    )
    report = detect_generator_validator_mismatch(
        corrected, rl_required=rl_required, control_required=control_required
    )
    if not report["validator_authority_required"]:
        return corrected, {**report, "enforced": False, "lines_removed": 0}

    lines_out: List[str] = []
    removed = 0
    combined_rl = _RL_PATTERNS + (() if rl_required else _RL_SOFT_ESCALATION)
    combined_ctrl = _CONTROL_PATTERNS

    for line in corrected.splitlines():
        drop = False
        if not rl_required:
            for pat in combined_rl:
                if re.search(pat, line, flags=re.IGNORECASE):
                    drop = True
                    break
        if not drop and not (control_required or rl_required):
            for pat in combined_ctrl:
                if re.search(pat, line, flags=re.IGNORECASE):
                    drop = True
                    break
        if drop:
            removed += 1
            continue
        if not rl_required and len(_BRANDED_NOISE.findall(line)) >= 2:
            line = _BRANDED_NOISE.sub(lambda m: m.group(1).lower().replace("-", " "), line)
        lines_out.append(line)

    corrected = "\n".join(lines_out).strip()
    if report["mismatch"]:
        corrected += (
            "\n\n[VALIDATOR AUTHORITY — generator override]\n"
            "Disallowed RL/control formalism was removed because rl_gate/control_gate did not approve it.\n"
            "- Use supervised, retrieval, heuristic optimization, or benchmark-native methods instead.\n"
            f"- Mission anchor: {(topic or '')[:200]}\n"
        )
    return corrected, {**report, "enforced": True, "lines_removed": removed}


def deployment_realism_block(plan: str) -> str:
    """Append required systems constraints template when deployment language is vague."""
    pl = (plan or "").lower()
    vague = any(
        v in pl
        for v in (
            "real-time",
            "real time",
            "edge",
            "scalable",
            "low-latency",
            "low latency",
            "production",
            "on-device",
            "embedded",
        )
    )
    concrete = sum(
        1
        for c in (
            "latency",
            "throughput",
            "memory",
            "p99",
            "p50",
            "fps",
            "gpu",
            "flops",
            "batch size",
            "communication overhead",
            "quantization",
            "model size",
            "power",
            "hardware target",
        )
        if c in pl
    )
    if not vague or concrete >= 4:
        return plan or ""
    return (plan or "").rstrip() + (
        "\n\n[SYSTEMS REALISM — required constraints]\n"
        "- Hardware target (e.g., Jetson Orin, mobile SoC, edge TPU) and inference latency budget (p50/p99 ms).\n"
        "- FPS/throughput target, memory footprint ceiling, and serving batch size.\n"
        "- Model size / quantization format (INT8/FP16) and compute budget (GPU-hours or FLOPs).\n"
        "- Communication overhead and power constraints if distributed or battery-powered.\n"
    )
