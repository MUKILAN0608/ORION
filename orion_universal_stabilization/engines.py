"""
Named stabilization engines — delegate to existing ORION governance where possible.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from orion_universal_stabilization.config import StabilizationConfig
from orion_universal_stabilization.priority import FINAL_PRIORITY_ORDER, ROUTING_PRIORITY_ORDER

_FORBIDDEN_ONTOLOGY = frozenset({"general_ml", "generic_ai", "general_ai", "smart systems", ""})

_HUMAN_COLLAPSE_TERMS = re.compile(
    r"\b(smart\s+infrastructure|enterprise\s+analytics|productivity\s+ai|"
    r"general\s+monitoring|iot\s+platform|smart\s+city)\b",
    re.I,
)
_PHYSICS_COLLAPSE_TERMS = re.compile(
    r"\b(smart\s+city|generic\s+geoai|urban\s+analytics\s+platform|"
    r"broad\s+environmental\s+ai|climate\s+superclass)\b",
    re.I,
)
_BUZZWORD_NOVELTY = re.compile(
    r"\b(multimodal\s+fusion\s+stack|real[- ]time\s+ai\s+orchestration|"
    r"next[- ]gen\s+architecture|revolutionary\s+framework)\b",
    re.I,
)
_FORECAST_LEAK = re.compile(
    r"\b(horizon\s+superiority|seasonal\s+naive|diebold[- ]mariano|persistence\s+baseline)\b",
    re.I,
)
_RL_LEAK = re.compile(
    r"\b(ppo\b|proximal\s+policy|multi[- ]agent\s+rl|replay\s+buffer|policy\s+gradient)\b",
    re.I,
)


def _cfg(cfg: Optional[StabilizationConfig]) -> StabilizationConfig:
    return cfg or StabilizationConfig.from_env()


def hard_ontology_lock_engine(
    ontology_lock: Dict[str, Any],
    *,
    topic: str = "",
    plan: str = "",
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    """Immutable mission ontology before synthesis — block superclass collapse."""
    cfg = _cfg(cfg)
    violations: List[str] = []
    reg = str(ontology_lock.get("registry_key", ""))
    if reg in _FORBIDDEN_ONTOLOGY:
        violations.append("ontology_superclass_collapse")

    precision = float(ontology_lock.get("ontology_precision", ontology_lock.get("ontology_precision_score", 0)))
    drift = float(ontology_lock.get("ontology_drift_probability", 0))
    try:
        from orion_saas_governance.universal_core import universal_ontology_governance_engine

        gov = universal_ontology_governance_engine(
            ontology_lock, topic=topic, plan=plan
        )
        precision = max(precision, float(gov.get("ontology_precision_score", gov.get("ontology_precision", 0))))
        drift = max(drift, float(gov.get("ontology_drift_probability", 0)))
        violations.extend(gov.get("violations") or [])
    except ImportError:
        pass

    lock_confidence = round(min(1.0, precision * (1.0 - min(drift, 0.5))), 4)
    passed = (
        reg not in _FORBIDDEN_ONTOLOGY
        and not violations
        and lock_confidence >= cfg.ontology_lock_confidence_target * 0.95
        and drift <= cfg.ontology_drift_max * 1.5
    )
    return {
        "passed": passed,
        "ontology_lock_confidence": lock_confidence,
        "ontology_drift": round(drift, 4),
        "registry_key": reg,
        "immutable": bool(ontology_lock.get("immutable", ontology_lock.get("locked"))),
        "violations": violations,
        "forbidden": ["ontology_broadening", "ontology_reassignment", "semantic_override"],
        "engine": "hard_ontology_lock_engine",
    }


def _topic_from_lock(ontology_lock: Dict[str, Any]) -> str:
    return str(ontology_lock.get("topic_excerpt") or ontology_lock.get("topic") or "").strip()


def embedding_quarantine_firewall(
    memory_context: str,
    ontology_lock: Dict[str, Any],
    *,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    """Embedding similarity is last — quarantine cross-domain memory contamination."""
    cfg = _cfg(cfg)
    sanitized = memory_context or ""
    contamination = 0.0
    violations: List[str] = []

    try:
        from vstrict_lite import purge_cross_domain_memory

        sanitized = purge_cross_domain_memory(sanitized, ontology_lock)
    except ImportError:
        pass

    try:
        from precision_stabilization import semantic_coherence_enforcer

        sc = (ontology_lock.get("semantic_collapse") or {}) if isinstance(ontology_lock.get("semantic_collapse"), dict) else {}
        drift = semantic_coherence_enforcer(
            _topic_from_lock(ontology_lock),
            ontology_lock,
            sc or {"collapsed_ontology": ontology_lock.get("registry_key", "")},
            context_excerpt=sanitized[:4000],
        )
        if drift.get("ontology_switch_detected"):
            contamination = max(contamination, 0.4)
            violations.append("embedding_driven_ontology_switch")
        if drift.get("retrieval_leak_detected"):
            contamination = max(contamination, 0.35)
            violations.append("semantic_neighbor_expansion")
    except ImportError:
        pass

    reg = str(ontology_lock.get("registry_key", ""))
    for foreign in ("general_ml", "generic_ai", "smart_grid", "healthcare_ai"):
        if foreign != reg and foreign in (sanitized or "").lower():
            contamination = max(contamination, 0.25)

    passed = contamination <= cfg.embedding_contamination_max and not violations
    return {
        "passed": passed,
        "embedding_contamination": round(contamination, 4),
        "routing_purity": round(1.0 - contamination, 4),
        "sanitized_memory": sanitized,
        "violations": violations,
        "priority_order": ROUTING_PRIORITY_ORDER,
        "forbidden": [
            "embedding_first_routing",
            "semantic_neighbor_only_expansion",
            "unrestricted_interdisciplinary_traversal",
        ],
        "engine": "embedding_quarantine_firewall",
    }


def benchmark_lineage_firewall_engine(
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    memory_context: str = "",
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    combined = f"{text}\n{memory_context}".strip() if memory_context else text
    try:
        from orion_saas_governance.benchmark_firewall import benchmark_lineage_firewall

        out = benchmark_lineage_firewall(
            combined,
            ontology_lock,
            ranked_refs=ranked_refs,
        )
    except ImportError:
        out = {"passed": True, "benchmark_contamination_probability": 0, "benchmark_lineage_confidence": 0.9}

    cont = float(out.get("benchmark_contamination_probability", 0))
    conf = float(out.get("benchmark_lineage_confidence", 0))
    passed = (
        cont <= cfg.benchmark_contamination_max
        and conf >= cfg.benchmark_lineage_confidence_target * 0.9
        and bool(out.get("passed", True))
    )
    return {**out, "passed": passed, "engine": "benchmark_lineage_firewall"}


def forecast_template_quarantine(
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    stage: str = "plan",
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    mission = ontology_lock.get("mission_ontology") or {}
    forecasting = bool(
        mission.get("forecasting")
        or mission.get("forecasting_mission")
        or ontology_lock.get("forecasting_mission")
        or "forecast" in str(ontology_lock.get("registry_key", ""))
    )
    prob = 0.0
    violations: List[str] = []
    if not forecasting and _FORECAST_LEAK.search(text or ""):
        prob = 0.55
        violations.append("forecast_template_contamination")
    try:
        from orion_saas_governance.template_firewall import template_memory_firewall

        tmpl = template_memory_firewall(text, ontology_lock, stage=stage)
        prob = max(prob, float(tmpl.get("template_contamination_probability", 0)))
    except ImportError:
        pass
    passed = prob <= cfg.forecast_contamination_max
    return {
        "passed": passed,
        "forecast_contamination": round(prob, 4),
        "violations": violations,
        "sanitized_text": text,
        "engine": "forecast_template_quarantine",
    }


def rl_governance_firewall(
    topic: str,
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    rl_gate: Optional[Dict[str, Any]] = None,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    rl_allowed = bool((rl_gate or {}).get("rl_required") or ontology_lock.get("rl_allowed"))
    prob = 0.0
    violations: List[str] = []
    if not rl_allowed and _RL_LEAK.search(text or ""):
        prob = 0.6
        violations.append("rl_contamination_via_semantic_similarity")
    try:
        from agents.scientific_intelligence import detect_rl_necessity

        det = detect_rl_necessity(topic, "", "")
        if not det.get("rl_required") and _RL_LEAK.search(text or ""):
            prob = max(prob, 0.5)
    except ImportError:
        pass
    passed = prob <= cfg.rl_contamination_max
    return {
        "passed": passed,
        "rl_contamination": round(prob, 4),
        "rl_allowed": rl_allowed,
        "violations": violations,
        "engine": "rl_governance_firewall",
    }


def ontology_native_literature_engine(
    topic: str,
    refs: List[Dict[str, Any]],
    ontology_lock: Dict[str, Any],
    *,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    try:
        from orion_saas_governance.literature_native import (
            ontology_native_literature_engine as _lit,
        )

        out = _lit(topic, refs, ontology_lock)
    except ImportError:
        out = {"passed": True, "literature_purity_score": 0.9, "ranked_refs": refs}
    purity = float(out.get("literature_purity_score", 0))
    venue = float(out.get("venue_quality_score", purity))
    passed = purity >= cfg.literature_purity_target * 0.9 and venue >= cfg.venue_quality_target * 0.85
    return {**out, "passed": passed, "engine": "ontology_native_literature_engine"}


def two_stage_domain_router(
    topic: str,
    routed_agents: List[str],
    ontology_lock: Dict[str, Any],
    *,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    """
    Stage 1: hard ontology stabilization (lock + benchmark/modality validation).
    Stage 2: constrained semantic expansion (ontology-compatible agents only).
    """
    cfg = _cfg(cfg)
    stage1 = hard_ontology_lock_engine(ontology_lock, topic=topic, cfg=cfg)
    violations = list(stage1.get("violations") or [])
    agents = list(routed_agents or [])

    reg = str(ontology_lock.get("registry_key", ""))
    if reg in _FORBIDDEN_ONTOLOGY:
        agents = [a for a in agents if "general" not in a.lower()]

    stage2_agents = agents
    purity = 0.5
    cross = 0.5
    try:
        from orion_saas_governance.domain_router import ontology_pure_router

        route = ontology_pure_router(topic, agents, ontology_lock)
        stage2_agents = route.get("routed_agents", agents)
        purity = float(route.get("routing_purity_score", 0.5))
        cross = float(route.get("cross_domain_activation_probability", 0.5))
    except ImportError:
        pass

    semantic_overexpansion = max(0.0, cross - 0.02)
    passed = (
        stage1.get("passed", False)
        and purity >= cfg.routing_purity_target * 0.9
        and semantic_overexpansion <= 0.01
    )
    return {
        "passed": passed,
        "stage1_ontology_lock": stage1,
        "stage2_routed_agents": stage2_agents,
        "routing_purity": round(purity, 4),
        "semantic_overexpansion": round(semantic_overexpansion, 4),
        "ontology_stability": float(stage1.get("ontology_lock_confidence", 0)),
        "violations": violations,
        "engine": "two_stage_domain_router",
    }


def modality_isolation_engine(
    text: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Optional[Dict[str, Any]] = None,
    *,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    reg = str(ontology_lock.get("registry_key", ""))
    collapsed = str((semantic_collapse or {}).get("collapsed_ontology", ""))
    blob = f"{text} {collapsed}"[:6000]
    violations: List[str] = []
    pairs = [
        ("medical_imaging", "industrial_imaging"),
        ("forecasting", "anomaly_detection"),
        ("robotics", "smart_infrastructure"),
    ]
    for a, b in pairs:
        if a in reg and re.search(rf"\b{b}\b", blob, re.I):
            violations.append(f"modality_crossover:{a}->{b}")
        if b in reg and re.search(rf"\b{a}\b", blob, re.I):
            violations.append(f"modality_crossover:{b}->{a}")

    purity = 1.0 - min(0.5, 0.12 * len(violations))
    passed = purity >= cfg.modality_purity_target * 0.9
    return {
        "passed": passed,
        "modality_purity": round(purity, 4),
        "registry_key": reg,
        "violations": violations,
        "engine": "modality_isolation_engine",
    }


def human_domain_stabilizer(
    topic: str,
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    reg = str(ontology_lock.get("registry_key", ""))
    blob = f"{topic} {text}"[:8000]
    human_keys = ("human", "affective", "engagement", "cognitive", "behavioral", "education", "hai")
    is_human = any(k in reg for k in human_keys) or any(k in blob.lower() for k in ("human-ai", "affective"))
    violations: List[str] = []
    if is_human and _HUMAN_COLLAPSE_TERMS.search(blob):
        violations.append("human_domain_generalized_ai_collapse")
    purity = 1.0 - (0.2 if violations else 0.0)
    if not is_human:
        purity = 1.0
    passed = purity >= cfg.human_domain_purity_target * 0.9
    return {
        "passed": passed,
        "human_domain_purity": round(purity, 4),
        "is_human_centered_mission": is_human,
        "violations": violations,
        "engine": "human_domain_stabilizer",
    }


def physics_domain_stabilizer(
    topic: str,
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    reg = str(ontology_lock.get("registry_key", ""))
    blob = f"{topic} {text}"[:8000]
    physics_keys = ("forecast", "hydrology", "climate", "environmental", "geophysical", "atmospheric", "physics")
    is_physics = any(k in reg for k in physics_keys) or any(
        k in blob.lower() for k in ("streamflow", "era5", "flood", "climate")
    )
    violations: List[str] = []
    if is_physics and _PHYSICS_COLLAPSE_TERMS.search(blob):
        violations.append("physics_domain_superclass_collapse")
    purity = 1.0 - (0.2 if violations else 0.0)
    if not is_physics:
        purity = 1.0
    passed = purity >= cfg.physics_domain_purity_target * 0.9
    return {
        "passed": passed,
        "physics_domain_purity": round(purity, 4),
        "is_physics_environmental_mission": is_physics,
        "violations": violations,
        "engine": "physics_domain_stabilizer",
    }


def pre_synthesis_governance_engine(
    *,
    text: str,
    topic: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    memory_context: str = "",
    rl_gate: Optional[Dict[str, Any]] = None,
    critical_failures: Optional[List[str]] = None,
    stage: str = "plan",
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    """Validate ontology, literature lineage, benchmarks BEFORE synthesis."""
    cfg = _cfg(cfg)
    ont = hard_ontology_lock_engine(ontology_lock, topic=topic, plan=text, cfg=cfg)
    bench = benchmark_lineage_firewall_engine(
        text, ontology_lock, ranked_refs=ranked_refs, memory_context=memory_context, cfg=cfg
    )
    forecast = forecast_template_quarantine(text, ontology_lock, stage=stage, cfg=cfg)
    rl = rl_governance_firewall(topic, text, ontology_lock, rl_gate=rl_gate, cfg=cfg)
    modality = modality_isolation_engine(text, ontology_lock, semantic_collapse, cfg=cfg)
    human = human_domain_stabilizer(topic, text, ontology_lock, cfg=cfg)
    physics = physics_domain_stabilizer(topic, text, ontology_lock, cfg=cfg)

    scores = [
        float(ont.get("ontology_lock_confidence", 0)),
        float(bench.get("benchmark_lineage_confidence", 0)),
        1.0 - float(forecast.get("forecast_contamination", 0)),
        1.0 - float(rl.get("rl_contamination", 0)),
        float(modality.get("modality_purity", 0)),
    ]
    pre_purity = sum(scores) / max(len(scores), 1)
    crit = list(critical_failures or [])
    violations: List[str] = []
    for block in (ont, bench, forecast, rl, modality, human, physics):
        violations.extend(block.get("violations") or [])
    passed = (
        pre_purity >= cfg.pre_generation_purity_target * 0.9
        and ont.get("passed")
        and bench.get("passed")
        and forecast.get("passed")
        and rl.get("passed")
        and not crit
    )
    sanitized = bench.get("sanitized_text", text)
    if isinstance(forecast.get("sanitized_text"), str):
        sanitized = forecast["sanitized_text"]
    return {
        "passed": passed,
        "pre_generation_purity": round(pre_purity, 4),
        "allow_synthesis": passed,
        "sanitized_text": sanitized,
        "ontology_lock": ont,
        "benchmark_lineage": bench,
        "forecast_quarantine": forecast,
        "rl_governance": rl,
        "modality_isolation": modality,
        "human_stabilizer": human,
        "physics_stabilizer": physics,
        "violations": violations,
        "critical_failures": crit,
        "engine": "pre_synthesis_governance_engine",
    }


def semantic_continuity_engine(
    semantic_collapse: Dict[str, Any],
    ontology_lock: Dict[str, Any],
    *,
    memory_context: str = "",
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    try:
        from orion_saas_governance.semantic_continuity import global_semantic_continuity_engine

        out = global_semantic_continuity_engine(
            semantic_collapse,
            ontology_lock=ontology_lock,
            memory_context=memory_context,
        )
    except ImportError:
        out = {
            "semantic_alignment_score": float(semantic_collapse.get("semantic_alignment", 0.5)),
            "context_coherence_score": float(semantic_collapse.get("coherence", 0.5)),
            "uncertainty": float(semantic_collapse.get("uncertainty", 0.5)),
        }
    align = float(out.get("semantic_alignment_score", out.get("semantic_alignment", 0)))
    coh = float(out.get("context_coherence_score", out.get("coherence", 0)))
    unc = float(out.get("uncertainty", 0.5))
    passed = (
        align >= cfg.semantic_alignment_target * 0.9
        and coh >= cfg.coherence_target * 0.9
        and unc <= cfg.uncertainty_max * 1.25
    )
    return {
        **out,
        "passed": passed,
        "semantic_alignment": round(align, 4),
        "coherence": round(coh, 4),
        "uncertainty": round(unc, 4),
        "engine": "semantic_continuity_engine",
    }


def novelty_realism_governor(
    novelty_text: str,
    ontology_lock: Dict[str, Any],
    *,
    hgfc_result: Optional[Dict[str, Any]] = None,
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    cfg = _cfg(cfg)
    prob = 0.0
    violations: List[str] = []
    if _BUZZWORD_NOVELTY.search(novelty_text or ""):
        prob = 0.45
        violations.append("buzzword_novelty_inflation")
    try:
        from orion_saas_governance.universal_core import universal_novelty_governance_engine

        nov = universal_novelty_governance_engine(
            novelty_text, ontology_lock, hgfc_result=hgfc_result
        )
        nr = nov.get("novelty_realism_score")
        if nr is None:
            nr = 0.9 if nov.get("passed") else 0.5
        prob = max(prob, 1.0 - float(nr))
    except ImportError:
        nov = {}
    realism = round(1.0 - prob, 4)
    passed = realism >= cfg.novelty_realism_target * 0.9
    return {
        **nov,
        "passed": passed,
        "novelty_realism": realism,
        "violations": violations,
        "valid_novelty_sources": [
            "robustness",
            "deployment_realism",
            "uncertainty_modeling",
            "benchmark_realism",
            "operational_survivability",
        ],
        "engine": "novelty_realism_governor",
    }


def validator_first_execution_engine(
    *,
    text: str,
    topic: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    state: Any = None,
    stage: str = "plan",
    cfg: Optional[StabilizationConfig] = None,
) -> Dict[str, Any]:
    """Validator authority overrides generation — block invalid synthesis paths."""
    cfg = _cfg(cfg)
    pre = pre_synthesis_governance_engine(
        text=text,
        topic=topic,
        ontology_lock=ontology_lock,
        semantic_collapse=semantic_collapse,
        stage=stage,
        cfg=cfg,
    )
    blocked = False
    block_reason = ""
    preventive_gate = getattr(state, "preventive_gate", None) if state is not None else None
    trust_gate = getattr(state, "trust_gate", None) if state is not None else None
    try:
        from vstrict_lite import synthesis_blocked

        blocked, block_reason = synthesis_blocked(
            preventive_gate,
            trust_gate,
            semantic_collapse=semantic_collapse,
        )
    except ImportError:
        pass
    except TypeError:
        pass

    trust_failures: List[str] = []
    if state is not None:
        try:
            from trust_execution_gate import evaluate_trust_execution_gate

            tg = evaluate_trust_execution_gate(state, topic)
            trust_failures = list((tg or {}).get("failures") or [])
        except ImportError:
            pass

    allow = pre.get("allow_synthesis", True) and not blocked and not trust_failures
    if cfg.halt_on_critical and (blocked or trust_failures):
        allow = False

    override_ok = not blocked and pre.get("passed", False)
    return {
        "passed": override_ok,
        "allow_synthesis": allow,
        "validator_override_success": 1.0 if override_ok else 0.0,
        "trust_gate_failures": trust_failures,
        "synthesis_blocked": blocked,
        "block_reason": block_reason,
        "pre_synthesis": pre,
        "sanitized_text": pre.get("sanitized_text", text),
        "engine": "validator_first_execution_engine",
        "priority_order": FINAL_PRIORITY_ORDER,
    }
