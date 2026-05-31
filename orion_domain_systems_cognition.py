"""
ORION X — domain-physics, hardware-authentic infrastructure, and systems-engineering synthesis.

Final narrative layer: couples literature weaknesses to methodology, models physical domain
behavior, failure propagation, human adaptive loops, tradeoffs, and reviewer-grade verdicts.
"""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from orion_downstream_refinement import _clean, _scrub_text
from orion_scientific_cognition import (
    _resolve_cognition_profile,
    _topic_seed,
    _vary_prose,
    build_cognition_context,
)

_FORBIDDEN_VISIBLE = re.compile(
    r"(?i)(execution gate|validator trace|orchestration diagnostic|middleware artifact|"
    r"governance agent|hallucination agent|ontology-native execution|pipeline warning|"
    r"synthesis halted|runtime coordination|operational dependencies|domain signals|"
    r"generalized operational|ai coordination systems|mission-aligned cluster|"
    r"collect\s*[-–>]\s*preprocess|novelty realism|gap coverage score|"
    r"adaptive synchronization|deployment intelligence|orchestration dynamics|"
    r"generalized scalability|generic optimization framework|forecasting intelligence|"
    r"optimization intelligence|coordination intelligence|analytics intelligence|"
    r"intelligence systems|framework\s+\d+)"
)

from orion_domain_physics_engine import (
    compose_corpus_gap,
    compose_infra,
    compose_physics,
    compose_tradeoffs,
    enrich_cognition_context,
)


@dataclass
class SystemsDocumentMemory:
    topic: str
    profile: str
    anchor: str = ""
    physics_terms: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    tradeoffs: List[str] = field(default_factory=list)
    infra_thread: str = ""

    def note(self, phrase: str, bucket: str) -> None:
        p = _clean(phrase, limit=120)
        if not p:
            return
        if bucket == "weakness" and p not in self.weaknesses:
            self.weaknesses.append(p)
        elif bucket == "physics" and p not in self.physics_terms:
            self.physics_terms.append(p)


def _pick(items: Sequence[str], seed: str, n: int = 2) -> List[str]:
    if not items:
        return []
    idx = _topic_seed(seed) % max(1, len(items))
    rotated = list(items[idx:]) + list(items[:idx])
    return rotated[:n]


def _physics(ctx: Dict[str, Any], topic: str) -> Dict[str, Tuple[str, ...]]:
    if ctx.get("physics_propagation"):
        return {
            "propagation": tuple(ctx.get("physics_propagation") or ()),
            "equilibrium": tuple(ctx.get("physics_equilibrium") or ()),
        }
    return compose_physics(ctx, topic)


def _infra(ctx: Dict[str, Any], topic: str) -> Dict[str, str]:
    composed = ctx.get("composed_infra")
    if isinstance(composed, dict) and composed:
        return dict(composed)
    return compose_infra(ctx, topic)


def _literature_anchor_lines(ctx: Dict[str, Any], *, limit: int = 8) -> List[str]:
    refs = [r for r in list(ctx.get("ranked_references") or []) if isinstance(r, dict)][:limit]
    lines: List[str] = []
    for idx, ref in enumerate(refs, start=1):
        title = _clean(ref.get("title"), limit=110)
        if not title:
            continue
        finding = _clean(
            ref.get("scientific_contribution") or ref.get("key_finding") or ref.get("summary"),
            limit=140,
        )
        limitation = _clean(
            ref.get("limitations") if isinstance(ref.get("limitations"), str) else "",
            limit=120,
        )
        if isinstance(ref.get("limitations"), list):
            limitation = _clean("; ".join(str(x) for x in ref.get("limitations")[:2]), limit=120)
        detail = finding or limitation
        lines.append(f"- [{idx}] {title}" + (f" — {detail}" if detail else ""))
    return lines


def extract_literature_weaknesses(refs: Sequence[Dict[str, Any]], ctx: Dict[str, Any]) -> List[str]:
    found: List[str] = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        for key in (
            "limitations",
            "drawback",
            "benchmark_limitations",
            "operational_limitations",
            "methodology_limitations",
            "reproducibility_limitations",
            "evaluation_weaknesses",
            "reproducibility_gaps",
            "scientific_contribution",
        ):
            raw = ref.get(key)
            if isinstance(raw, str) and raw.strip():
                found.append(raw.strip()[:160])
            elif isinstance(raw, list):
                found.extend(str(x).strip()[:160] for x in raw if str(x).strip())
    corpus_gap = compose_corpus_gap(
        str(ctx.get("profile") or ""),
        str(ctx.get("family") or ""),
        str(ctx.get("topic") or ""),
    )
    if corpus_gap:
        found.append(corpus_gap)
    return list(dict.fromkeys(found))[:14]


def build_physics_methodology(
    topic: str,
    ctx: Dict[str, Any],
    constraints: str,
    memory: SystemsDocumentMemory,
    *,
    gap_contract: Optional[Dict[str, Any]] = None,
) -> str:
    profile = str(ctx.get("profile") or "general")
    gap_contract = gap_contract or {}
    phys = _physics(ctx, topic)
    hw = _infra(ctx, topic)
    prop = _pick(list(phys.get("propagation") or ()), topic + profile, 2)
    eq = _pick(list(phys.get("equilibrium") or ()), topic + "eq", 1)
    for p in prop + eq:
        memory.note(p, "physics")

    try:
        from orion_domain_specialized_agents import methodology_power_steps

        power = methodology_power_steps(
            profile,
            topic,
            constraints=constraints,
            gap_contract=gap_contract,
        )
    except ImportError:
        power = []

    prop_a = prop[0] if prop else (memory.anchor or f"{topic.split()[0]} field propagation")
    eq_a = eq[0] if eq else "recovery transients under partial infrastructure failure"
    benchmarks = ", ".join(str(b) for b in list(ctx.get("benchmarks") or [])[:4])
    stress_modes = ", ".join(str(s) for s in list(ctx.get("stress") or [])[:4])

    weakness_lines: List[str] = []
    for w in memory.weaknesses[:6]:
        weakness_lines.append(f"Close literature gap: {w[:140]} — instrument validation tied to field KPIs.")

    if power:
        for block in power:
            phase = block.get("phase", "")
            if "Evidence" in phase:
                block["action"] = (
                    f"Deploy {hw.get('broker', 'stream brokers')} with {hw.get('telemetry', 'packet-level timestamp alignment')}. "
                    f"{block['action']}"
                )
            elif "propagation" in phase.lower():
                block["action"] = (
                    f"Model domain physics explicitly: {prop_a} coupled to measured telemetry envelopes. "
                    f"{block['action']}"
                )
            elif "Reasoning" in phase:
                if benchmarks:
                    block["validation"] = f"{block['validation']} Co-primary KPIs: {benchmarks}."
            elif "Stress" in phase:
                block["action"] = (
                    f"Engineer {hw.get('failover', 'redundancy/failover')} and {hw.get('packet_loss', 'packet-loss recovery')}. "
                    f"{block['action']}"
                )
                if stress_modes:
                    block["validation"] = f"{block['validation']} Stress focus: {stress_modes}."
            elif "Deployment" in phase:
                block["action"] = (
                    f"{block['action']} Apply {hw.get('consensus', 'consensus coordination')} and "
                    f"{hw.get('edge', 'edge arbitration')} for degraded-mode operation."
                )

        if weakness_lines:
            for block in power:
                if "gap closure" in block.get("phase", "").lower():
                    block["action"] = f"{weakness_lines[0]} {block['action']}"
                    if len(weakness_lines) > 1:
                        block["deliverable"] = f"{block['deliverable']} Secondary gap: {weakness_lines[1][:120]}."

        lines = [
            f"Domain-physics methodology for {topic}",
            "",
            "Phased protocol coupling domain physics, hardware-authentic infrastructure, literature gap closure, "
            "and deployment-grade validation gates.",
            "",
        ]
        current_phase = ""
        step_num = 0
        for block in power:
            phase = str(block.get("phase") or "")
            if phase and phase != current_phase:
                lines.append(phase)
                current_phase = phase
            step_num += 1
            lines.append(f"{step_num}. {block.get('action', '')}")
            if block.get("deliverable"):
                lines.append(f"   Deliverable: {block['deliverable']}")
            if block.get("validation"):
                lines.append(f"   Validation: {block['validation']}")
            lines.append("")
        lines.append(f"Equilibrium target: validate {eq_a} under partial infrastructure failure.")
        c = _clean(constraints, limit=200)
        if c:
            lines.append(f"Binding constraints: {c}.")
        anchor_lines = _literature_anchor_lines(ctx, limit=8)
        if anchor_lines:
            lines.append("")
            lines.append("Literature anchors:")
            lines.extend(anchor_lines)
        memory.anchor = prop[0] if prop else memory.anchor
        body = "\n".join(lines)
        return "\n".join(_vary_prose(ln, topic) if ln.strip() else ln for ln in body.split("\n"))

    weakness_steps: List[str] = []
    for w in memory.weaknesses[:6]:
        weakness_steps.append(f"Close literature gap: {w[:120]} — instrument validation tied to field KPIs.")

    base_steps = [
        f"Model domain physics explicitly: {prop_a} coupled to measured telemetry envelopes.",
        f"Deploy {hw.get('broker', 'stream brokers')} with {hw.get('telemetry', 'packet-level timestamp alignment')}.",
        f"Use {hw.get('queue', 'replay queues')} and {hw.get('scheduler', 'distributed schedulers')} under declared latency envelopes.",
        f"Engineer {hw.get('failover', 'redundancy/failover')} and {hw.get('packet_loss', 'packet-loss recovery')} before inference release.",
        f"Validate {eq_a} under partial infrastructure failure and conflicting operational priorities.",
        f"Apply {hw.get('consensus', 'consensus coordination')} and {hw.get('edge', 'edge arbitration')} for degraded-mode operation.",
    ]
    if weakness_steps:
        base_steps[2:2] = weakness_steps[:3]

    lines = [f"Domain-physics methodology for {topic}:"]
    for i, step in enumerate(base_steps[:7], 1):
        lines.append(f"{i}. {step}")
    c = _clean(constraints, limit=140)
    if c:
        lines.append(f"Binding constraints: {c}.")
    anchor_lines = _literature_anchor_lines(ctx, limit=8)
    if anchor_lines:
        lines.append("")
        lines.append("Literature anchors:")
        lines.extend(anchor_lines)
    memory.anchor = prop[0] if prop else memory.anchor
    body = "\n".join(lines)
    return "\n".join(_vary_prose(ln, topic) if ln.strip() else ln for ln in body.split("\n"))


def build_hardware_deployment(topic: str, ctx: Dict[str, Any], memory: SystemsDocumentMemory) -> str:
    profile = str(ctx.get("profile") or "general")
    hw = _infra(ctx, topic)
    anchor = memory.anchor or _pick(list(_physics(ctx, topic).get("propagation") or ()), topic, 1)[0]
    memory.infra_thread = hw.get("broker", "")
    paragraphs = [
        (
            f"Deployment for {topic} must read as hardware-authentic distributed systems engineering—not abstract ML serving. "
            f"{hw.get('broker', 'Stream brokers')} partition telemetry by operational entity; "
            f"{hw.get('telemetry', 'packets')} carry explicit sequence and skew metadata. "
            f"{hw.get('packet_loss', 'Loss handling')} prevents silent graph corruption during {anchor}."
        ),
        (
            f"{hw.get('queue', 'Replay queues')} reconstruct late events for post-incident audit; "
            f"{hw.get('scheduler', 'schedulers')} arbitrate GPU/CPU budgets under burst load. "
            f"{hw.get('failover', 'Failover paths')} preserve degraded-mode inference when brokers or edge nodes fail. "
            f"{hw.get('consensus', 'Consensus layers')} synchronize distributed state before human escalation."
        ),
        (
            f"{hw.get('edge', 'Edge arbitration')} separates training releases from field inference, "
            f"with distributed buffering absorbing noisy telemetry during {anchor} under stress. "
            "Telemetry recovery logic replays gap intervals before any KPI is reported to operators."
        ),
    ]
    return _vary_prose(" ".join(paragraphs), topic)


def _reviewer_paper_critique(ref: Dict[str, Any], topic: str, ctx: Dict[str, Any], anchor: str) -> str:
    """Seven-dimension senior-reviewer critique per paper — evidence-native."""
    try:
        from orion_literature_cognition import build_reviewer_paper_synthesis

        return build_reviewer_paper_synthesis(ref, topic, ctx, anchor=anchor)
    except ImportError:
        pass
    title = _clean(str(ref.get("title") or ""), limit=100)
    if not title:
        return ""
    limitations = ref.get("limitations") or ref.get("methodology_limitations") or []
    lim_snip = ""
    if isinstance(limitations, list) and limitations:
        lim_snip = str(limitations[0])[:80]
    elif isinstance(limitations, str):
        lim_snip = limitations[:80]
    metrics = ", ".join(str(m) for m in list(ref.get("reported_metrics") or [])[:3])
    return (
        f"{title}: targets a narrow slice of {topic}; "
        f"architectural novelty is {'evident' if ref.get('methodology_family') else 'understated'}. "
        f"Scientific limits — {lim_snip or 'robustness under regime shift is under-specified'}. "
        f"Deployment limits — broker topology and measured latency under load rarely disclosed. "
        f"Evaluation weakness — {metrics or 'headline accuracy'} without degraded-mode co-primary endpoints. "
        f"Reproducibility — seeds and preprocessing assumptions often incomplete. "
        f"Operational gap — {anchor} coupling absent from stress design."
    )


def build_deep_literature_critique(
    topic: str,
    ctx: Dict[str, Any],
    cluster_names: Sequence[str],
    refs: Sequence[Dict[str, Any]],
    memory: SystemsDocumentMemory,
) -> str:
    profile = str(ctx.get("profile") or "general")
    literature_clusters = list(ctx.get("literature_clusters") or [])
    clusters = ", ".join(list(cluster_names)[:6]) if cluster_names else "the active methodological ecosystems"
    phys = _pick(list(_physics(ctx, topic).get("propagation") or ()), topic + "lit", 1)
    anchor = phys[0] if phys else topic

    corpus = (
        f"Senior reviewer synthesis for {topic}. The literature clusters around {clusters}. "
        f"Across the corpus, domain physics—especially {anchor}—is often acknowledged rhetorically but not operationalized in evaluation design."
    )
    dimensions = [
        (
            "Benchmark realism",
            "Holdout splits frequently ignore regime change, partial infrastructure failure, and conflicting operational priorities; "
            "leaderboard metrics overfit stable equilibria.",
        ),
        (
            "Annotation quality",
            "Label protocols seldom disclose inter-rater variance, site-calibration drift, or degraded-mode relabeling under stress.",
        ),
        (
            "Deployment assumptions",
            "Latency, broker capacity, and human escalation depth are assumed—not measured—as if inference ran in a silent factory.",
        ),
        (
            "Reproducibility",
            "Missing seeds, undocumented preprocessing, and undisclosed hardware envelopes make independent replication unlikely.",
        ),
        (
            "Scalability",
            "Multi-site or multi-broker scaling claims rarely include synchronization overhead or consensus coordination costs.",
        ),
        (
            "Environmental realism",
            f"Regime change, {anchor}, and partial infrastructure failure are underrepresented in reported experiments.",
        ),
    ]
    dim_text = " ".join(f"{name}: {body}" for name, body in dimensions)

    per_paper: List[str] = []
    papers_per_cluster = int(os.getenv("ORION_LITERATURE_CRITIQUE_PAPERS_PER_CLUSTER", "6"))
    if literature_clusters:
        for cluster in literature_clusters[:6]:
            label = str(cluster.get("label") or "").strip()
            count = int(cluster.get("count") or 0)
            cluster_refs = [
                r
                for r in refs
                if str(r.get("cluster_label") or r.get("methodology_family") or "").strip().lower()
                == label.lower()
            ]
            if not cluster_refs:
                titles = {
                    str(p.get("title") or "").strip().lower()
                    for p in (cluster.get("papers") or [])
                    if isinstance(p, dict)
                }
                cluster_refs = [
                    r for r in refs if str(r.get("title") or "").strip().lower() in titles
                ]
            if label:
                per_paper.append(
                    f"Cluster '{label}' ({max(count, len(cluster_refs))} papers): "
                    + " ".join(
                        _reviewer_paper_critique(ref, topic, ctx, anchor)
                        for ref in cluster_refs[:papers_per_cluster]
                        if _reviewer_paper_critique(ref, topic, ctx, anchor)
                    )
                )
    else:
        for ref in list(refs)[:24]:
            critique = _reviewer_paper_critique(ref, topic, ctx, anchor)
            if critique:
                per_paper.append(critique)

    for w in memory.weaknesses[:6]:
        memory.note(w, "weakness")

    body = f"{corpus} {dim_text}"
    if per_paper:
        body += " Cluster-level critique: " + " ".join(per_paper)
    return _vary_prose(_clean(body, limit=8000), topic)


def build_failure_stress(topic: str, ctx: Dict[str, Any], memory: SystemsDocumentMemory) -> str:
    profile = str(ctx.get("profile") or "general")
    phys = _physics(ctx, topic)
    prop = _pick(list(phys.get("propagation") or ()), topic + "stress", 2)
    eq = _pick(list(phys.get("equilibrium") or ()), topic + "eqs", 1)
    stress_modes = list(ctx.get("stress") or ctx.get("stress_native") or [])[:4]
    if not stress_modes:
        try:
            from orion_domain_specialized_agents import agent_for_profile

            stress_modes = list(agent_for_profile(profile).get("stress") or [])[:4]
        except Exception:
            stress_modes = []

    profile_stress = {
        "aviation": "weather-front reroute storms, ADS-B dropout bursts, runway saturation cascades",
        "industrial": "camera dropout bursts, motion-blur perturbations, edge-GPU throttling",
        "cyber": "schema-drift replay, analyst-queue saturation, campaign burst load",
        "medical_imaging": "scanner drift, reader-fatigue escalation, prevalence-shift holdouts",
        "airport_logistics": "RFID dropout, conveyor spillback, misroute recovery overload",
        "maritime": "AIS gaps, berth spillback, lane-congestion coupling",
        "disaster": "communication blackout, aftershock diffusion, rescue-corridor overload",
        "weather": "sensor-grid dropout, visibility collapse, dispatch coupling shock",
        "forecasting": "regime-shift shock, promotional-lift propagation, horizon calibration collapse",
        "computer_vision": "frame burst load, calibration drift, multi-camera sync loss",
        "transportation": "signal-phase drift, corridor spillback, degraded-mode dispatch overload",
        "energy": "inverter dropout, voltage oscillation, load-step propagation",
        "agriculture": "soil-moisture sensor dropout, seasonal regime shift, field-scale latency spikes",
        "environmental": "gauge failure, precipitation-front propagation, watershed response lag",
        "space": "ephemeris drift, tracking-station dropout, conjunction screening overload",
    }
    stress_detail = profile_stress.get(profile, ", ".join(stress_modes[:3]) if stress_modes else "profile-native stress modes")

    prop_a = prop[0] if prop else ""
    eq_a = eq[0] if eq else ""
    text = (
        f"Operational failure simulation for {topic} must mirror field physics—not leaderboard perturbations. "
        f"Primary failure physics: {prop_a} leading to {eq_a} and cascading instability across subsystems. "
        f"Domain-native stress envelope: {stress_detail}. "
        f"Scenarios inject partial broker loss, packet-loss bursts, queue saturation, telemetry corruption, and conflicting operator priorities—"
        f"measuring recovery transients, temporal drift, spatial propagation failure, and recursive destabilization before KPI restabilization. "
        f"Coupled-system collapse tests combine nonlinear degradation, failover instability, degraded-mode human escalation overload, "
        "and recovery equilibrium oscillation until field KPIs restabilize—not only immediate error spikes."
    )
    return _vary_prose(_clean(text, limit=900), topic)


def build_benchmark_governance(topic: str, ctx: Dict[str, Any], memory: SystemsDocumentMemory) -> str:
    profile = str(ctx.get("profile") or "general")
    metrics = ", ".join(list(ctx.get("benchmarks") or ctx.get("benchmark_native") or [])[:6])
    tradeoffs = list(ctx.get("composed_tradeoffs") or compose_tradeoffs(ctx, topic))
    trade_pick = _pick(tradeoffs, topic + "bench", 2)
    memory.tradeoffs.extend(trade_pick)

    trade_clause = ""
    if len(trade_pick) >= 2:
        trade_clause = f"Explicit tradeoffs: {trade_pick[0]}; {trade_pick[1]}."
    elif len(trade_pick) == 1:
        trade_clause = f"Primary tradeoff: {trade_pick[0]}."

    profile_kpis = {
        "aviation": "rerouting latency percentiles, runway throughput stability, broker failover recovery time",
        "industrial": "shift-long false-alarm rate, edge-GPU throttle recovery, cross-camera escalation latency",
        "cyber": "time-to-triage, containment delay under campaign load, schema-drift replay fidelity",
        "medical_imaging": "reader-workflow latency, calibration error under scanner drift, screening throughput",
        "airport_logistics": "baggage transfer latency, RFID-loss recovery time, conveyor spillback depth",
        "maritime": "berth turnaround stability, AIS-gap routing recovery, lane-congestion queue depth",
        "disaster": "rescue-corridor throughput under blackout, aftershock resource diffusion latency",
        "weather": "nowcast skill under sensor dropout, dispatch coupling latency, visibility-collapse recovery",
        "forecasting": "regime-shift MAPE, promotional-lift propagation error, horizon calibration stability",
        "computer_vision": "multi-camera sync drift, inference latency under burst frames, calibration collapse rate",
        "transportation": "corridor throughput stability, signal-phase recovery time, queue spillback depth",
        "energy": "voltage stability index, inverter dropout recovery, load-step propagation latency",
        "agriculture": "yield forecast skill under sensor dropout, seasonal regime calibration, field-scale latency",
        "environmental": "gauge-failure recovery, precipitation-front propagation error, watershed response latency",
        "space": "conjunction screening latency, ephemeris drift recovery, tracking-station dropout resilience",
    }
    kpi_line = metrics or profile_kpis.get(profile, "field-native operational KPIs tied to synchronization and failover")
    text = (
        f"Benchmark governance for {topic} binds metrics to systems behavior—not template accuracy scores. "
        f"Primary operational KPIs: {kpi_line}. "
        f"Each experiment must report synchronization quality, failover recovery time, and human-system latency jointly. "
        f"{trade_clause} "
        "Benchmarks fail review if they omit degraded-mode operation or noisy telemetry conditions."
    )
    return _vary_prose(_clean(text, limit=850), topic)


def build_human_adaptive_loops(topic: str, ctx: Dict[str, Any], memory: SystemsDocumentMemory) -> str:
    profile = str(ctx.get("profile") or "general")
    quantum = dict(ctx.get("quantum_domain") or {})
    axis_hits = dict(quantum.get("semantic_axes") or {})
    operators = {
        "aviation": "ATC coordinators and flow managers",
        "airport_logistics": "ground-crew leads and passenger-service agents",
        "industrial": "line supervisors and safety officers",
        "medical_imaging": "radiologists and screening coordinators",
        "cyber": "SOC analysts and incident commanders",
        "disaster": "field commanders and GIS dispatchers",
        "weather": "maintenance dispatchers and transport operators",
        "maritime": "VTS operators and harbor masters",
        "forecasting": "demand planners and inventory controllers",
        "computer_vision": "vision-system operators and calibration engineers",
        "transportation": "transit controllers and corridor dispatchers",
        "energy": "grid operators and plant dispatchers",
        "agriculture": "farm managers and herd-health technicians",
        "environmental": "watershed operators and forest inventory coordinators",
        "space": "orbit analysts and conjunction-assessment officers",
    }.get(profile, "field operators")

    workload_note = ""
    if axis_hits.get("human_coordination", 0) >= 2:
        workload_note = " Escalation depth and conflicting priorities are first-class state variables."

    human_stress = {
        "aviation": "controller decision fatigue during reroute storms and trust recalibration after false delay alarms",
        "industrial": "supervisor escalation overload during shift transitions and conflicting safety-vs-throughput priorities",
        "medical_imaging": "reader fatigue under worklist saturation and delayed recall decisions after automation disagreement",
        "cyber": "analyst queue saturation, alert desensitization, and delayed containment under campaign bursts",
        "airport_logistics": "ground-crew intervention instability during peak-transfer conflicts and misroute recovery delays",
        "disaster": "field-commander decision fatigue under communication blackout and conflicting rescue priorities",
        "weather": "dispatcher overload during visibility collapse and deferred maintenance routing under uncertainty",
        "maritime": "harbor-master escalation under berth spillback and AIS-gap routing ambiguity",
        "forecasting": "planner trust recalibration after regime-shift forecast failures and inventory conflict resolution",
        "computer_vision": "operator override instability under burst false-alarm rates and calibration drift alerts",
    }.get(profile, "operator decision fatigue under alert-rate shifts and conflicting operational priorities")

    text = (
        f"Human-in-the-loop design for {topic} treats {operators} as imperfect adaptive agents—not static labels. "
        f"Model {human_stress}. "
        "Operators recalibrate trust thresholds as alert rates shift; escalation policies adapt to queue depth, "
        "partial automation failure, intervention delay, and conflicting KPIs."
        f"{workload_note} "
        "Multi-loop adaptation couples operator overrides to model recalibration, recursive threshold updates, "
        "and coupled-agent stabilization until a new dynamic equilibrium is reached—or explicit degraded-mode handoff."
    )
    return _vary_prose(_clean(text, limit=720), topic)


def build_runtime_adaptation(topic: str, ctx: Dict[str, Any], memory: SystemsDocumentMemory) -> str:
    hw = _infra(ctx, topic)
    text = (
        f"Runtime adaptation for {topic} is recursive—not single-pass. "
        f"Inner loops: {hw.get('scheduler', 'inference schedulers')} adjust batching from live latency telemetry. "
        f"Middle loops: {hw.get('consensus', 'consensus modules')} re-weight sources after packet-loss detection. "
        "Outer loops: operator feedback triggers model rollback, recalibration, and horizon shifts. "
        "Feedback is coupled—adaptation in one loop shifts equilibrium set-points in others until stabilization or explicit degraded-mode declaration."
    )
    return _vary_prose(_clean(text, limit=720), topic)


def build_reproducibility_systems(topic: str, ctx: Dict[str, Any], memory: SystemsDocumentMemory) -> str:
    hw = _infra(ctx, topic)
    text = (
        f"Reproducibility for {topic} requires deployment reproducibility—not notebook replay alone. "
        f"Document {hw.get('broker', 'broker topology')}, partition counts, retention, and {hw.get('telemetry', 'telemetry sync assumptions')}. "
        "Disclose hardware variability envelopes (CPU/GPU stepping, NIC timing, storage IOPS), "
        "runtime reproducibility constraints (driver versions, batching policies), and infrastructure reproducibility "
        "(identical failover paths in staging versus production). "
        "Release packet-capture samples and queue-replay scripts so independent groups can reproduce synchronization behavior."
    )
    return _vary_prose(_clean(text, limit=820), topic)


def build_senior_verdict(
    topic: str,
    ctx: Dict[str, Any],
    refs: Sequence[Dict[str, Any]],
    gap_summary: str,
    memory: SystemsDocumentMemory,
) -> str:
    profile = str(ctx.get("profile") or "general")
    n = len(list(refs))
    trade = memory.tradeoffs[0] if memory.tradeoffs else _pick(list(compose_tradeoffs(ctx, topic)), topic, 1)
    trade_str = trade[0] if isinstance(trade, list) and trade else str(trade or "")

    readiness = {
        "aviation": "Deployment readiness is conditional on demonstrating rerouting stability under broker saturation—not offline RMSE alone.",
        "airport_logistics": "Translational feasibility requires RFID-loss recovery and conveyor spillback validation at peak transfer.",
        "industrial": "Readiness depends on shift-long false-alarm equilibria under edge throttling—not snapshot detection accuracy.",
        "medical_imaging": "Clinical translation demands multi-site scanner-drift and reader-fatigue co-primary endpoints.",
        "cyber": "Operational readiness requires campaign replay with schema drift—not isolated alert classification.",
        "disaster": "Field feasibility hinges on blackout routing and aftershock collapse modeling—not static damage mAP.",
        "weather": "Dispatch readiness requires sensor-dropout nowcasts—not clean-radar leaderboard skill alone.",
        "maritime": "Harbor deployment credibility requires AIS-gap and berth-spillback joint stress—not open-ocean accuracy alone.",
        "forecasting": "Planning readiness requires regime-shift and promotional-lift propagation tests—not average horizon MAPE.",
    }.get(profile, f"Deployment readiness for {topic} requires operational KPIs under noisy telemetry.")

    recommendation = (
        f"Senior reviewer recommendation: {readiness} "
        f"With {n} literature anchors, the program is scientifically promising where methodology closes identified weaknesses "
        f"({'; '.join(memory.weaknesses[:2]) or 'insufficient operational validation in cited literature'}) using explicit domain physics. "
        f"Primary tradeoff to resolve: {trade_str}. "
        "Accept for systems-oriented publication only after degraded-mode, failover, and human-adaptive loops are evidenced. "
        "Reject generic optimism that reports accuracy without synchronization, recovery, or translational feasibility analysis."
    )
    return _vary_prose(_clean(recommendation, limit=980), topic)


def build_operational_risk(topic: str, ctx: Dict[str, Any], memory: SystemsDocumentMemory) -> str:
    profile = str(ctx.get("profile") or "general")
    prop = _pick(list(_physics(ctx, topic).get("propagation") or ()), topic + "risk", 1)
    prop_a = prop[0] if prop else topic
    text = (
        f"Operational risk for {topic} concentrates where {prop_a} meets "
        "noisy telemetry, partial infrastructure failure, and unstable equilibria under conflicting priorities. "
        "Risk mitigation must model cascading instability and equilibrium recovery—not single-metric drift alarms."
    )
    return _vary_prose(_clean(text, limit=680), topic)


def scrub_systems_prose(text: str) -> str:
    if not text:
        return text
    out = _FORBIDDEN_VISIBLE.sub("", str(text))
    out = re.sub(r"(?im)^.*\b(validator|orchestration|execution gate|middleware)\b.*$\n?", "", out)
    out = re.sub(r"\s+", " ", out).strip()
    return out


def apply_domain_systems_synthesis(result: Dict[str, Any], ctx: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Apply domain-physics systems synthesis as the final narrative authority."""
    out = dict(result)
    pre_ctx = ctx or build_cognition_context(out)
    topic = str(pre_ctx.get("topic") or out.get("topic") or "")

    try:
        from orion_literature_cognition import bind_literature_clusters_to_payload

        out = bind_literature_clusters_to_payload(out, topic=topic)
    except ImportError:
        pass

    ctx = enrich_cognition_context(pre_ctx, topic)
    ctx["literature_clusters"] = list(out.get("literature_clusters") or [])
    ol = out.get("ontology_lock") if isinstance(out.get("ontology_lock"), dict) else {}
    graph = ol.get("immutable_ontology_graph") or {}
    stress_lock = graph.get("stress_family_lock") or ol.get("stress_family_lock") or {}
    human_lock = graph.get("human_workflow_lock") or ol.get("human_workflow_lock") or {}
    if stress_lock.get("stress_modes"):
        ctx["stress_native"] = list(stress_lock["stress_modes"])
    if human_lock.get("operator_roles"):
        ctx["human_operators"] = list(human_lock["operator_roles"])
    cluster_lock = graph.get("cluster_immutability_lock") or ol.get("cluster_immutability_lock") or {}
    if cluster_lock.get("cluster_labels"):
        ctx["cluster_immutability_lock"] = cluster_lock
    domain_intel = dict(out.get("domain_intelligence") or {})
    if domain_intel.get("quantum_domain"):
        ctx["quantum_domain"] = domain_intel["quantum_domain"]
    profile = str(ctx.get("profile") or _resolve_cognition_profile(out))
    constraints = str(out.get("constraints") or "")
    refs = list(out.get("ranked_references") or [])
    clusters = list(out.get("cluster_names") or [])
    if cluster_lock.get("cluster_labels"):
        clusters = list(cluster_lock["cluster_labels"])
        out["cluster_names"] = clusters
    gap = str((out.get("research_gap_contract") or {}).get("summary") or out.get("gap_dossier") or "")
    gap_contract = dict(out.get("research_gap_contract") or {})

    try:
        from orion_literature_cognition import enrich_reference_literature_fields

        refs = [
            enrich_reference_literature_fields(r, topic, ctx, cluster_names=clusters)
            for r in refs
            if isinstance(r, dict)
        ]
        out["ranked_references"] = refs
    except ImportError:
        pass

    memory = SystemsDocumentMemory(topic=topic, profile=profile)
    memory.weaknesses = extract_literature_weaknesses(refs, ctx)

    out["plan"] = build_physics_methodology(topic, ctx, constraints, memory, gap_contract=gap_contract)
    out["deployment_realism_narrative"] = build_hardware_deployment(topic, ctx, memory)
    out["literature_review_narrative"] = build_deep_literature_critique(topic, ctx, clusters, refs, memory)
    out["stress_testing_narrative"] = build_failure_stress(topic, ctx, memory)
    out["dataset_benchmark_narrative"] = build_benchmark_governance(topic, ctx, memory)
    out["reproducibility_narrative"] = build_reproducibility_systems(topic, ctx, memory)
    out["operational_risk_narrative"] = build_operational_risk(topic, ctx, memory)

    human = build_human_adaptive_loops(topic, ctx, memory)
    runtime = build_runtime_adaptation(topic, ctx, memory)
    out["deployment_realism_narrative"] = _clean(
        out["deployment_realism_narrative"] + " " + human + " " + runtime,
        limit=2400,
    )

    verdict = build_senior_verdict(topic, ctx, refs, gap, memory)
    out["executive_summary"] = verdict
    output_summary = dict(out.get("output_summary_contract") or {})
    output_summary["conclusion_summary"] = verdict
    out["output_summary_contract"] = output_summary

    narrative_keys = (
        "plan",
        "deployment_realism_narrative",
        "dataset_benchmark_narrative",
        "literature_review_narrative",
        "stress_testing_narrative",
        "reproducibility_narrative",
        "operational_risk_narrative",
        "executive_summary",
        "novelty",
        "gap_dossier",
        "final_report",
        "research_proposal_markdown",
    )
    for key in narrative_keys:
        val = out.get(key)
        if isinstance(val, str) and val:
            if key == "plan":
                out[key] = "\n".join(
                    scrub_systems_prose(_scrub_text(_vary_prose(ln, topic)))
                    for ln in val.split("\n")
                    if ln.strip()
                )
            else:
                out[key] = scrub_systems_prose(_scrub_text(_vary_prose(val, topic)))

    for artifact in (
        "orchestration_diagnostics",
        "validator_trace",
        "execution_gate",
        "_domain_immutability_audit",
        "_domain_consistency_validation",
        "pipeline_warnings",
    ):
        out.pop(artifact, None)

    out["_domain_systems_cognition"] = {
        "profile": profile,
        "physics_modeled": memory.physics_terms[:4],
        "literature_weaknesses_coupled": len(memory.weaknesses),
        "tradeoffs": memory.tradeoffs[:3],
        "document_anchor": memory.anchor,
    }
    return out
