"""
ORION X — strict domain immutability enforcement (fail-closed).

When enabled, operational ecosystem identity is mandatory: no unresolved domains,
no cross-domain literature backfill, higher ecosystem alignment thresholds,
and pipeline halt on immutability audit failure after healing.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Tuple

from config.orion_x_domain_registry import UNRESOLVED_DOMAIN

_UNRESOLVED_FAMILIES = frozenset(
    {
        UNRESOLVED_DOMAIN,
        "unresolved_domain",
        "general_intelligence",
        "general_ml",
        "general_ml_research",
        "multimodal_ai",
        "mission-defined",
        "",
    }
)


def strict_domain_enforcement_enabled() -> bool:
    """Master switch: ORION_STRICT_DOMAIN_ENFORCEMENT or ORION_X_STRICT."""
    explicit = os.getenv("ORION_STRICT_DOMAIN_ENFORCEMENT", "").strip().lower()
    if explicit in {"0", "false", "no", "off"}:
        return False
    if explicit in {"1", "true", "yes", "on"}:
        return True
    return os.getenv("ORION_X_STRICT", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def no_cross_domain_enabled() -> bool:
    if strict_domain_enforcement_enabled():
        return True
    return os.getenv("ORION_NO_CROSS_DOMAIN", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def literature_ecosystem_min_alignment() -> float:
    try:
        from config.orion_x_power_tier_engine import literature_min_alignment_power, power_tier_enabled

        if power_tier_enabled():
            return literature_min_alignment_power()
    except ImportError:
        pass
    if strict_domain_enforcement_enabled():
        return float(os.getenv("ORION_LIT_ECOSYSTEM_MIN_ALIGNMENT", "0.32"))
    return float(os.getenv("ORION_LIT_ECOSYSTEM_MIN_ALIGNMENT", "0.22"))


def literature_drop_ecosystem_mismatch() -> bool:
    if strict_domain_enforcement_enabled():
        return True
    env = os.getenv("ORION_LIT_DROP_ECOSYSTEM_MISMATCH")
    if env is None:
        return True
    return env.strip().lower() in {"1", "true", "yes", "on"}


def literature_allow_ecosystem_backfill() -> bool:
    """Strict mode never backfills borderline foreign papers."""
    if strict_domain_enforcement_enabled():
        return False
    return os.getenv("ORION_LIT_ECOSYSTEM_ALLOW_BACKFILL", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def operational_ecosystem_lock_threshold() -> float:
    if strict_domain_enforcement_enabled():
        return float(os.getenv("ORION_OPERATIONAL_ECO_LOCK_THRESHOLD", "0.38"))
    return float(os.getenv("ORION_OPERATIONAL_ECO_LOCK_THRESHOLD", "0.42"))


def require_resolved_registry(family: str) -> bool:
    return str(family or "").strip().lower() not in _UNRESOLVED_FAMILIES


def validate_domain_resolution(
    *,
    topic: str,
    registry_key: str = "",
    immutability_profile: str = "",
    routing_confidence: Optional[float] = None,
    strict_domain_lock: bool = True,
    operational_ecosystem_lock: Optional[bool] = None,
    operational_semantics_score: Optional[float] = None,
    ai_architecture_only_score: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Fail-closed domain gate before literature/clustering.
    Returns passed=False with violations when strict enforcement cannot lock a real ecosystem.
    """
    strict = strict_domain_enforcement_enabled() or bool(strict_domain_lock)
    family = str(registry_key or "").strip().lower()
    profile = str(immutability_profile or "").strip().lower()
    violations: List[str] = []

    if strict and not require_resolved_registry(family):
        violations.append("unresolved_registry_family")
    if strict and profile in {"", "general", "unresolved_domain", "multimodal_ai"}:
        violations.append("unresolved_immutability_profile")
    conf_floor = 0.35
    try:
        from config.orion_x_power_tier_engine import domain_confidence_reject_floor, power_tier_enabled

        if power_tier_enabled():
            conf_floor = domain_confidence_reject_floor()
    except ImportError:
        pass
    if strict and routing_confidence is not None and float(routing_confidence) < conf_floor:
        violations.append("routing_confidence_below_strict_floor")
    if strict and operational_ecosystem_lock is False:
        violations.append("weak_operational_ecosystem_lock")
    op_floor = operational_ecosystem_lock_threshold()
    if (
        strict
        and operational_semantics_score is not None
        and float(operational_semantics_score) < op_floor
    ):
        violations.append("operational_semantics_below_floor")
    if (
        strict
        and ai_architecture_only_score is not None
        and float(ai_architecture_only_score) >= 0.48
        and (operational_semantics_score is None or float(operational_semantics_score) < op_floor)
    ):
        violations.append("ai_architecture_routing_dominance")

    return {
        "enabled": strict_domain_enforcement_enabled(),
        "strict": strict,
        "passed": not violations,
        "violations": violations,
        "registry_key": family,
        "immutability_profile": profile,
        "topic": str(topic or "")[:200],
    }


def apply_strict_domain_halt_if_needed(result: Dict[str, Any]) -> Dict[str, Any]:
    """Mark payload halted when strict audits fail after immutability healing."""
    if not strict_domain_enforcement_enabled():
        return result
    out = dict(result)
    audit = out.get("_domain_immutability_audit") or {}
    if isinstance(audit, dict) and not audit.get("passed"):
        out["execution_gate_halted"] = True
        out.setdefault("research_pipeline_warnings", [])
        if isinstance(out["research_pipeline_warnings"], list):
            out["research_pipeline_warnings"].append(
                "strict_domain_enforcement:immutability_audit_failed"
            )
    gate = validate_domain_resolution(
        topic=str(out.get("topic") or ""),
        registry_key=str((out.get("ontology_lock") or {}).get("registry_key") or ""),
        immutability_profile=str(
            (out.get("domain_immutability_lock") or {}).get("immutability_profile")
            or (out.get("domain_intelligence") or {}).get("immutability_profile")
            or ""
        ),
        routing_confidence=float(
            (out.get("domain_intelligence") or {}).get("routing_confidence") or 0.0
        ),
    )
    if not gate.get("passed"):
        out["execution_gate_halted"] = True
        out["_strict_domain_gate"] = gate
        out.setdefault("research_pipeline_warnings", [])
        if isinstance(out["research_pipeline_warnings"], list):
            for v in gate.get("violations") or []:
                out["research_pipeline_warnings"].append(f"strict_domain_gate:{v}")
    else:
        out["_strict_domain_gate"] = gate
    return out


def effective_strict_env_summary() -> Dict[str, str]:
    """Non-secret snapshot for logs/UI."""
    return {
        "ORION_STRICT_DOMAIN_ENFORCEMENT": str(strict_domain_enforcement_enabled()).lower(),
        "ORION_NO_CROSS_DOMAIN": str(no_cross_domain_enabled()).lower(),
        "ORION_LIT_ECOSYSTEM_MIN_ALIGNMENT": str(literature_ecosystem_min_alignment()),
        "ORION_LIT_DROP_ECOSYSTEM_MISMATCH": str(literature_drop_ecosystem_mismatch()).lower(),
        "ORION_LIT_ECOSYSTEM_ALLOW_BACKFILL": str(literature_allow_ecosystem_backfill()).lower(),
        "ORION_OPERATIONAL_ECO_LOCK_THRESHOLD": str(operational_ecosystem_lock_threshold()),
    }
