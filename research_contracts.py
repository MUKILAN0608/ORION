from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Sequence, Tuple

from config.orion_x_scientific_execution_core import resolve_domain_execution_profile
from orion_evidence_ledger import build_evidence_ledger


def _clean(text: Any, *, limit: int = 260) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        parsed = float(value)
        if parsed != parsed or parsed in {float("inf"), float("-inf")}:
            return default
        return parsed
    except Exception:
        return default


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(float(value))
    except Exception:
        return default


def _dedupe(items: Iterable[str], *, limit: int = 12) -> List[str]:
    out: List[str] = []
    seen = set()
    for item in items:
        cleaned = _clean(item)
        key = cleaned.lower()
        if not cleaned or key in seen:
            continue
        seen.add(key)
        out.append(cleaned)
        if len(out) >= limit:
            break
    return out


def _norm_phrase(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").strip().lower()).strip()


def _dedupe_text_sentences(text: Any, *, limit: int = 4, char_limit: int = 900) -> str:
    raw = _clean(text, limit=char_limit)
    if not raw:
        return ""
    pieces = re.split(r"(?<=[.!?])\s+", raw)
    kept: List[str] = []
    seen: List[str] = []
    for piece in pieces:
        cleaned = _clean(piece, limit=char_limit)
        normed = _norm_phrase(cleaned)
        if not cleaned or not normed:
            continue
        if any(normed == prior or normed in prior or prior in normed for prior in seen):
            continue
        seen.append(normed)
        kept.append(cleaned)
        if len(kept) >= limit:
            break
    return _clean(" ".join(kept) if kept else raw, limit=char_limit)


def _first_nonempty(*values: Any, fallback: str = "") -> str:
    for value in values:
        cleaned = _clean(value)
        if cleaned:
            return cleaned
    return fallback


def _infer_publisher(ref: Dict[str, Any]) -> str:
    blob = " ".join(
        [
            str(ref.get("venue") or ""),
            str(ref.get("journal") or ""),
            str(ref.get("url") or ""),
            str((ref.get("external_ids") or {}).get("DOI") or ""),
        ]
    ).lower()
    mapping = (
        ("ieee", "IEEE"),
        ("springer", "Springer"),
        ("elsevier", "Elsevier"),
        ("nature", "Nature"),
        ("acm", "ACM"),
        ("wiley", "Wiley"),
        ("mdpi", "MDPI"),
        ("sciencedirect", "ScienceDirect"),
        ("arxiv", "arXiv"),
    )
    for token, label in mapping:
        if token in blob:
            return label
    venue = str(ref.get("venue") or ref.get("journal") or "").strip()
    if "transactions" in venue.lower():
        return "IEEE"
    return venue[:60] or "Publisher pending"


def _paper_novelty(ref: Dict[str, Any]) -> str:
    try:
        from orion_literature_cognition import extract_paper_novelty

        return _dedupe_text_sentences(extract_paper_novelty(ref, str(ref.get("topic") or "")), limit=2, char_limit=240)
    except ImportError:
        pass
    title = _clean(ref.get("title"), limit=120)
    methodology = _first_nonempty(ref.get("methodology_family"), ref.get("methodology"), fallback="")
    benchmark = _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance"), fallback="")
    if not methodology or not benchmark:
        return _dedupe_text_sentences(
            f"{title} contributes operational evidence within the cited literature corpus, but novelty claims require stronger deployment validation.",
            limit=2,
            char_limit=220,
        )
    return _dedupe_text_sentences(
        f"{title} advances {methodology} with evaluation emphasis on {benchmark}; architectural and deployment novelty should be read against degraded-mode stress coverage.",
        limit=2,
        char_limit=220,
    )


def _paper_contribution(ref: Dict[str, Any]) -> str:
    try:
        from orion_literature_cognition import extract_paper_contribution

        return _dedupe_text_sentences(extract_paper_contribution(ref, str(ref.get("topic") or "")), limit=2, char_limit=240)
    except ImportError:
        pass
    methodology = _first_nonempty(ref.get("methodology_family"), ref.get("methodology"), fallback="")
    benchmark = _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance"), fallback="")
    deployment = ", ".join(list(ref.get("deployment_signals") or [])[:2])
    if methodology and benchmark and deployment:
        return _dedupe_text_sentences(
            f"The paper contributes {methodology} evidence tied to {benchmark} with deployment signals including {deployment}.",
            limit=2,
            char_limit=220,
        )
    return _dedupe_text_sentences(
        "Evidence insufficiency: contribution claims are not fully grounded in disclosed deployment and benchmark protocols.",
        limit=2,
        char_limit=220,
    )


def _paper_deployment(ref: Dict[str, Any]) -> str:
    try:
        from orion_literature_cognition import extract_paper_deployment

        return _dedupe_text_sentences(
            extract_paper_deployment(ref, str(ref.get("topic") or "")),
            limit=2,
            char_limit=220,
        )
    except ImportError:
        pass
    signals = ", ".join(list(ref.get("deployment_signals") or [])[:3])
    if signals:
        return _dedupe_text_sentences(
            f"Reported deployment context includes {signals}; failover and synchronization under peak load remain partially evidenced.",
            limit=2,
            char_limit=220,
        )
    return _dedupe_text_sentences(
        "Field deployment validation is insufficiently documented for latency envelopes, broker failover, and operator-escalation coupling.",
        limit=2,
        char_limit=220,
    )


def _score_from_breakdown(evaluation: Any, key: str, default: float) -> float:
    if not isinstance(evaluation, dict):
        return default
    if key in evaluation:
        return max(0.0, min(1.0, _safe_float(evaluation.get(key), default)))
    breakdown = evaluation.get("score_breakdown") or evaluation.get("breakdown") or {}
    if isinstance(breakdown, dict) and key in breakdown:
        return max(0.0, min(1.0, _safe_float(breakdown.get(key), default)))
    return default


def _paper_limitations(ref: Dict[str, Any]) -> List[str]:
    try:
        from orion_literature_cognition import extract_paper_limitations

        return _dedupe(extract_paper_limitations(ref, str(ref.get("topic") or "")), limit=3)
    except ImportError:
        pass
    limitations: List[str] = []
    methodology = _first_nonempty(ref.get("methodology_family"), ref.get("methodology"), fallback="")
    benchmark = _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance"), fallback="")
    if float(ref.get("credibility_score", 0) or 0) < 0.55:
        limitations.append("Published methods do not consistently generalize under high-variance operating conditions.")
    if bool(ref.get("deployment_vague_only")) and methodology:
        limitations.append(f"Deployment assumptions for {methodology} are underspecified in field conditions.")
    if float(ref.get("reproducibility_signal", 0) or 0) < 0.4 and benchmark:
        limitations.append(f"Reproducibility protocols for {benchmark} lack hardware and preprocessing disclosure.")
    if not list(ref.get("reported_metrics") or []) and benchmark:
        limitations.append(f"Stress evaluation for {benchmark} omits degraded-mode and failover co-primary endpoints.")
    return _dedupe(limitations, limit=3)


_FORBIDDEN_GAP_PHRASES = (
    "underrepresented ecosystems",
    "authority signal",
    "evidence threshold",
    "benchmark risks remain unresolved",
    "cross-domain metric inheritance",
    "forecasting intelligence",
    "scientific modeling systems",
    "diagnostic evidence analytics",
    "diagnostic learning systems",
    "imaging delineation intelligence",
    "framework intelligence",
    "variant 2",
    "variant 3",
    "orchestration",
    "governance",
    "middleware",
    "experimental rigor is weak",
    "evidence floor remains limited",
    "unresolved domain",
    "deployment family",
    "mission_native_fusion_deployment",
    "multimodal_ai",
    "ai coordination systems",
    "real time claim",
    "canonical contract",
    "suppression gate",
    "execution halted",
    "rollback modules",
    "pipeline power",
    "under-model domain interactions",
    "integrated mission operations",
    "combined failure surface",
    "partial gains but does not close",
)

_GENERIC_TAXONOMY_RE = re.compile(
    r"(diagnostic evidence analytics|imaging delineation|forecasting intelligence|"
    r"scientific modeling systems|framework intelligence|variant\s*\d+|intelligence systems)",
    re.I,
)


def _sanitize_gap_text(text: Any) -> str:
    value = _clean(text, limit=420)
    if not value:
        return ""
    low = value.lower()
    if any(token in low for token in _FORBIDDEN_GAP_PHRASES):
        return ""
    return value


def _domain_blob(topic: str, domain: Dict[str, Any]) -> str:
    return " ".join(
        [
            str(topic or ""),
            str(domain.get("canonical_family") or ""),
            str(domain.get("scientific_domain") or ""),
            str(domain.get("subdomain") or ""),
            " ".join(list(domain.get("exact_keyword_hits") or [])[:12]),
        ]
    ).lower()


def _blob_has_phrase(blob: str, phrase: str) -> bool:
    p = str(phrase or "").strip().lower()
    if not p:
        return False
    if " " in p or len(p) > 4:
        return p in blob
    return re.search(rf"\b{re.escape(p)}\b", blob) is not None


def _resolve_gap_domain_profile(topic: str, domain: Dict[str, Any]) -> str:
    routed = str(domain.get("immutability_profile") or domain.get("specialized_agent") or "").strip()
    if routed and routed != "general":
        return routed
    blob = _domain_blob(topic, domain)
    family = str(domain.get("canonical_family") or "").lower()
    if family in {"airport_operations", "supply_chain"} or any(
        _blob_has_phrase(blob, k)
        for k in (
            "baggage",
            "conveyor",
            "rfid",
            "bhs",
            "ground handling",
            "terminal transfer",
            "luggage",
        )
    ):
        return "airport_logistics"
    if family in {"aviation_intelligence"} or any(
        _blob_has_phrase(blob, k) for k in ("aviation", "air traffic", "airspace", "runway", "ads-b", "atc", "flight")
    ):
        return "aviation"
    if family in {"industrial_phm", "climate_systems"} or any(
        _blob_has_phrase(blob, k) for k in ("ppe", "factory", "worker safety", "industrial", "hazard", "manufacturing", "osha")
    ):
        return "industrial"
    if family == "cybersecurity" or any(
        _blob_has_phrase(blob, k) for k in ("soc", "edr", "threat", "intrusion", "malware", "siem", "xdr", "mitre")
    ):
        return "cyber"
    if family in {"medical_imaging"} or any(
        _blob_has_phrase(blob, k) for k in ("radiology", "mri", "ct scan", "ct imaging", "histopathology", "clinical imaging", "lesion", "mammograph", "pacs")
    ):
        return "medical_imaging"
    if family in {"forecasting", "climate_systems"} or any(
        _blob_has_phrase(blob, k) for k in ("forecast", "time series", "seasonality", "horizon")
    ):
        return "forecasting"
    if family in {"construction_infrastructure", "geospatial_intelligence"} or any(
        _blob_has_phrase(blob, k)
        for k in (
            "earthquake",
            "seismic",
            "aftershock",
            "rescue",
            "disaster response",
            "rubble",
            "infrastructure collapse",
        )
    ):
        return "disaster"
    if family in {"ocean_marine", "maritime_autonomy"} or any(
        _blob_has_phrase(blob, k) for k in ("maritime", "vessel", "ais", "shipping lane", "port coordination")
    ):
        return "maritime"
    if any(
        _blob_has_phrase(blob, k)
        for k in (
            "blizzard",
            "snowfall",
            "black ice",
            "weather radar",
            "road condition",
            "precipitation forecast",
        )
    ) and "factory" not in blob and "radiology" not in blob:
        return "weather"
    return "general"


def _humanize_phrase(text: str) -> str:
    out = re.sub(r"[_-]+", " ", str(text or "")).strip()
    out = re.sub(r"\s+", " ", out)
    return out


def _domain_native_tokens(topic: str, domain: Dict[str, Any], refs: List[Dict[str, Any]]) -> List[str]:
    raw_tokens = _dedupe(
        list(domain.get("exact_keyword_hits") or [])
        + list(domain.get("modality_labels") or [])
        + [str(ref.get("methodology_family") or "") for ref in refs[:5]]
        + [item for ref in refs[:5] for item in list(ref.get("deployment_signals") or [])[:2]],
        limit=16,
    )
    tokens = []
    for item in raw_tokens:
        clean = re.sub(r"[_-]+", " ", str(item or "")).strip()
        clean = re.sub(r"\s+", " ", clean)
        if clean and not any(bad in clean.lower() for bad in _FORBIDDEN_GAP_PHRASES):
            tokens.append(clean)
    topic_low = topic.lower()
    aviation = [
        "ADS-B trajectory streams",
        "runway occupancy dynamics",
        "airspace congestion propagation",
        "weather-aware rerouting",
        "ATC coordination",
        "multi-aircraft scheduling",
        "geospatial airspace topology",
        "dynamic airspace occupancy",
        "airport throughput optimization",
        "conflict-resolution latency",
    ]
    if any(k in topic_low for k in ("aviation", "airspace", "runway", "ads-b", "air traffic", "atc", "flight")):
        for item in aviation:
            if item not in tokens:
                tokens.append(item)
    out = _dedupe(tokens, limit=10)
    return [_humanize_phrase(x) for x in out if _humanize_phrase(x)]


def _anchor_citation(anchor_titles: Sequence[str]) -> str:
    if not anchor_titles:
        return "top-ranked studies"
    return "; ".join(anchor_titles[:3])


def _publication_gap_narrative(profile: str, topic: str, anchor_titles: Sequence[str]) -> Dict[str, str]:
    anchors = _anchor_citation(anchor_titles)
    if profile == "aviation":
        return {
            "current_systems": (
                f"Current systems for {topic} primarily optimize isolated trajectory prediction accuracy under controlled benchmarks, "
                "but remain unstable in operational aviation settings with dynamic airspace changes and high-density airport traffic."
            ),
            "where_fail": (
                "Systems fail during weather-driven rerouting, runway scheduling conflicts, congestion propagation across connected airports, "
                "and conflict-resolution delays under high traffic density."
            ),
            "why_fail": (
                "Root causes include insufficient geospatial trajectory reasoning, weak uncertainty calibration, poor temporal adaptation, "
                "and inadequate modeling of multi-aircraft dependency interactions."
            ),
            "consequences": (
                "Operationally, these failures cause cascading airport congestion, delayed runway allocation, reduced throughput, "
                "fuel inefficiency, and delayed ATC decision-making during disruption."
            ),
            "scientific": (
                "Scientific bottlenecks remain weak OOD robustness, unstable uncertainty calibration, limited temporal adaptation, "
                "and poor scalability under dynamic traffic regimes."
            ),
            "deployment": (
                "Deployment is constrained by low-latency ATC coordination, real-time multi-airport synchronization, "
                "weather-aware routing updates, and large-scale operational reliability requirements."
            ),
            "literature": (
                f"Literature ({anchors}) improves isolated prediction components, but does not resolve robust congestion forecasting, "
                "cross-airport coordination, real-time adaptation, and deployment-stable uncertainty handling together."
            ),
            "framework": (
                "A next-generation aviation framework is required that jointly models ADS-B trajectory behavior, geospatial airspace topology, "
                "runway occupancy dynamics, weather-aware rerouting interactions, and multi-aircraft coordination dependencies while supporting "
                "calibrated decision-making and stable real-time congestion forecasting."
            ),
        }
    if profile == "industrial":
        return {
            "current_systems": (
                f"Current systems for {topic} optimize frame-level detection accuracy for PPE and hazard cues, "
                "but remain brittle on factory floors with occlusion, lighting shifts, and heterogeneous camera layouts."
            ),
            "where_fail": (
                "Systems fail under real-time edge constraints when workers move through occluded zones, PPE states change rapidly, "
                "and hazard events propagate across overlapping camera views."
            ),
            "why_fail": (
                "Failures are driven by weak spatial reasoning under occlusion, unstable temporal consistency across video streams, "
                "and insufficient calibration for rare violation regimes in noisy CCTV conditions."
            ),
            "consequences": (
                "Operationally, missed detections delay hazard escalation, increase injury exposure, reduce line throughput, "
                "and disrupt OSHA-aligned safety workflows."
            ),
            "scientific": (
                "Core weaknesses include weak OOD robustness on rare violations, poor uncertainty calibration for borderline cases, "
                "and limited cross-camera temporal synchronization under distribution shift."
            ),
            "deployment": (
                "Deployment is constrained by sub-200ms edge inference budgets, GPU memory limits, intermittent network backhaul, "
                "and reliability requirements for continuous shift-long monitoring."
            ),
            "literature": (
                f"Literature ({anchors}) improves detection accuracy in curated settings, but does not close the gap between benchmark PPE scores "
                "and stable hazard prevention in high-risk, multi-camera factory operations."
            ),
            "framework": (
                "A next-generation industrial safety framework is required that jointly models PPE compliance state, worker motion context, "
                "hazard proximity dynamics, and multi-camera temporal evidence while supporting calibrated escalation and edge-stable real-time inference."
            ),
        }
    if profile == "cyber":
        return {
            "current_systems": (
                f"Current systems for {topic} optimize alert generation from isolated telemetry channels, "
                "but remain unstable when correlating multi-stage attacks across EDR, network flow, and analyst triage workflows."
            ),
            "where_fail": (
                "Systems fail under enterprise-scale load when attack chains span hosts, identities, and time windows, "
                "producing alert fatigue, missed lateral movement, and delayed containment decisions."
            ),
            "why_fail": (
                "Root causes include weak graph-based attack propagation modeling, poor calibration under adversarial drift, "
                "and insufficient synchronization between detection latency budgets and analyst investigation loops."
            ),
            "consequences": (
                "Operationally, these failures increase mean time to containment, amplify false-positive triage load, "
                "and elevate breach risk during cross-site campaigns."
            ),
            "scientific": (
                "Scientific bottlenecks remain weak OOD detection of novel TTPs, unstable uncertainty ranking for analyst queues, "
                "and limited generalization across heterogeneous enterprise telemetry schemas."
            ),
            "deployment": (
                "Deployment is constrained by sub-minute alert latency, cross-site data residency rules, "
                "stream-processing throughput limits, and 24/7 SOC reliability requirements."
            ),
            "literature": (
                f"Literature ({anchors}) improves channel-specific detection, but does not provide unified, deployment-stable reasoning "
                "across EDR, network telemetry, and analyst workflows under real SOC operating conditions."
            ),
            "framework": (
                "A next-generation SOC intelligence framework is required that jointly models EDR behavior, network-flow dependencies, "
                "MITRE-aligned attack progression, and analyst triage state while supporting calibrated alert prioritization "
                "and low-latency enterprise deployment."
            ),
        }
    if profile == "medical_imaging":
        return {
            "current_systems": (
                f"Current systems for {topic} optimize lesion-level metrics on curated imaging cohorts, "
                "but degrade when applied across scanners, institutions, and acquisition protocols."
            ),
            "where_fail": (
                "Systems fail under clinical workload when acquisition variability, annotation noise, and rare pathology prevalence "
                "destabilize model confidence and decision support."
            ),
            "why_fail": (
                "Failures stem from weak domain-shift adaptation, insufficient spatial reasoning for subtle findings, "
                "and limited uncertainty calibration for clinician-facing thresholds."
            ),
            "consequences": (
                "Clinically, this increases false callbacks, delays diagnostic confidence, and raises risk in high-stakes screening pathways."
            ),
            "scientific": (
                "Key bottlenecks are OOD robustness across sites, unstable calibration under class imbalance, "
                "and weak reproducibility across longitudinal evaluation protocols."
            ),
            "deployment": (
                "Deployment is constrained by inference latency in clinical workflows, integration with PACS/RIS systems, "
                "and regulatory-grade auditability requirements."
            ),
            "literature": (
                f"Literature ({anchors}) improves benchmark segmentation or classification, but does not ensure institution-stable "
                "performance with calibrated clinician decision support."
            ),
            "framework": (
                "A next-generation clinical imaging framework is required that jointly models acquisition variability, spatial lesion context, "
                "calibrated reporting, and multi-site validation while preserving deployment-safe clinical workflow integration."
            ),
        }
    return {
        "current_systems": (
            f"Current systems for {topic} optimize benchmark-centric accuracy, "
            "but destabilize when workload intensity, infrastructure coupling, and field operating conditions shift."
        ),
        "where_fail": (
            "Systems fail under runtime stress when latency budgets tighten, telemetry distributions shift, "
            "and cross-component dependencies amplify localized prediction errors."
        ),
        "why_fail": (
            "Root causes include weak uncertainty calibration, limited structural adaptation to regime change, "
            "and insufficient modeling of cascading failure under dynamic field conditions."
        ),
        "consequences": (
            "Operationally, this causes throughput degradation, coordination breakdown, reliability loss, "
            "and amplified risk during high-load operating periods."
        ),
        "scientific": (
            "Scientific bottlenecks remain weak OOD robustness, unstable generalization, limited scalability, "
            "and insufficient synchronization stability under non-stationary conditions."
        ),
        "deployment": (
            "Deployment is constrained by real-time latency requirements, distributed infrastructure limits, "
            "hardware scaling boundaries, and operational reliability targets in production environments."
        ),
        "literature": (
            f"Literature ({anchors}) improves isolated task performance, but does not resolve combined deployment robustness, "
            "scalability under stress, and calibrated operational decision quality."
        ),
        "framework": (
            f"A next-generation {topic} framework is required that jointly models operational physics, "
            "infrastructure topology, calibrated decision policies, and scalable field adaptation under production constraints."
        ),
    }


def _format_gap_summary(sections: Dict[str, str]) -> str:
    return "\n".join(
        [
            f"1) Current systems: {sections['current_systems']}",
            f"2) Where systems fail: {sections['where_fail']}",
            f"3) Why failure happens: {sections['why_fail']}",
            f"4) Operational consequences: {sections['consequences']}",
            f"5) Scientific weakness: {sections['scientific']}",
            f"6) Deployment limitation: {sections['deployment']}",
            f"7) Literature insufficiency: {sections['literature']}",
            f"8) Required framework: {sections['framework']}",
        ]
    ).strip()


def _gap_prose_paragraphs(paragraphs: Sequence[str], *, char_limit: int = 3400) -> str:
    blocks: List[str] = []
    for paragraph in paragraphs:
        cleaned = re.sub(r"\s+", " ", str(paragraph or "")).strip()
        if not cleaned:
            continue
        if len(cleaned) > 1100:
            cleaned = cleaned[:1097].rstrip() + "..."
        blocks.append(cleaned)
    text = "\n\n".join(blocks)
    if len(text) <= char_limit:
        return text
    return text[: char_limit - 3].rstrip() + "..."


def _primary_anchor(anchor_titles: Sequence[str]) -> str:
    return _clean(anchor_titles[0], limit=180) if anchor_titles else ""


def _secondary_anchor(anchor_titles: Sequence[str]) -> str:
    return _clean(anchor_titles[1], limit=180) if len(anchor_titles) > 1 else ""


def _synthesize_human_gap_prose(profile: str, topic: str, sections: Dict[str, str], anchor_titles: Sequence[str]) -> str:
    primary = _primary_anchor(anchor_titles)
    secondary = _secondary_anchor(anchor_titles)
    if profile == "aviation":
        lit_a = (
            f"In particular, {primary} sharpens runway-occupancy modeling under controlled conditions, "
            "but the evidence still treats congestion diffusion and controller-facing decision latency as secondary concerns."
            if primary
            else "Existing studies sharpen runway-occupancy modeling under controlled conditions, yet congestion diffusion and controller-facing decision latency remain secondary concerns."
        )
        lit_b = (
            f"Complementary work such as {secondary} reinforces feature-level gains without closing cross-airport coordination under weather-driven regime change."
            if secondary
            else ""
        )
        return _gap_prose_paragraphs(
            [
                f"Trajectory-centric decision support for {topic} has matured in benchmark settings where labels, traffic mixes, and controller interventions are stabilized. "
                "Once the same models are exposed to live airspace topology—where runway occupancy dynamics, geospatial routing dependencies, and ATC coordination loops shift together—the performance envelope narrows quickly. "
                "The practical tension is not raw predictive error alone; it is whether inference remains trustworthy while rerouting pressure, queue buildup, and multi-aircraft coupling evolve faster than the control loop can absorb.",
                "Operational failure modes propagate as chain reactions rather than isolated misses. "
                "A localized runway conflict can seed scheduling friction that travels across connected airports, stretching conflict-resolution latency and depressing throughput long before traffic is re-sequenced into a stable state. "
                "Behind that behavior sits a coupled scientific limit: geospatial trajectory propagation is under-specified, uncertainty calibration drifts in rare-regime traffic, and temporal adaptation lags when dependency structure changes mid-operation. "
                "Low-latency ATC coordination, synchronized multi-airport updates, and weather-front adaptation then act as binding constraints—when latency and synchronization budgets are exceeded, decision quality decays nonlinearly and risk accumulates across the stream.",
                " ".join(
                    part
                    for part in [
                        lit_a,
                        lit_b,
                        "Across the literature, gains are most visible on isolated prediction tasks; what remains comparatively under-tested is joint behavior under dynamic coordination stress, heterogeneous airport regimes, and rerouting interactions evaluated at network scale.",
                    ]
                    if part
                ),
                "The open design space is an aviation intelligence architecture that treats ADS-B trajectory behavior, airspace topology, runway occupancy, weather-aware routing, and multi-aircraft coordination as one coupled inference problem. "
                "Such a system needs calibrated delay and queue-risk estimates that remain stable under live traffic load, rather than post-hoc correction after congestion has propagated.",
            ]
        )
    if profile == "industrial":
        lit_a = (
            f"For example, {primary} reports strong detection performance in curated vision settings, "
            "yet the evaluation logic rarely stresses multi-camera disagreement, shift-long drift, or escalation timing under real supervision load."
            if primary
            else "Published evaluations report strong detection performance in curated vision settings, yet rarely stress multi-camera disagreement, shift-long drift, or escalation timing under real supervision load."
        )
        lit_b = (
            f"Related studies (e.g., {secondary}) extend accuracy on benchmark clips but provide limited evidence that hazard prevention remains reliable when floor geometry, worker density, and camera parallax change together."
            if secondary
            else ""
        )
        return _gap_prose_paragraphs(
            [
                f"Vision-based safety analytics for {topic} are now capable of high frame-level scores when scenes are well lit, well framed, and close to training distributions. "
                "On active factory floors, however, the control problem is inherently distributed: PPE state transitions, hazard-zone proximity, and cross-camera synchronization must be resolved continuously, not episodically. "
                "What breaks first is not average accuracy; it is consistency of evidence when operators, occlusions, and line tempo jointly perturb the sensing graph.",
                "An occlusion in one view can desynchronize overlapping evidence streams, delay hazard escalation, and produce false confidence nearby—reducing throughput and widening exposure before human supervisors can intervene. "
                "The technical root is equally distributed: occlusion-aware spatial reasoning is brittle, temporal consistency across streams is unstable, and calibration for rare violations collapses under CCTV noise and lighting shift. "
                "Edge execution compounds the issue; sub-200ms inference budgets, GPU memory ceilings, intermittent backhaul, and uptime requirements mean that models tuned offline often cannot adapt quickly enough when floor dynamics accelerate.",
                " ".join(
                    part
                    for part in [
                        lit_a,
                        lit_b,
                        "Taken together, the literature improves isolated benchmark accuracy more convincingly than it validates end-to-end hazard prevention in multi-site, multi-camera industrial environments.",
                    ]
                    if part
                ),
                "A defensible next architecture would treat PPE compliance state, worker motion context, hazard proximity, and temporal evidence fusion as co-dependent signals within a calibrated escalation policy. "
                "The design goal is not another detector, but a floor-coordinated safety loop that remains dependable under edge constraints and realistic factory coordination demands.",
            ]
        )
    if profile == "cyber":
        lit_a = (
            f"{primary} illustrates how modern platforms can raise detection sensitivity on enterprise telemetry, "
            "though end-to-end attack-chain behavior and analyst-queue stability are still evaluated too narrowly."
            if primary
            else "Modern platforms can raise detection sensitivity on enterprise telemetry, though end-to-end attack-chain behavior and analyst-queue stability are still evaluated too narrowly."
        )
        lit_b = (
            f"Work along the lines of {secondary} further shows channel-specific gains, while cross-schema generalization and live SOC triage constraints remain open."
            if secondary
            else ""
        )
        return _gap_prose_paragraphs(
            [
                f"SOC analytics for {topic} now ingest EDR, flow, and identity telemetry at scale, yet the operational question is whether correlation remains decision-grade when dwell time stretches and MITRE ATT&CK progression spans multiple control planes. "
                "In practice, early signals that appear low risk in isolation can compound into campaign-level exposure; triage queues saturate, lateral movement windows widen, and containment actions arrive after coordination quality has already degraded.",
                "The failure mechanism is systems-level. "
                "Graph-based telemetry fusion is often too shallow to preserve attack-path continuity, calibration drifts under adversarial change, and detection-to-investigation latency budgets are misaligned with how analysts actually clear queues under sustained load. "
                "Sub-minute alert requirements, cross-site residency, stream throughput limits, and 24/7 reliability further tighten the design space, forcing trade-offs between freshness, fidelity, and auditability that many pipelines only partially satisfy.",
                " ".join(
                    part
                    for part in [
                        lit_a,
                        lit_b,
                        "What the evidence collectively suggests is stronger channel-level performance than unified, deployment-stable reasoning across EDR, network telemetry, and analyst workflow under realistic enterprise conditions.",
                    ]
                    if part
                ),
                "Closing the gap likely requires a SOC intelligence stack that unifies EDR behavior, network-flow dependencies, MITRE-aligned progression modeling, and triage state into one calibrated prioritization loop. "
                "The emphasis should be on scalable, auditable stability as telemetry schemas and attack campaigns evolve—not on incremental alert volume.",
            ]
        )
    if profile == "medical_imaging":
        lit_a = (
            f"Studies such as {primary} demonstrate strong lesion-level metrics on curated cohorts, "
            "but evaluation protocols seldom stress institution shift, reader variability, or longitudinal screening drift."
            if primary
            else "Studies demonstrate strong lesion-level metrics on curated cohorts, but evaluation protocols seldom stress institution shift, reader variability, or longitudinal screening drift."
        )
        lit_b = (
            f"Follow-on work (e.g., {secondary}) extends architectural novelty while leaving deployment validation across scanner fleets and clinical workflow timing comparatively thin."
            if secondary
            else ""
        )
        return _gap_prose_paragraphs(
            [
                f"Clinical AI for {topic} has progressed where acquisition parameters, annotation density, and reader protocols are stabilized. "
                "In live radiology pathways, however, the inference problem is coupled to workflow tempo: lesion conspicuity changes with scanner generation, breast density mix, and compression technique, "
                "while radiologist triage depends on calibrated confidence rather than ranking scores alone. "
                "The limiting factor is therefore not only sensitivity on benchmark sets, but whether model behavior remains stable as institutional priors and prevalence shift across sites.",
                "Failure propagation is clinical and operational. "
                "A miscalibrated boundary case can increase false callbacks, extend reading queues, and defer confident diagnosis in screening programs that must balance throughput with safety. "
                "Technically, the gap is driven by weak domain-shift adaptation, insufficient spatial reasoning for subtle findings, and uncertainty estimates that do not remain reliable when class imbalance and acquisition noise co-occur. "
                "Deployment tightens the loop further—PACS/RIS integration, inference latency in reading sessions, auditability requirements, and regulatory traceability mean that models validated offline can still degrade when runtime conditions diverge from training assumptions.",
                " ".join(
                    part
                    for part in [
                        lit_a,
                        lit_b,
                        "Collectively, the literature advances benchmark performance more convincingly than it establishes institution-stable, clinician-trustworthy behavior under realistic screening volume and quality-assurance constraints.",
                    ]
                    if part
                ),
                "A credible research direction is a clinical imaging stack that couples acquisition-aware representation learning, spatial lesion context, and uncertainty-calibrated reporting within multi-site validation and workflow-integrated deployment. "
                "The objective is dependable decision support under evolving scanner ecosystems—not incremental leaderboard gains on isolated datasets.",
            ]
        )
    if profile == "forecasting":
        lit_a = (
            f"{primary} improves horizon accuracy under stationary evaluation, yet rare-regime and seasonality-shift behavior remains under-characterized."
            if primary
            else "Horizon accuracy improves under stationary evaluation, yet rare-regime and seasonality-shift behavior remains under-characterized."
        )
        lit_b = (
            f"Complementary results in {secondary} highlight model flexibility without fully resolving leakage, covariate drift, or operational forecast stability."
            if secondary
            else ""
        )
        return _gap_prose_paragraphs(
            [
                f"Forecasting systems for {topic} are strongest when historical structure is stable and exogenous shocks are mild. "
                "When seasonality evolves, covariates drift, and decision horizons shorten under operational pressure, error growth is often nonlinear rather than gradual. "
                "The core systems question is whether predictions remain decision-grade as synchronization lag, data latency, and regime change accumulate across the planning loop.",
                "Localized forecast error can propagate through downstream scheduling and resource allocation: inventory buffers inflate, service levels oscillate, and coordination policies overreact to short-horizon noise. "
                "Scientifically, the bottleneck is coupled—temporal adaptation lags, uncertainty intervals are miscalibrated under shift, and dependency structure across series is under-modeled. "
                "Distributed deployment adds friction through ingest delays, retraining cadence limits, and compute constraints that prevent rapid model refresh when dynamics change.",
                " ".join(
                    part
                    for part in [
                        lit_a,
                        lit_b,
                        "Across studies, gains are most consistent on held-out test windows; what remains comparatively weak is robustness under structural breaks, operational latency constraints, and multi-horizon decision coupling.",
                    ]
                    if part
                ),
                "The open direction is an forecasting architecture that unifies regime-aware temporal modeling, uncertainty-calibrated horizons, and deployment-synchronized adaptation so predictions remain stable as real-world conditions evolve.",
            ]
        )
    return _gap_prose_paragraphs(
        [
            sections.get("current_systems", ""),
            sections.get("where_fail", ""),
            "As load increases, localized errors propagate through coordination dependencies, tightening latency budgets and reducing reliability before operators can re-stabilize execution.",
            sections.get("why_fail", ""),
            sections.get("scientific", ""),
            sections.get("deployment", ""),
            sections.get("literature", ""),
            sections.get("framework", ""),
        ]
    )


def _gap_summary_is_valid(summary: str) -> bool:
    low = summary.lower()
    if any(token in low for token in _FORBIDDEN_GAP_PHRASES):
        return False
    if _GENERIC_TAXONOMY_RE.search(summary):
        return False
    if re.search(r"^\s*1\)\s*current systems", low):
        return False
    if "partial gains" in low:
        return False
    return True


def build_research_gap_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    gap_intelligence = result.get("gap_intelligence") or {}
    topic = str(result.get("topic") or "")
    deployment = result.get("deployment_family_lock") or {}
    benchmark = result.get("benchmark_family_lock") or {}
    domain = result.get("domain_intelligence") or {}
    refs = list(result.get("ranked_references") or result.get("literature_references") or [])[:10]

    current_limitation = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("unresolved_scientific_bottlenecks") or [""])[:1] or [""])[0],
        result.get("gap_dossier"),
        fallback=f"Current evidence for {topic} still leaves mission-critical weaknesses unresolved.",
    ), limit=2, char_limit=320)
    operational_consequence = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("operational_instability") or [""])[:1] or [""])[0],
        ((gap_intelligence.get("deployment_weaknesses") or [""])[:1] or [""])[0],
        fallback="Operational adoption remains risky because failure handling and service reliability are not yet fully specified.",
    ), limit=2, char_limit=320)
    scientific_weakness = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("robustness_weaknesses") or [""])[:1] or [""])[0],
        ((gap_intelligence.get("reproducibility_gaps") or [""])[:1] or [""])[0],
        fallback="The literature base does not yet converge on a robust, reproducible methodology for the mission.",
    ), limit=2, char_limit=320)
    deployment_impact = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("deployment_weaknesses") or [""])[:1] or [""])[0],
        _clean(deployment.get("family") or deployment.get("deployment_family")),
        fallback="Deployment-readiness remains constrained by field integration and maintenance uncertainty.",
    ), limit=2, char_limit=320)
    unresolved_challenge = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("literature_contradictions") or [""])[:1] or [""])[0],
        ((gap_intelligence.get("benchmark_limitations") or [""])[:1] or [""])[0],
        fallback="Existing studies do not yet close the gap between benchmark performance and mission-grade deployment realism.",
    ), limit=2, char_limit=320)

    current_limitation = _sanitize_gap_text(current_limitation) or f"Current systems for {topic} remain brittle under mission workload changes."
    operational_consequence = _sanitize_gap_text(operational_consequence) or "Failure cascades drive service delays, throughput degradation, and unstable operator coordination."
    scientific_weakness = _sanitize_gap_text(scientific_weakness) or "Uncertainty calibration, OOD robustness, and temporal adaptation remain insufficient."
    deployment_impact = re.sub(r"[_-]+", " ", _sanitize_gap_text(deployment_impact) or "").strip()
    deployment_impact = deployment_impact or "Runtime behavior degrades under production latency, compute, and communication constraints."
    unresolved_challenge = _sanitize_gap_text(unresolved_challenge) or "Literature evidence remains fragmented across benchmarks and does not provide deployment-valid closure."

    literature_failure_evidence = _dedupe(
        list(gap_intelligence.get("literature_contradictions") or [])
        + list(gap_intelligence.get("benchmark_limitations") or [])
        + list(gap_intelligence.get("reproducibility_gaps") or []),
        limit=6,
    )
    severity = min(
        1.0,
        (
            len(list(gap_intelligence.get("deployment_weaknesses") or []))
            + len(list(gap_intelligence.get("benchmark_limitations") or []))
            + len(list(gap_intelligence.get("literature_contradictions") or []))
            + len(list(gap_intelligence.get("robustness_weaknesses") or []))
        )
        / 12.0,
    )
    anchor_titles = _dedupe([str(ref.get("title") or "") for ref in refs], limit=3)
    profile = _resolve_gap_domain_profile(topic, domain)
    sections = _publication_gap_narrative(profile, topic, anchor_titles)
    summary = _synthesize_human_gap_prose(profile, topic, sections, anchor_titles)
    if not _gap_summary_is_valid(summary):
        sections = _publication_gap_narrative("general", topic, anchor_titles)
        summary = _synthesize_human_gap_prose("general", topic, sections, anchor_titles)
    summary = re.sub(r"_+", " ", summary)
    summary = "\n\n".join(
        re.sub(r"[ \t]+", " ", part).strip() for part in summary.split("\n\n") if str(part).strip()
    ).strip()
    current_limitation = sections["where_fail"]
    operational_consequence = sections["consequences"]
    scientific_weakness = sections["scientific"]
    deployment_impact = sections["deployment"]
    unresolved_challenge = sections["literature"]
    return {
        "current_limitation": current_limitation,
        "operational_consequence": operational_consequence,
        "scientific_weakness": scientific_weakness,
        "deployment_impact": deployment_impact,
        "unresolved_challenge": unresolved_challenge,
        "literature_failure_evidence": literature_failure_evidence,
        "benchmark_limitations": _dedupe(gap_intelligence.get("benchmark_limitations") or [], limit=5),
        "severity_score": round(severity, 3),
        "summary": summary,
        "visual_emphasis": "critical" if severity >= 0.66 else "elevated" if severity >= 0.4 else "moderate",
    }


_METHODOLOGY_STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "into",
    "under",
    "across",
    "using",
    "based",
    "system",
    "systems",
    "framework",
    "analysis",
    "intelligence",
    "research",
    "study",
    "current",
    "existing",
    "approach",
    "approaches",
    "method",
    "methods",
    "fail",
    "fails",
    "failed",
    "remain",
    "remains",
    "limited",
    "weak",
    "weakness",
}

_UPPER_METHOD_TOKENS = {"ai", "ml", "mri", "ct", "eeg", "ecg", "soc", "ids", "ips", "edr", "xdr", "pmu", "scada", "nlp", "rl"}


def _humanize_label(text: Any) -> str:
    cleaned = re.sub(r"[_-]+", " ", str(text or "")).strip()
    if not cleaned:
        return ""
    return re.sub(r"\s+", " ", cleaned).strip().title()


def _focus_phrase(*texts: Any, fallback: str = "Mission", max_words: int = 4) -> str:
    words: List[str] = []
    seen = set()
    for text in texts:
        for token in re.findall(r"[a-zA-Z0-9][a-zA-Z0-9+-]*", str(text or "")):
            key = token.lower()
            if len(key) < 3 or key in _METHODOLOGY_STOPWORDS or key in seen:
                continue
            seen.add(key)
            words.append(token.upper() if key in _UPPER_METHOD_TOKENS else token.capitalize())
            if len(words) >= max_words:
                return " ".join(words)
    return fallback


def _context_snippet(*values: Any, fallback: str = "", limit: int = 180) -> str:
    for value in values:
        cleaned = _clean(value, limit=limit)
        if cleaned:
            return cleaned
    return fallback


def _contains_any(text: str, phrases: Iterable[str]) -> bool:
    lowered = str(text or "").lower()
    return any(str(phrase).lower() in lowered for phrase in phrases)


def _methodology_signal_map(
    topic: str,
    domain: Dict[str, Any],
    gap_contract: Dict[str, Any],
    benchmark_lock: Dict[str, Any],
    deployment_lock: Dict[str, Any],
    benchmark_intelligence: Dict[str, Any],
    environment_lock: Dict[str, Any],
    infra_lock: Dict[str, Any],
    refs: List[Dict[str, Any]],
    problem_statement: str,
) -> Dict[str, bool]:
    blob = " ".join(
        [
            topic,
            problem_statement,
            str(domain.get("scientific_domain") or ""),
            str(domain.get("subdomain") or ""),
            " ".join(list(domain.get("modality_labels") or [])[:8]),
            str(gap_contract.get("current_limitation") or ""),
            str(gap_contract.get("scientific_weakness") or ""),
            str(gap_contract.get("operational_consequence") or ""),
            str(gap_contract.get("unresolved_challenge") or ""),
            str(benchmark_lock.get("family") or ""),
            str(deployment_lock.get("family") or ""),
            " ".join(list(benchmark_intelligence.get("mandatory_baselines") or [])[:8]),
            " ".join(list(environment_lock.get("robustness_constraints") or [])[:8]),
            " ".join(list(infra_lock.get("assumptions") or [])[:8]),
            " ".join(
                [
                    str(ref.get("methodology_family") or ref.get("methodology") or "")
                    for ref in refs[:4]
                ]
            ),
        ]
    ).lower()
    modality_count = len(list(domain.get("modality_labels") or []))
    return {
        "temporal": _contains_any(blob, ("temporal", "time series", "stream", "streaming", "sequence", "trajectory", "forecast", "event", "longitudinal", "propagation", "telemetry")),
        "graph": _contains_any(blob, ("graph", "network", "node", "edge", "relational", "topology", "citation", "knowledge graph", "attack path", "propagation")),
        "multimodal": modality_count >= 3 or _contains_any(blob, ("multimodal", "fusion", "multi-sensor", "multi view", "cross-modal", "multichannel")),
        "spatial": _contains_any(blob, ("image", "video", "vision", "segmentation", "lesion", "mri", "ct", "ultrasound", "geospatial", "spatial", "localization")),
        "real_time": _contains_any(blob, ("latency", "real-time", "real time", "stream processing", "online", "p99", "throughput", "bounded response time")),
        "uncertainty": _contains_any(blob, ("uncertainty", "confidence", "calibration", "risk", "abstention", "diagnostic", "trust", "probability")),
        "human_review": _contains_any(blob, ("human", "review", "analyst", "operator", "clinician", "counsel", "triage", "escalation")),
        "governance": _contains_any(blob, ("regulatory", "compliance", "privacy", "audit", "traceability", "policy", "safety code")),
        "resource_limited": _contains_any(blob, ("memory", "power", "edge", "compute budget", "gpu", "device", "runtime", "throughput", "latency")),
        "generalization": _contains_any(blob, ("multi-site", "multisite", "cross-site", "site shift", "domain shift", "generalization", "ood", "out-of-distribution", "cross-jurisdiction", "cross-dataset")),
        "safety_critical": _contains_any(blob, ("clinical", "patient safety", "safety", "mission-critical", "incident response", "grid", "command", "security")),
        "control_loop": _contains_any(blob, ("control", "dispatch", "policy", "actuation", "closed loop", "controller", "decision support", "response workflow")),
    }


def _make_method_step(
    step_id: str,
    title: str,
    kind: str,
    subtitle: str,
    *,
    inputs: Iterable[str] = (),
    checks: Iterable[str] = (),
    outputs: Iterable[str] = (),
    rationale: str = "",
    failure_modes: Iterable[str] = (),
    literature_basis: Iterable[str] = (),
    validation_focus: Iterable[str] = (),
) -> Dict[str, Any]:
    return {
        "id": step_id,
        "title": _clean(title, limit=80),
        "kind": kind,
        "subtitle": _clean(subtitle, limit=480),
        "inputs": _dedupe(inputs, limit=5),
        "checks": _dedupe(checks, limit=5),
        "outputs": _dedupe(outputs, limit=4),
        "rationale": _clean(rationale or subtitle, limit=420),
        "failure_modes": _dedupe(failure_modes, limit=4),
        "literature_basis": _dedupe(literature_basis, limit=4),
        "validation_focus": _dedupe(validation_focus, limit=4),
    }


def _problem_native_methodology_steps(
    family: str,
    topic: str,
    result: Dict[str, Any],
) -> Tuple[List[Dict[str, Any]], List[Tuple[str, str, str]]]:
    profile = resolve_domain_execution_profile(topic, result.get("ontology_lock"))
    domain = result.get("domain_intelligence") or {}
    gap_contract = result.get("research_gap_contract") or {}
    benchmark_lock = result.get("benchmark_family_lock") or {}
    deployment_lock = result.get("deployment_family_lock") or {}
    problem_lock = result.get("problem_statement_lock") or {}
    benchmark_intelligence = result.get("benchmark_intelligence") or {}
    environment_lock = result.get("operational_environment_lock") or {}
    infra_lock = result.get("infrastructure_assumptions_lock") or {}
    refs = list(result.get("ranked_references") or [])[:4]

    problem_statement = _context_snippet(problem_lock.get("statement"), topic, fallback=topic)
    current_limitation = _context_snippet(
        gap_contract.get("current_limitation"),
        result.get("gap_dossier"),
        fallback=f"Current evidence for {topic} remains insufficient.",
    )
    scientific_weakness = _context_snippet(
        gap_contract.get("scientific_weakness"),
        ((result.get("gap_intelligence") or {}).get("robustness_weaknesses") or [""])[0],
        fallback="Robustness, calibration, and reproducibility are not yet adequately resolved.",
    )
    operational_consequence = _context_snippet(
        gap_contract.get("operational_consequence"),
        gap_contract.get("deployment_impact"),
        fallback="Operational adoption remains risky without a reliable failure-handling path.",
    )
    unresolved_challenge = _context_snippet(
        gap_contract.get("unresolved_challenge"),
        fallback="Benchmark performance and field deployment realism remain disconnected.",
    )
    benchmark_family = _context_snippet(
        benchmark_lock.get("family"),
        profile.get("evaluation_family"),
        fallback=f"{family.replace('_', ' ')} benchmark suite",
    )
    deployment_family = _context_snippet(
        deployment_lock.get("family"),
        profile.get("deployment_family"),
        fallback="mission deployment workflow",
    )
    methodology_family = _context_snippet(
        profile.get("methodology_family"),
        domain.get("subdomain"),
        fallback="domain-native reasoning architecture",
    )

    problem_focus = _focus_phrase(problem_statement, topic, fallback=_humanize_label(domain.get("scientific_domain") or family))
    evidence_focus = _focus_phrase(
        domain.get("subdomain"),
        " ".join(list(domain.get("exact_keyword_hits") or [])[:6]),
        topic,
        fallback="Mission Evidence",
    )
    methodology_focus = _focus_phrase(methodology_family, domain.get("subdomain"), fallback="Domain Reasoning")
    benchmark_focus = _focus_phrase(
        benchmark_family,
        fallback="Benchmark",
    )
    deployment_focus = _focus_phrase(
        deployment_family,
        domain.get("application_domain"),
        fallback="Deployment",
    )
    robustness_focus = "Robustness And Calibration"
    uncertainty_focus = "Decision Policy"
    governance_focus = "Operational Oversight"
    recovery_focus = "Recovery"

    mandatory_baselines = _dedupe(benchmark_intelligence.get("mandatory_baselines") or [], limit=4)
    robustness_constraints = _dedupe(environment_lock.get("robustness_constraints") or [], limit=4)
    infra_assumptions = _dedupe(infra_lock.get("assumptions") or [], limit=4)
    anchor_methods = _dedupe(
        [str(ref.get("methodology_family") or ref.get("methodology") or "") for ref in refs],
        limit=3,
    )
    anchor_titles = _dedupe([str(ref.get("title") or "") for ref in refs], limit=2)
    signals = _methodology_signal_map(
        topic,
        domain,
        gap_contract,
        benchmark_lock,
        deployment_lock,
        benchmark_intelligence,
        environment_lock,
        infra_lock,
        refs,
        problem_statement,
    )

    graph_focus = _focus_phrase(domain.get("subdomain"), benchmark_family, fallback="Graph")
    temporal_focus = _focus_phrase(problem_statement, fallback="Temporal")
    fusion_focus = "Multimodal" if signals["multimodal"] else "Spatial"

    steps: List[Dict[str, Any]] = [
        _make_method_step(
            "problem_frame",
            f"{problem_focus} Problem Framing",
            "modeling",
            f"Formalize {problem_statement} as a {methodology_family.lower()} objective while directly targeting {current_limitation.lower()} and the unresolved challenge that {unresolved_challenge.lower()}.",
            inputs=[problem_focus, domain.get("scientific_domain"), topic],
            checks=[current_limitation, unresolved_challenge],
            outputs=[methodology_family, benchmark_family],
            rationale=f"The methodology starts by converting the mission text into an explicit research objective so later stages remain accountable to the stated scientific gap and benchmark context.",
            failure_modes=[current_limitation, unresolved_challenge],
            literature_basis=anchor_titles + anchor_methods[:2],
            validation_focus=mandatory_baselines[:2],
        ),
        _make_method_step(
            "evidence_protocol",
                f"{evidence_focus} Evidence Protocol",
            "data",
            f"Acquire and curate the mission evidence stack around {', '.join(list(domain.get('exact_keyword_hits') or [])[:4]) or topic}, preserving benchmark coverage, labeling fidelity, and failure cases exposed by the gap analysis.",
            inputs=list(domain.get("exact_keyword_hits") or []) + anchor_titles,
            checks=[current_limitation] + mandatory_baselines[:2],
            outputs=[evidence_focus, problem_focus],
            rationale=f"The evidence protocol is expanded to preserve the exact failure patterns the literature says are currently under-modeled.",
            failure_modes=[current_limitation, scientific_weakness],
            literature_basis=anchor_titles,
            validation_focus=mandatory_baselines[:2],
        ),
        _make_method_step(
            "measurement_design",
                f"{benchmark_focus} Measurement Design",
            "processing",
            f"Define annotation, segmentation, event, or outcome targets so the evidence protocol remains measurable under {benchmark_family.lower()} and does not hide the weakness that {scientific_weakness.lower()}.",
            inputs=[benchmark_family] + mandatory_baselines + list(domain.get("modality_labels") or [])[:2],
            checks=[scientific_weakness, current_limitation],
            outputs=[benchmark_focus, methodology_focus],
            rationale=f"Measurement design ensures the problem is scored with task-native targets instead of generic aggregate metrics that would obscure the real gap.",
            failure_modes=[scientific_weakness, unresolved_challenge],
            literature_basis=anchor_methods,
            validation_focus=[benchmark_family] + mandatory_baselines,
        ),
        _make_method_step(
            "representation_alignment",
                "Representation Alignment",
            "processing",
            f"Harmonize signals, schemas, and modality interactions so the pipeline preserves the problem structure in {problem_statement.lower()} under {deployment_family.lower()}.",
            inputs=list(domain.get("modality_labels") or []) + infra_assumptions,
            checks=robustness_constraints + infra_assumptions,
            outputs=[evidence_focus, deployment_focus],
            rationale=f"Representation alignment prevents the downstream model from collapsing important modality, temporal, or structural information needed by the deployment setting.",
            failure_modes=robustness_constraints + infra_assumptions,
            literature_basis=anchor_titles,
            validation_focus=robustness_constraints[:2],
        ),
        _make_method_step(
            "reasoning_design",
            f"{methodology_focus} Reasoning Design",
            "modeling",
            f"Design a {methodology_family.lower()} that closes {current_limitation.lower()} and is informed by anchor literature such as {', '.join(anchor_methods) or 'the strongest mission-aligned evidence'}.",
            inputs=[methodology_family] + anchor_methods + [problem_focus],
            checks=[scientific_weakness, unresolved_challenge],
            outputs=[methodology_focus, robustness_focus],
            rationale=f"This stage defines the central reasoning mechanism and ties it explicitly to the literature-backed methodology families most relevant to the problem.",
            failure_modes=[scientific_weakness, unresolved_challenge],
            literature_basis=anchor_titles + anchor_methods,
            validation_focus=mandatory_baselines[:2],
        ),
    ]
    if signals["graph"] or signals["temporal"] or signals["control_loop"]:
        specialization_title = (
            "Propagation Modeling"
            if signals["graph"] and signals["temporal"]
            else "Relational Modeling"
            if signals["graph"]
            else "Temporal Dynamics"
        )
        specialization_subtitle = (
            f"Model dependencies, propagation paths, and temporal evolution so the reasoning layer captures how {problem_statement.lower()} unfolds under mission conditions."
            if signals["graph"] or signals["temporal"]
            else f"Model the dynamic control structure required by {problem_statement.lower()}."
        )
        steps.append(
            _make_method_step(
                "structural_dynamics",
                specialization_title,
                "modeling",
                specialization_subtitle,
                inputs=[problem_statement] + anchor_methods,
                checks=robustness_constraints + [unresolved_challenge],
                outputs=[specialization_title, methodology_family],
                rationale=f"This specialization stage is activated because the text signals dynamic or dependency-heavy behavior that cannot be captured by a static predictor alone.",
                failure_modes=robustness_constraints + [unresolved_challenge],
                literature_basis=anchor_methods,
                validation_focus=mandatory_baselines[:2],
            )
        )
    if signals["multimodal"] or signals["spatial"]:
        steps.append(
            _make_method_step(
                "fusion_design",
                f"{fusion_focus} Fusion Design",
                "processing",
                f"Fuse complementary modalities and spatial cues from {', '.join(list(domain.get('modality_labels') or [])[:4]) or 'the mission evidence stack'} so decision quality does not depend on a single brittle signal source.",
                inputs=list(domain.get("modality_labels") or []) + list(domain.get("exact_keyword_hits") or [])[:2],
                checks=[scientific_weakness] + robustness_constraints[:2],
                outputs=[fusion_focus, evidence_focus],
                rationale=f"Fusion is introduced because the mission evidence indicates multiple informative modalities or spatial cues that should be reconciled before reasoning.",
                failure_modes=[scientific_weakness] + robustness_constraints[:2],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:2],
            )
        )
    steps.extend(
        [
            _make_method_step(
                "constraint_optimization",
                "Constraint-Aware Optimization",
                "modeling",
                f"Optimize the methodology under infrastructure and deployment constraints including {', '.join(infra_assumptions[:3]) or deployment_family}, while preventing the operational consequence that {operational_consequence.lower()}.",
                inputs=infra_assumptions + [deployment_family],
                checks=robustness_constraints + [operational_consequence],
                outputs=[deployment_focus, methodology_focus],
                rationale=f"The optimization stage enforces compute, latency, workflow, and reliability constraints so the proposal does not drift into an academically strong but operationally unusable design.",
                failure_modes=robustness_constraints + [operational_consequence],
                literature_basis=anchor_methods,
                validation_focus=infra_assumptions + robustness_constraints[:2],
            ),
            _make_method_step(
                "benchmark_protocol",
                "Benchmark And Stress-Test Protocol",
                "validation",
                f"Construct a benchmark plan around {benchmark_family.lower()} with mandatory baselines such as {', '.join(mandatory_baselines) or 'mission-native baselines'} so evaluation directly addresses the stated gap.",
                inputs=[benchmark_family] + mandatory_baselines,
                checks=mandatory_baselines + [unresolved_challenge],
                outputs=[benchmark_focus, benchmark_family],
                rationale=f"This benchmark protocol is explicitly gap-driven: it is designed to falsify weak claims under the baselines and stress conditions most relevant to the mission.",
                failure_modes=[unresolved_challenge] + mandatory_baselines,
                literature_basis=anchor_titles,
                validation_focus=[benchmark_family] + mandatory_baselines,
            ),
            _make_method_step(
                "ablation_protocol",
                "Ablation Protocol",
                "validation",
                f"Run controlled ablations over representation, reasoning, and constraint-handling choices so the contribution is attributable rather than a generic aggregation of components.",
                inputs=anchor_methods + [methodology_family, benchmark_family],
                checks=[current_limitation, scientific_weakness] + mandatory_baselines[:2],
                outputs=[methodology_focus, uncertainty_focus],
                rationale=f"Ablation is required to distinguish genuine methodological contribution from gains caused by data leakage, feature stacking, or benchmark artifacts.",
                failure_modes=[current_limitation, scientific_weakness],
                literature_basis=anchor_methods,
                validation_focus=mandatory_baselines[:2],
            ),
            _make_method_step(
                "robustness_calibration",
                robustness_focus,
                "validation",
                f"Stress test the system against {', '.join(robustness_constraints[:3]) or scientific_weakness.lower()} and quantify uncertainty where the literature still shows that {scientific_weakness.lower()}.",
                inputs=robustness_constraints + [scientific_weakness],
                checks=[scientific_weakness, current_limitation, unresolved_challenge],
                outputs=[robustness_focus, benchmark_focus],
                rationale=f"This stage directly targets the scientific weakness identified by the gap analysis, rather than treating robustness as an optional post-processing step.",
                failure_modes=[scientific_weakness, current_limitation, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints + mandatory_baselines[:1],
            ),
        ]
    )
    if signals["uncertainty"] or signals["safety_critical"]:
        steps.append(
            _make_method_step(
                "decision_policy",
                "Decision Policy And Escalation",
                "validation",
                f"Translate confidence, calibration, and abstention behavior into a decision policy that is safe under {deployment_family.lower()} and explicit about the residual risk that {operational_consequence.lower()}.",
                inputs=[deployment_family, scientific_weakness] + robustness_constraints[:2],
                checks=[operational_consequence, unresolved_challenge],
                outputs=[uncertainty_focus, deployment_focus],
                rationale=f"When the mission is safety-sensitive or uncertainty-laden, the model output must be converted into an explicit escalation policy rather than a raw score.",
                failure_modes=[operational_consequence, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:2],
            )
        )
    if signals["generalization"]:
        steps.append(
            _make_method_step(
                "transfer_validation",
                "Transfer Validation",
                "validation",
                f"Validate site, institution, environment, or regime transfer so the methodology demonstrates generalization beyond the narrow conditions criticized in the current literature.",
                inputs=robustness_constraints + list(domain.get("exact_keyword_hits") or [])[:2],
                checks=[scientific_weakness, unresolved_challenge],
                outputs=[robustness_focus, evidence_focus],
                rationale=f"Transfer validation is activated because the topic text or gap analysis indicates cross-site, cross-regime, or cross-jurisdiction deployment pressure.",
                failure_modes=[scientific_weakness, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:3],
            )
        )
    if signals["human_review"] or signals["governance"]:
        steps.append(
            _make_method_step(
                "oversight_traceability",
                "Operational Oversight And Traceability",
                "deployment",
                f"Embed analyst, operator, clinician, or reviewer checkpoints with traceable evidence paths so deployment remains auditable and recoverable under {deployment_family.lower()}.",
                inputs=[deployment_family] + anchor_titles + infra_assumptions[:2],
                checks=[operational_consequence, unresolved_challenge],
                outputs=[governance_focus, recovery_focus],
                rationale=f"This stage ensures the methodology remains human-governable when the deployment setting requires review, accountability, or post-hoc audit.",
                failure_modes=[operational_consequence, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=infra_assumptions[:2],
            )
        )
    steps.extend(
        [
            _make_method_step(
                "deployment_integration",
                f"{deployment_focus} Deployment Integration",
                "deployment",
                f"Integrate the methodology into {deployment_family.lower()} with explicit workflow, communication, and compute assumptions so the proposal remains deployment-feasible.",
                inputs=[deployment_family] + infra_assumptions,
                checks=[operational_consequence] + infra_assumptions[:2],
                outputs=[deployment_focus, governance_focus],
                rationale=f"The integration stage maps the research design into the actual deployment workflow and makes the operational assumptions visible.",
                failure_modes=[operational_consequence] + infra_assumptions[:2],
                literature_basis=anchor_titles,
                validation_focus=infra_assumptions + robustness_constraints[:1],
            ),
            _make_method_step(
                "recovery_audit",
                "Recovery Audit",
                "deployment",
                f"Define fallback, audit, and adaptation logic for the residual risk that {operational_consequence.lower()} while continuously monitoring the unresolved challenge that {unresolved_challenge.lower()}.",
                inputs=[operational_consequence, unresolved_challenge],
                checks=[unresolved_challenge, scientific_weakness] + anchor_titles,
                outputs=[recovery_focus, uncertainty_focus],
                rationale=f"The final stage formalizes what happens when the methodology fails so deployment realism includes recovery, monitoring, and corrective adaptation.",
                failure_modes=[operational_consequence, unresolved_challenge, scientific_weakness],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:2],
            ),
        ]
    )
    edges = [(steps[index]["id"], steps[index + 1]["id"], "next stage") for index in range(len(steps) - 1)]
    step_ids = {step["id"] for step in steps}
    if "structural_dynamics" in step_ids:
        edges.append(("reasoning_design", "structural_dynamics", "dependency modeling"))
        edges.append(("structural_dynamics", "constraint_optimization", "dynamic constraints"))
    if "fusion_design" in step_ids:
        edges.append(("representation_alignment", "fusion_design", "cross-modal fusion"))
        edges.append(("fusion_design", "constraint_optimization", "fusion constraints"))
    if "decision_policy" in step_ids:
        edges.append(("robustness_calibration", "decision_policy", "calibrated actions"))
        edges.append(("decision_policy", "deployment_integration", "runtime escalation"))
    if "oversight_traceability" in step_ids:
        edges.append(("benchmark_protocol", "oversight_traceability", "audit evidence"))
        edges.append(("oversight_traceability", "deployment_integration", "human review"))
    if "transfer_validation" in step_ids:
        edges.append(("benchmark_protocol", "transfer_validation", "cross-domain validation"))
        edges.append(("transfer_validation", "deployment_integration", "generalization gate"))
    edges = list(dict.fromkeys(edges))
    return steps, edges


def build_methodology_blueprint(result: Dict[str, Any]) -> Dict[str, Any]:
    topic = str(result.get("topic") or "")
    domain = result.get("domain_intelligence") or {}
    family = str(domain.get("canonical_family") or "unresolved_domain")
    plan = _clean(result.get("plan"), limit=600)
    benchmark_lock = result.get("benchmark_family_lock") or {}
    deployment_lock = result.get("deployment_family_lock") or {}
    gap_contract = result.get("research_gap_contract") or {}
    profile = resolve_domain_execution_profile(topic, result.get("ontology_lock"))
    refs = list(result.get("ranked_references") or [])[:18]
    steps, edge_defs = _problem_native_methodology_steps(family, topic, result)

    nodes: List[Dict[str, Any]] = []
    for index, step in enumerate(steps):
        nodes.append(
            {
                "id": step["id"],
                "title": step["title"],
                "subtitle": step["subtitle"],
                "kind": step["kind"],
                "order": index + 1,
                "inputs": _dedupe(
                    list(step.get("inputs") or [])
                    + list((result.get("problem_statement_lock") or {}).get("problem_tokens") or [])
                    + list((domain.get("exact_keyword_hits") or [])[:4]),
                    limit=6,
                ),
                "outputs": _dedupe(
                    list(step.get("outputs") or [])
                    + [
                        step["title"],
                        str((deployment_lock or {}).get("family") or ""),
                        str((benchmark_lock or {}).get("family") or ""),
                    ],
                    limit=4,
                ),
                "checks": _dedupe(
                    list(step.get("checks") or [])
                    + list((result.get("benchmark_intelligence") or {}).get("mandatory_baselines") or [])
                    + list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or []),
                    limit=5,
                ),
                "rationale": _clean(step.get("rationale"), limit=220),
                "failure_modes": _dedupe(step.get("failure_modes") or [], limit=4),
                "literature_basis": _dedupe(step.get("literature_basis") or [], limit=4),
                "validation_focus": _dedupe(step.get("validation_focus") or [], limit=4),
            }
        )
    edges = [{"source": src, "target": dst, "label": label} for src, dst, label in edge_defs]
    evaluation_checks = _dedupe(
        list((result.get("benchmark_intelligence") or {}).get("mandatory_baselines") or [])
        + list((benchmark_lock or {}).get("allowed_metrics") or []),
        limit=8,
    )
    deployment_touchpoints = _dedupe(
        list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or [])
        + list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or []),
        limit=8,
    )
    anchor_titles = _dedupe([str(ref.get("title") or "") for ref in refs], limit=4)
    design_principles = _dedupe(
        [
            str(profile.get("methodology_family") or ""),
            str(profile.get("scientific_domain") or ""),
            str(gap_contract.get("current_limitation") or ""),
            str(gap_contract.get("scientific_weakness") or ""),
            str(gap_contract.get("operational_consequence") or ""),
            str((benchmark_lock or {}).get("family") or ""),
            str((deployment_lock or {}).get("family") or ""),
        ],
        limit=8,
    )
    methodology_narrative = _clean(
        f"This blueprint is problem-native: it starts from {topic}, targets the gap that {str(gap_contract.get('current_limitation') or '').lower()}, "
        f"evaluates under {str((benchmark_lock or {}).get('family') or 'mission benchmarks').lower()}, and deploys through "
        f"{str((deployment_lock or {}).get('family') or 'the target workflow').lower()}.",
        limit=3200,
    )
    return {
        "title": f"{_clean(domain.get('scientific_domain') or topic, limit=120)} Methodology Blueprint",
        "diagram_title": f"{_clean(topic, limit=140)} Scientific Workflow",
        "family": family,
        "steps": nodes,
        "edges": edges,
        "evaluation_checks": evaluation_checks,
        "deployment_touchpoints": deployment_touchpoints,
        "review_nodes": [node["id"] for node in nodes if node["kind"] in {"validation", "deployment"}],
        "anchor_papers": anchor_titles,
        "plan_context": plan,
        "design_principles": design_principles,
        "methodology_narrative": methodology_narrative,
        "problem_trace": _dedupe(
            [
                str((result.get("problem_statement_lock") or {}).get("statement") or topic),
                str(gap_contract.get("current_limitation") or ""),
                str(gap_contract.get("scientific_weakness") or ""),
            ],
            limit=5,
        ),
        "constraint_trace": _dedupe(
            list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or [])
            + list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or []),
            limit=8,
        ),
        "literature_alignment": _dedupe(
            [str(ref.get("title") or "") for ref in refs[:4]]
            + [str(ref.get("methodology_family") or ref.get("methodology") or "") for ref in refs[:4]],
            limit=8,
        ),
    }


def build_literature_graph_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    topic = str(result.get("topic") or "")
    refs = list(result.get("ranked_references") or result.get("literature_references") or [])[:32]
    evidence_rows = {
        str(row.get("title") or "").strip().lower(): row
        for row in list((result.get("evidence_ledger") or {}).get("evidence_rows") or [])
        if str(row.get("title") or "").strip()
    }
    nodes: List[Dict[str, Any]] = [{"id": "mission", "type": "mission", "label": _clean(topic, limit=90)}]
    edges: List[Dict[str, Any]] = []
    clusters: Dict[str, str] = {}
    for index, ref in enumerate(refs, start=1):
        evidence_row = evidence_rows.get(str(ref.get("title") or "").strip().lower(), {})
        cluster = _first_nonempty(
            evidence_row.get("cluster_label"),
            ref.get("methodology_family"),
            ref.get("methodology"),
            ref.get("dominant_benchmark_family"),
            fallback="",
        )
        if not cluster:
            try:
                from orion_literature_cognition import extract_methodology_identity

                cluster = extract_methodology_identity(ref, topic, cluster_names=list(clusters.keys()))
            except ImportError:
                cluster = _clean(ref.get("title"), limit=60)
        cluster_id = clusters.setdefault(cluster, f"cluster-{len(clusters)+1}")
        if not any(node["id"] == cluster_id for node in nodes):
            nodes.append({"id": cluster_id, "type": "cluster", "label": _clean(cluster, limit=80)})
            edges.append({"source": "mission", "target": cluster_id, "type": "cluster-membership"})
        paper_id = f"paper-{index}"
        url = _first_nonempty(ref.get("url"), ref.get("doi_url"), ref.get("paper_url"))
        novelty_role = _first_nonempty(
            ref.get("novelty_role"),
            ref.get("benchmark_importance"),
            fallback="",
        )
        if not novelty_role:
            novelty_role = _paper_novelty(ref)
        nodes.append(
            {
                "id": paper_id,
                "type": "paper",
                "label": _clean(ref.get("title"), limit=110),
                "title": _clean(ref.get("title"), limit=180),
                "venue": _clean(ref.get("venue") or ref.get("journal"), limit=100),
                "publisher": _infer_publisher(ref),
                "url": url,
                "year": _safe_int(ref.get("year") or ref.get("published")),
                "citations": _safe_int(ref.get("citations")),
                "relevance_score": round(max(0.0, min(1.0, _safe_float(ref.get("relevance_score"), 0.0))), 3),
                "novelty_contribution": _paper_novelty(ref),
                "methodology": _first_nonempty(ref.get("methodology_family"), ref.get("methodology")),
                "limitations": _paper_limitations(ref),
                "benchmark_ecosystem": _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance")),
                "deployment_realism": _first_nonempty(
                    ", ".join(list(ref.get("deployment_signals") or [])[:3]),
                    _paper_deployment(ref),
                ),
                "scientific_contribution": _paper_contribution(ref),
                "cluster": cluster_id,
            }
        )
        edges.append({"source": cluster_id, "target": paper_id, "type": "paper-membership"})
    sorted_refs = sorted(
        [node for node in nodes if node.get("type") == "paper"],
        key=lambda node: (-_safe_int(node.get("citations")), -_safe_float(node.get("relevance_score"))),
    )
    for idx in range(len(sorted_refs) - 1):
        source = sorted_refs[idx]
        target = sorted_refs[idx + 1]
        if source.get("cluster") != target.get("cluster"):
            edges.append({"source": source["id"], "target": target["id"], "type": "cross-cluster-citation"})
    cluster_nodes = [node for node in nodes if node.get("type") == "cluster"]
    for idx in range(len(cluster_nodes) - 1):
        edges.append(
            {
                "source": cluster_nodes[idx]["id"],
                "target": cluster_nodes[idx + 1]["id"],
                "type": "methodology-evolution",
            }
        )
    year_groups: Dict[int, List[str]] = {}
    for node in sorted_refs:
        year = _safe_int(node.get("year"))
        if year > 0:
            year_groups.setdefault(year, []).append(str(node["id"]))
    years_sorted = sorted(year_groups.keys())
    for idx in range(len(years_sorted) - 1):
        prev_year, next_year = years_sorted[idx], years_sorted[idx + 1]
        if next_year - prev_year <= 6:
            edges.append(
                {
                    "source": year_groups[prev_year][0],
                    "target": year_groups[next_year][0],
                    "type": "temporal-lineage",
                    "label": f"{prev_year}→{next_year}",
                }
            )
    influence = sorted_refs[: min(8, len(sorted_refs))]
    for idx in range(len(influence) - 1):
        edges.append(
            {
                "source": influence[idx]["id"],
                "target": influence[idx + 1]["id"],
                "type": "citation-influence",
                "weight": round(_safe_float(influence[idx].get("citations")) / max(1.0, _safe_float(influence[idx + 1].get("citations"), 1.0)), 3),
            }
        )
    return {
        "nodes": nodes,
        "edges": edges,
        "cluster_count": len(clusters),
        "paper_count": len(refs),
        "layout_hints": {
            "scale_mode": "dynamic_corpus",
            "avoid_overlap": True,
            "show_methodology_evolution": True,
            "show_temporal_lineage": True,
            "show_citation_influence": True,
        },
    }


def build_domain_testing_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    topic = str(result.get("topic") or "")
    domain = result.get("domain_intelligence") or {}
    return {
        "input_text": topic,
        "resolved_family": str(domain.get("canonical_family") or ""),
        "resolved_scientific_domain": str(domain.get("scientific_domain") or ""),
        "routing_confidence": _safe_float(domain.get("routing_confidence"), 0.0),
        "routing_rationale": _clean(domain.get("routing_rationale"), limit=320),
        "top_family_candidates": list(domain.get("top_family_candidates") or [])[:5],
        "matched_aliases": list(domain.get("exact_keyword_hits") or [])[:8],
        "query_variants": list(domain.get("query_variants") or [])[:6],
        "blocked_families": list(domain.get("blocked_families") or [])[:5],
        "ambiguity_flag": bool(domain.get("ambiguity_flag")),
        "ambiguity_reason": _clean(domain.get("ambiguity_reason"), limit=220),
    }


def build_evidence_ledger_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    return build_evidence_ledger(
        topic=str(result.get("topic") or ""),
        ranked_refs=list(result.get("ranked_references") or result.get("literature_references") or []),
        literature_intelligence=result.get("literature_intelligence") or {},
        benchmark_intelligence=result.get("benchmark_intelligence") or {},
        gap_intelligence=result.get("gap_intelligence") or {},
        problem_statement_lock=result.get("problem_statement_lock") or {},
        operational_environment_lock=result.get("operational_environment_lock") or {},
        infrastructure_assumptions_lock=result.get("infrastructure_assumptions_lock") or {},
        benchmark_family_lock=result.get("benchmark_family_lock") or {},
        deployment_family_lock=result.get("deployment_family_lock") or {},
        report_id=str(((result.get("report_runtime") or {}) if isinstance(result.get("report_runtime"), dict) else {}).get("report_id") or ""),
    )


def build_literature_landscape_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    refs = list(result.get("ranked_references") or result.get("literature_references") or [])[:28]
    methodologies = _dedupe(
        [str(ref.get("methodology_family") or ref.get("methodology") or "") for ref in refs],
        limit=6,
    )
    benchmarks = _dedupe(
        [str(ref.get("dominant_benchmark_family") or ref.get("benchmark_importance") or "") for ref in refs],
        limit=6,
    )
    deployments = _dedupe(
        [", ".join(list(ref.get("deployment_signals") or [])[:2]) for ref in refs if list(ref.get("deployment_signals") or [])],
        limit=6,
    )
    recurring_limitations = _dedupe(
        [item for ref in refs for item in _paper_limitations(ref)],
        limit=8,
    )
    consensus_parts = [
        f"Dominant methodologies center on {', '.join(methodologies[:3])}." if methodologies else "",
        f"Benchmark ecosystems are concentrated around {', '.join(benchmarks[:3])}." if benchmarks else "",
        f"Deployment evidence most often references {', '.join(deployments[:3])}." if deployments else "",
    ]
    consensus = _dedupe_text_sentences(" ".join(part for part in consensus_parts if part).strip(), limit=3, char_limit=280)
    paper_analysis = [
        {
            "title": _clean(ref.get("title"), limit=160),
            "publisher": _infer_publisher(ref),
            "methodology": _first_nonempty(ref.get("methodology_family"), ref.get("methodology")),
            "novelty": _paper_novelty(ref),
            "limitations": _paper_limitations(ref),
            "benchmark_ecosystem": _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance")),
            "deployment_realism": _first_nonempty(", ".join(list(ref.get("deployment_signals") or [])[:3]), "Deployment detail remains limited."),
            "scientific_contribution": _paper_contribution(ref),
            "credibility_score": round(_safe_float(ref.get("credibility_score"), 0.0), 3),
        }
        for ref in refs[:5]
    ]
    methodology_gaps = _dedupe(
        [f"Methodological coverage remains thin around {item}." for item in recurring_limitations[:3]],
        limit=4,
    )
    deployment_gaps = _dedupe(
        [str(item) for item in recurring_limitations if "deployment" in str(item).lower() or "field" in str(item).lower()],
        limit=4,
    )
    benchmark_gaps = _dedupe(
        [str(item) for item in recurring_limitations if "benchmark" in str(item).lower() or "reproducibility" in str(item).lower()],
        limit=4,
    )
    coverage_summary = _clean(
        f"The retrieved corpus covers {len(methodologies)} major methodology families, {len(benchmarks)} benchmark ecosystems, "
        f"and {len(deployments)} deployment signal groups across the strongest ranked references.",
        limit=220,
    )
    return {
        "scientific_trends": [
            consensus_parts[0],
            consensus_parts[1],
        ],
        "dominant_methodologies": methodologies,
        "benchmark_evolution": benchmarks,
        "deployment_ecosystems": deployments,
        "operational_bottlenecks": recurring_limitations[:4],
        "literature_consensus": consensus,
        "unresolved_challenges": recurring_limitations[4:] or recurring_limitations[:3],
        "paper_analysis": paper_analysis,
        "methodology_gaps": methodology_gaps,
        "benchmark_gaps": benchmark_gaps,
        "deployment_gaps": deployment_gaps,
        "coverage_summary": coverage_summary,
    }


def build_dashboard_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    refs = list(result.get("ranked_references") or [])[:24]
    evaluation = result.get("evaluation") or {}
    literature_cred = 0.55
    if refs:
        literature_cred = sum(float(ref.get("credibility_score", 0.55) or 0.55) for ref in refs) / len(refs)
    deployment_ready = min(
        1.0,
        0.4
        + 0.1 * min(len(list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or [])), 4)
        + 0.1 * min(len(list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])), 3),
    )
    novelty = _score_from_breakdown(evaluation, "novelty_score", 0.62)
    feasibility = _score_from_breakdown(evaluation, "feasibility_score", 0.58)
    risk = min(
        1.0,
        max(
            0.1,
            len(list(result.get("research_pipeline_warnings") or [])) / 18.0,
            _safe_float(((result.get("research_gap_contract") or {}).get("severity_score")), 0.3),
        ),
    )
    kpis = [
        {"id": "novelty", "label": "Novelty Score", "value": round(novelty, 3)},
        {"id": "feasibility", "label": "Feasibility Score", "value": round(feasibility, 3)},
        {"id": "literature", "label": "Literature Credibility", "value": round(literature_cred, 3)},
        {"id": "deployment", "label": "Deployment Readiness", "value": round(deployment_ready, 3)},
        {"id": "risk", "label": "Scientific Risk Level", "value": round(risk, 3)},
    ]
    radar = [
        {"subject": "Novelty", "value": round(novelty, 3)},
        {"subject": "Feasibility", "value": round(feasibility, 3)},
        {"subject": "Credibility", "value": round(literature_cred, 3)},
        {"subject": "Deployment", "value": round(deployment_ready, 3)},
        {"subject": "Risk Control", "value": round(1.0 - risk, 3)},
    ]
    benchmark_mix = _dedupe(
        [
            str(ref.get("dominant_benchmark_family") or "")
            for ref in refs
            if str(ref.get("dominant_benchmark_family") or "").strip()
        ],
        limit=6,
    )
    benchmark_bars = [
        {"name": name, "value": round(max(0.2, 1.0 - (idx * 0.1)), 3)}
        for idx, name in enumerate(benchmark_mix)
    ]
    blueprint = result.get("methodology_blueprint") or {}
    blueprint_steps = list(blueprint.get("steps") or [])
    blueprint_edges = list(blueprint.get("edges") or [])
    kind_diversity = len({str(step.get("kind") or "") for step in blueprint_steps if str(step.get("kind") or "").strip()})
    methodology_complexity = min(
        1.0,
        (
            len(blueprint_steps) / 14.0
            + len(blueprint_edges) / 24.0
            + kind_diversity / 10.0
            + len(list(blueprint.get("review_nodes") or [])) / 12.0
        )
        / 2.2,
    )
    return {
        "kpis": kpis,
        "radar": radar,
        "benchmark_bars": benchmark_bars,
        "methodology_complexity": methodology_complexity,
        "gap_heatmap": [
            {
                "label": label.replace("_", " ").title(),
                "value": min(1.0, len(list((result.get("gap_intelligence") or {}).get(label) or [])) / 4.0),
            }
            for label in (
                "benchmark_limitations",
                "deployment_weaknesses",
                "robustness_weaknesses",
                "literature_contradictions",
            )
        ],
    }


def build_overview_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    domain = result.get("domain_intelligence") or {}
    gap_contract = result.get("research_gap_contract") or {}
    goals = result.get("goals")
    goal_items: List[str] = []
    if isinstance(goals, str) and goals.strip():
        goal_items.append(_clean(goals, limit=220))
    elif isinstance(goals, list):
        goal_items.extend(_dedupe([str(item) for item in goals], limit=4))
    goal_items.extend(list(gap_contract.get("benchmark_limitations") or [])[:2])
    return {
        "topic": _clean(result.get("topic"), limit=220),
        "problem_statement": _clean(((result.get("problem_statement_lock") or {}).get("statement") or result.get("mission")), limit=420),
        "domain_classification": {
            "primary_domain": str(domain.get("primary_domain") or domain.get("scientific_domain") or ""),
            "subdomain": str(domain.get("subdomain") or domain.get("subdomain_profile") or ""),
            "application_domain": str(domain.get("application_domain") or result.get("topic") or ""),
        },
        "constraints": _dedupe(
            [str(item) for item in list((result.get("combined_constraints_profile") or {}).get("constraints") or [])]
            or [str(result.get("constraints") or "")],
            limit=6,
        ),
        "research_gap": _clean(gap_contract.get("summary") or result.get("gap_dossier"), limit=420),
        "objectives": _dedupe(goal_items, limit=4),
    }


def build_output_summary_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    dashboard = result.get("dashboard_contract") or {}
    kpis = {str(item.get("id") or ""): _safe_float(item.get("value"), 0.0) for item in list(dashboard.get("kpis") or []) if isinstance(item, dict)}
    return {
        "conclusion_summary": _clean(
            ((result.get("research_gap_contract") or {}).get("summary") or result.get("executive_summary") or result.get("gap_dossier")),
            limit=420,
        ),
        "scientific_impact": _clean(result.get("impact_estimate"), limit=320),
        "deployment_readiness": round(kpis.get("deployment", 0.0), 3),
        "risk_outlook": round(kpis.get("risk", 0.0), 3),
        "future_scope": _clean(result.get("reflection"), limit=360),
        "commercialization_potential": _clean(result.get("publication_readiness"), limit=320),
    }


def build_publication_contracts(result: Dict[str, Any]) -> Dict[str, Any]:
    gap_contract = build_research_gap_contract(result)
    seeded = {**result, "research_gap_contract": gap_contract}
    evidence_ledger = build_evidence_ledger_contract(seeded)
    seeded = {**seeded, "evidence_ledger": evidence_ledger}
    methodology = build_methodology_blueprint(seeded)
    graph = build_literature_graph_contract(seeded)
    landscape = build_literature_landscape_contract({**seeded, "methodology_blueprint": methodology, "literature_graph": graph})
    dashboard = build_dashboard_contract({**seeded, "methodology_blueprint": methodology})
    seeded = {**seeded, "methodology_blueprint": methodology, "literature_graph": graph, "dashboard_contract": dashboard}
    overview = build_overview_contract({**seeded, "research_gap_contract": gap_contract})
    output_summary = build_output_summary_contract({**seeded, "research_gap_contract": gap_contract})
    domain_testing = build_domain_testing_contract(result)
    payload = {
        "evidence_ledger": evidence_ledger,
        "domain_testing_contract": domain_testing,
        "research_gap_contract": gap_contract,
        "methodology_blueprint": methodology,
        "literature_graph": graph,
        "literature_landscape": landscape,
        "dashboard_contract": dashboard,
        "overview_contract": overview,
        "output_summary_contract": output_summary,
    }
    from orion_downstream_refinement import refine_publication_payload

    return refine_publication_payload({**result, **payload})
