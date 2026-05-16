"""
ORION — validator authority over generators.

When governance gates reject RL/control/symbolic patterns but generated text still
contains them, validators MUST override (strip/replace), not merely append warnings.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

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
    rl_hits = [] if rl_required else _find_violations(blob, _RL_PATTERNS)
    ctrl_hits = [] if (control_required or rl_required) else _find_violations(blob, _CONTROL_PATTERNS)
    branded = _BRANDED_NOISE.findall(blob)
    mismatch = bool(rl_hits or ctrl_hits)
    return {
        "mismatch": mismatch,
        "rl_violations": rl_hits,
        "control_violations": ctrl_hits,
        "branded_module_count": len(branded),
        "validator_authority_required": mismatch or len(branded) >= 4,
    }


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
    report = detect_generator_validator_mismatch(
        original, rl_required=rl_required, control_required=control_required
    )
    if not report["validator_authority_required"]:
        return original, {**report, "enforced": False, "lines_removed": 0}

    lines_out: List[str] = []
    removed = 0
    combined_rl = _RL_PATTERNS
    combined_ctrl = _CONTROL_PATTERNS

    for line in original.splitlines():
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
    vague = any(v in pl for v in ("real-time", "edge", "scalable", "low-latency", "production"))
    concrete = sum(
        1 for c in ("latency", "throughput", "memory", "p99", "gpu", "flops", "batch size", "communication overhead")
        if c in pl
    )
    if not vague or concrete >= 3:
        return plan or ""
    return (plan or "").rstrip() + (
        "\n\n[SYSTEMS REALISM — required constraints]\n"
        "- Inference latency budget (p50/p99 ms) and hardware class must be stated.\n"
        "- Memory footprint ceiling and batch size for serving.\n"
        "- Throughput ceiling and communication overhead if distributed.\n"
        "- Compute budget (GPU-hours or FLOPs) for training and evaluation.\n"
    )
