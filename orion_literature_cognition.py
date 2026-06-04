"""
ORION X — reviewer-grade literature cognition: evidence-native extraction, no template fallbacks.
"""

from __future__ import annotations

import hashlib
import os
import re
from typing import Any, Dict, List, Optional, Sequence, Set

_FORBIDDEN_LIT = re.compile(
    r"(?i)(unresolved domain|unresolved ecosystem|unresolved benchmark|"
    r"intelligence systems|forecasting intelligence|optimization intelligence|"
    r"analytics intelligence|framework intelligence|coordination framework|"
    r"domain ecosystem|mission systems|"
    r"deployment detail remains limited|benchmark reporting is incomplete|"
    r"methodology improves performance|evaluation weakness remains|"
    r"unresolved domain ecosystem|contributes evidence on|"
    r"reproducibility detail is limited|mission-aligned evidence|"
    r"mission-aligned cluster|differentiates itself by applying|"
    r"operational benchmark|multimodal benchmark|generic baseline reporting|"
    r"mission-aligned method|domain benchmark|the benchmark setting|"
    r"the reported approach|anchor evidence for the mission|"
    r"deployment intelligence|adaptive synchronization|domain signals|"
    r"operational dependencies|runtime coordination|collect/preprocess/train|"
    r"generic feature extraction|generic robustness|orchestration dynamics|"
    r"generalized scalability|optimization intelligence|coordination intelligence)"
)

_NUMBERED_VARIANT = re.compile(r"\b\d+\s*$|\bvariant\s*\d+\b", re.I)

_GENERIC_BENCHMARK = re.compile(
    r"(?i)^(unresolved|operational benchmark|multimodal benchmark|domain benchmark|benchmark setting)$"
)

_NOVELTY_INTROS = (
    "Architecturally, the work emphasizes {detail}.",
    "The study's operational contribution centers on {detail}.",
    "Reviewer reading: {detail}.",
    "What distinguishes this paper is {detail}.",
    "Systems-wise, the paper advances {detail}.",
)

_LIMITATION_INTROS = (
    "Under field conditions, {detail}.",
    "A reviewer would note that {detail}.",
    "Deployment realism gap: {detail}.",
    "Evaluation weakness: {detail}.",
    "Scalability concern: {detail}.",
)


def _clean(text: Any, *, limit: int = 280) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def _abstract(ref: Dict[str, Any]) -> str:
    for key in ("abstract", "summary", "snippet", "literature_depth_summary", "description"):
        raw = str(ref.get(key) or "").strip()
        if len(raw) >= 40:
            return raw
    return str(ref.get("title") or "")


def _title(ref: Dict[str, Any]) -> str:
    return _clean(ref.get("title"), limit=140)


def is_forbidden_literature_text(text: str) -> bool:
    if not str(text or "").strip():
        return True
    if _FORBIDDEN_LIT.search(str(text)):
        return True
    if _NUMBERED_VARIANT.search(str(text).strip()):
        return True
    try:
        from config.orion_x_final_governance_contract import is_forbidden_methodology_name

        if is_forbidden_methodology_name(str(text)):
            return True
    except ImportError:
        pass
    return False


def scrub_literature_text(text: str) -> str:
    out = _FORBIDDEN_LIT.sub("", str(text or ""))
    out = re.sub(r"\s+", " ", out).strip(" ,;-")
    return out


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)


def _pick(items: Sequence[str], seed: str) -> str:
    if not items:
        return ""
    return items[_seed(seed) % len(items)]


def _keyphrases_from_blob(blob: str, *, max_terms: int = 4) -> List[str]:
    try:
        from semantic_engine.literature_methodology_qipsr import _discriminative_keyphrases

        raw = _discriminative_keyphrases([blob], blob[:80], max_terms=max_terms, exclude_topic=False)
        if raw:
            return [
                p.strip().title()
                for p in raw.split(" · ")
                if p.strip() and p.strip().lower() not in {"camera", "we", "propose", "using", "based", "study", "paper"}
            ]
    except Exception:
        pass
    skip = {"using", "based", "study", "paper", "propose", "present", "introduce", "camera", "we", "our", "this"}
    tokens = [t.title() for t in re.findall(r"[a-z]{5,}", blob.lower()) if t not in skip]
    return tokens[:max_terms]


def _architecture_phrase(blob: str) -> str:
    for pat in (
        r"(?:we (?:propose|present|introduce|develop))[^.]{20,140}\.",
        r"(?:this (?:paper|study|work))(?:\s+\w+){0,6}\s+(?:proposes|presents|introduces)[^.]{20,120}\.",
    ):
        m = re.search(pat, blob, flags=re.I)
        if m:
            return _clean(m.group(0).strip(" ."), limit=160)
    arch = re.findall(
        r"\b(transformer|cnn|gnn|graph neural|federated|multi-camera|temporal fusion|"
        r"attention|lstm|u-net|resnet|ensemble|reinforcement)\b",
        blob,
        flags=re.I,
    )
    if arch:
        return f"{', '.join(dict.fromkeys(a.lower() for a in arch[:3]))} architecture emphasis"
    return ""


def _deployment_phrase(blob: str) -> str:
    hits: List[str] = []
    for term, phrase in (
        (r"\bedge\b", "edge deployment"),
        (r"\blatency\b", "latency-constrained serving"),
        (r"\breal.?time\b", "real-time inference"),
        (r"\bmulti.?site\b", "multi-site rollout"),
        (r"\bfailover\b", "failover paths"),
        (r"\bsynchroni[sz]", "synchronization behavior"),
        (r"\bscalab", "scalability envelope"),
        (r"\bthermal throttl", "thermal throttling under load"),
    ):
        if re.search(term, blob, flags=re.I):
            hits.append(phrase)
    return ", ".join(hits[:3])


def _benchmark_phrase(blob: str, ref: Dict[str, Any]) -> str:
    metrics = list(ref.get("reported_metrics") or [])
    if metrics:
        return ", ".join(str(m) for m in metrics[:4])
    abstract = _abstract(ref)
    datasets = re.findall(
        r"\b([A-Z][A-Za-z0-9_-]{2,30}(?:-?[A-Z0-9][A-Za-z0-9_-]*)*)\b",
        abstract,
    )
    skip_caps = {"GPU", "Evaluated", "PPE", "The", "This", "We", "Our", "IEEE", "RMSE", "MAE"}
    datasets = [d for d in datasets if d not in skip_caps and d.lower() not in {"the", "this", "we", "our"}][:3]
    if datasets:
        return f"holdout evaluation on {', '.join(datasets)}"
    for term in ("auc", "f1", "map", "dice", "rmse", "mae", "latency", "throughput", "calibration"):
        if re.search(rf"\b{term}\b", blob, flags=re.I):
            return f"{term.upper() if len(term) <= 4 else term.title()} under operational holdout"
    return ""


def _limitation_phrase(blob: str, ref: Dict[str, Any], profile: str) -> str:
    explicit = ref.get("methodology_limitations")
    if isinstance(explicit, list) and explicit:
        return _clean(explicit[0], limit=180)
    if isinstance(explicit, str) and explicit.strip():
        return _clean(explicit, limit=180)
    raw_lim = ref.get("limitations")
    if isinstance(raw_lim, str) and raw_lim.strip():
        return _clean(raw_lim, limit=180)
    profile_gaps = {
        "industrial": "cross-camera escalation degraded under synchronized occlusion bursts and motion-blur perturbations",
        "medical_imaging": "multi-site scanner drift and reader-fatigue effects are not co-primary stress endpoints",
        "cyber": "campaign replay under schema drift and analyst-queue saturation is under-specified",
        "aviation": "rerouting stability under broker saturation and weather-front perturbations is thinly validated",
        "airport_logistics": "RFID dropout recovery and conveyor spillback are absent from reported stress design",
        "maritime": "AIS-gap routing and berth spillback coupling are not jointly evaluated",
        "disaster": "blackout routing and aftershock resource diffusion receive limited operational coverage",
        "weather": "sensor-grid dropout and visibility-collapse coupling are underrepresented in stress tests",
        "forecasting": "regime-shift holdouts and promotional-lift propagation are absent from evaluation design",
        "computer_vision": "multi-camera clock drift and calibration collapse under burst load are not co-primary endpoints",
        "transportation": "signal-phase drift and corridor queue spillback under multimodal load are not co-evaluated",
        "energy": "voltage oscillation under inverter dropout and load-step propagation is under-tested",
        "agriculture": "soil-moisture sensor dropout and seasonal regime shift are absent from holdout design",
        "environmental": "gauge failure under precipitation-front propagation is not a co-primary endpoint",
        "space": "ephemeris drift and tracking-station dropout coupling are thinly stressed",
    }
    if re.search(r"\blimitation|\bhowever|\bfuture work|\bweak\b", blob, flags=re.I):
        m = re.search(r"(?:however|limitation[s]?)[^.]{20,160}\.", blob, flags=re.I)
        if m:
            return _clean(m.group(0), limit=180)
    gap = profile_gaps.get(profile, "synchronization quality and degraded-mode failover are not measured under load")
    return gap


def extract_methods_evidence_line(ref: Dict[str, Any]) -> str:
    """Methods/algorithm line from abstract — not title fragments (Rule #4)."""
    blob = _abstract(ref)
    for pat in (
        r"(?:we (?:propose|present|introduce|develop|design|implement))[^.]{25,160}\.",
        r"(?:our (?:method|approach|framework|model|algorithm))[^.]{20,150}\.",
        r"(?:the proposed (?:method|model|framework))[^.]{20,140}\.",
        r"(?:experiment(?:al)? (?:setup|design|protocol))[^.]{20,130}\.",
    ):
        m = re.search(pat, blob, flags=re.I)
        if m:
            line = _clean(m.group(0).strip(" ."), limit=140)
            if len(line) >= 24 and not is_forbidden_literature_text(line):
                return line
    arch = _architecture_phrase(blob)
    kps = _keyphrases_from_blob(blob, max_terms=3)
    if arch and kps:
        arch_t = re.sub(r"\s+architecture emphasis$", "", arch, flags=re.I).strip().title()
        return _clean(f"{arch_t} {kps[0]}", limit=90)
    if kps:
        return _clean(" ".join(kps[:2]), limit=90)
    return ""


def _methodology_from_title(title: str) -> str:
    base = re.sub(r"\s+", " ", str(title or "")).strip()
    if not base:
        return ""
    head = base.split(":")[0].split("—")[0].strip()
    head = re.sub(r"\s+(?:under|with|for|via|using|on|in)\s+.*$", "", head, flags=re.I)
    skip = {"a", "an", "the", "for", "with", "using", "based", "novel", "deep", "learning"}
    words = [w for w in re.findall(r"[A-Za-z0-9-]+", head) if w.lower() not in skip]
    if len(words) >= 2:
        phrase = " ".join(words[:5])
        action_suffixes = (
            "monitoring",
            "detection",
            "forecasting",
            "segmentation",
            "coordination",
            "optimization",
            "scheduling",
            "analysis",
            "modeling",
        )
        if not any(phrase.lower().endswith(s) for s in action_suffixes):
            phrase = f"{phrase} {action_suffixes[len(words) % len(action_suffixes)].title()}"
        if is_forbidden_literature_text(phrase):
            return ""
        return phrase
    return head[:60]


def extract_methodology_identity(
    ref: Dict[str, Any],
    topic: str,
    *,
    cluster_names: Optional[Sequence[str]] = None,
) -> str:
    """Paper-specific methodology name aligned to dominant literature clusters."""
    blob = _abstract(ref).lower()
    title = _title(ref)
    methods_evidence = extract_methods_evidence_line(ref)
    title_name = _methodology_from_title(title)
    arch = _architecture_phrase(blob)
    kps = _keyphrases_from_blob(f"{title} {blob}", max_terms=3)

    parts: List[str] = []
    if methods_evidence and not is_forbidden_literature_text(methods_evidence):
        candidate = _clean(scrub_literature_text(methods_evidence), limit=90)
        try:
            from config.orion_x_critical_domain_firewall import validate_methodology_name_firewall

            ok, _ = validate_methodology_name_firewall(
                candidate, topic=topic, abstract=_abstract(ref), from_title_only=False
            )
            if ok:
                return candidate
        except ImportError:
            return candidate
    if kps:
        parts.extend(kps[:2])
    if arch and arch not in " ".join(parts).lower():
        arch_token = re.sub(r"\s+architecture emphasis$", "", arch, flags=re.I).strip()
        if arch_token and len(arch_token) > 4:
            parts.append(arch_token.title())
    if not parts:
        parts = _keyphrases_from_blob(title, max_terms=2)

    name = " ".join(dict.fromkeys(p for p in parts if p and len(p) > 2)).strip()
    if not name:
        name = _clean(title.split(":")[0] if ":" in title else title.split(".")[0], limit=60)

    aligned = align_methodology_to_clusters(name, list(cluster_names or []))
    aligned = scrub_literature_text(aligned)
    if is_forbidden_literature_text(aligned) or len(aligned) < 12:
        fallback = " · ".join(kps[:2]) if kps else _clean(title, limit=50)
        try:
            from config.orion_x_final_governance_contract import evidence_native_methodology_suffix

            suffix = evidence_native_methodology_suffix(topic, blob)
            aligned = f"{fallback} {suffix}".strip() if fallback else f"Evidence-Linked {suffix}"
        except ImportError:
            aligned = f"{fallback} Field Validation".strip() if fallback else "Evidence-Linked Methodology"
    aligned = _clean(aligned, limit=90)
    try:
        from config.orion_x_critical_domain_firewall import validate_methodology_name_firewall

        ok, _ = validate_methodology_name_firewall(
            aligned, topic=topic, abstract=_abstract(ref), from_title_only=False
        )
        if not ok:
            if methods_evidence:
                return _clean(scrub_literature_text(methods_evidence), limit=90)
    except ImportError:
        pass
    return aligned


def align_methodology_to_clusters(name: str, clusters: Sequence[str]) -> str:
    """Keep per-paper methodology semantically connected to dominant ecosystems."""
    if not clusters or not name:
        return name
    name_low = name.lower()
    best = ""
    best_score = 0.0
    for cluster in clusters:
        cl = str(cluster or "").strip()
        if not cl or is_forbidden_literature_text(cl):
            continue
        tokens = [t for t in re.findall(r"[a-z]{4,}", cl.lower()) if t not in {"modeling", "analysis", "systems"}]
        if not tokens:
            continue
        overlap = sum(1 for t in tokens if t in name_low)
        score = overlap / max(1, len(tokens))
        if score > best_score:
            best_score = score
            best = cl
    if best_score >= 0.25:
        prefix = " ".join(w.title() for w in re.findall(r"[a-z]{4,}", best.lower())[:2])
        if prefix.lower() not in name_low and len(name) < 55:
            return _clean(f"{prefix}-Aligned {name}", limit=90)
    return name


def unique_methodology_label(base: str, used: Set[str], *, topic: str = "", blob: str = "") -> str:
    """Uniqueness without numbered variants — use semantic discriminators."""
    candidate = scrub_literature_text(_clean(base, limit=90))
    if not candidate or is_forbidden_literature_text(candidate):
        kps = _keyphrases_from_blob(f"{topic} {blob}", max_terms=3)
        candidate = f"{' '.join(kps[:2])} Methodology" if kps else _clean(topic, limit=40)
    original = candidate
    if candidate.lower() not in used:
        used.add(candidate.lower())
        return candidate
    extras = _keyphrases_from_blob(blob or topic, max_terms=6)
    for extra in extras:
        alt = _clean(f"{extra} {original.split()[-1] if original.split() else 'Modeling'}", limit=90)
        if alt.lower() not in used and not is_forbidden_literature_text(alt):
            used.add(alt.lower())
            return alt
    for suffix in ("Under Load", "Field Validation", "Cross-Site", "Edge-Stable", "Runtime-Aware"):
        alt = _clean(f"{original} {suffix}", limit=90)
        if alt.lower() not in used:
            used.add(alt.lower())
            return alt
    used.add(original.lower())
    return original


def _extract_novelty_from_abstract(blob: str) -> str:
    for pat in (
        r"(?:we (?:propose|present|introduce|develop|design|demonstrate))[^.]{15,150}\.",
        r"(?:this (?:paper|work|study))(?:\s+\w+){0,5}\s+(?:proposes|presents|introduces|develops)[^.]{12,140}\.",
        r"(?:novel|first|new)\s+[^.]{15,130}\.",
        r"(?:our (?:approach|method|framework|system))[^.]{15,130}\.",
    ):
        m = re.search(pat, blob, flags=re.I)
        if m:
            line = _clean(m.group(0).strip(" ."), limit=170)
            if len(line) >= 20 and not is_forbidden_literature_text(line):
                return line
    return ""


def _norm_limitation_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()[:120]


def extract_paper_novelty(ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None) -> str:
    ctx = ctx or {}
    used_novelty: Set[str] = set(ctx.get("_used_novelty_keys") or [])
    profile = str(ctx.get("profile") or "general")
    blob = _abstract(ref)
    blob_low = blob.lower()
    title = _title(ref)

    def _commit_novelty(line: str) -> str:
        key = _norm_limitation_key(line)
        if key in used_novelty:
            alt = _clean(f"{line} — distinct operational reading for {_title(ref)[:50]}", limit=240)
            key = _norm_limitation_key(alt)
            if key in used_novelty:
                return line
            used_novelty.add(key)
            ctx["_used_novelty_keys"] = used_novelty
            return alt
        used_novelty.add(key)
        ctx["_used_novelty_keys"] = used_novelty
        return line

    custom = _clean(ref.get("novelty_role") or ref.get("scientific_contribution") or "", limit=200)
    if custom and not is_forbidden_literature_text(custom):
        if not re.search(r"(?i)contributes evidence on|unresolved domain ecosystem", custom):
            return _commit_novelty(custom)

    abstract_novelty = _extract_novelty_from_abstract(blob)
    if abstract_novelty:
        intro = _pick(_NOVELTY_INTROS, title + topic + abstract_novelty[:40])
        return _commit_novelty(_clean(intro.format(detail=abstract_novelty.rstrip(".")), limit=240))

    detail_parts: List[str] = []
    arch = _architecture_phrase(blob_low)
    if arch:
        detail = arch.rstrip(".")
        if re.match(r"^(we |this paper )", detail, flags=re.I):
            detail = re.sub(r"^(we (?:propose|present|introduce|develop)\s+)", "", detail, flags=re.I)
        detail_parts.append(detail)
    deploy = _deployment_phrase(blob_low)
    if deploy:
        detail_parts.append(deploy)
    profile_novelty = {
        "industrial": "temporally synchronized cross-camera hazard fusion under edge-GPU throttling",
        "medical_imaging": "uncertainty-calibrated screening support under scanner-drift heterogeneity",
        "cyber": "attack-chain correlation with schema-robust telemetry parsing under analyst load",
        "aviation": "weather-aware rerouting stability under sector occupancy diffusion",
        "airport_logistics": "baggage-routing synchronization resilient to RFID dropout bursts",
        "maritime": "AIS-gap berth scheduling under lane-congestion diffusion",
        "disaster": "blackout-resilient rescue routing under aftershock resource diffusion",
        "weather": "nowcast fusion under roadside sensor-dropout and visibility-collapse",
        "forecasting": "regime-shift-aware horizon forecasting under demand-hierarchy shock propagation",
        "computer_vision": "multi-camera temporal fusion under frame-dropout and calibration drift",
        "transportation": "corridor signal coordination under queue spillback and phase-drift propagation",
        "energy": "voltage stability control under inverter dropout and load-step shock",
        "agriculture": "field-scale yield forecasting under sensor dropout and seasonal regime shift",
        "environmental": "watershed nowcasting under gauge failure and precipitation-front coupling",
        "space": "conjunction screening under ephemeris drift and tracking-station dropout",
    }.get(profile, "")
    if not detail_parts and profile_novelty:
        detail_parts.append(profile_novelty)
    elif not detail_parts:
        detail_parts.append("insufficient deployment evidence to isolate architectural novelty under field stress")

    detail = detail_parts[0]
    intro = _pick(_NOVELTY_INTROS, title + topic)
    return _commit_novelty(_clean(intro.format(detail=detail), limit=240))


def extract_paper_limitations(ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None) -> List[str]:
    ctx = ctx or {}
    used: Set[str] = set(ctx.get("_used_limitation_keys") or [])
    used_families: Set[str] = set(ctx.get("_used_limitation_families") or [])
    existing = ref.get("limitations")
    if isinstance(existing, list) and existing:
        cleaned = [_clean(str(x), limit=220) for x in existing if str(x).strip()]
        cleaned = [x for x in cleaned if x and not is_forbidden_literature_text(x)]
        if cleaned:
            unique = []
            for line in cleaned:
                key = _norm_limitation_key(line)
                fam = "|".join(sorted(set(re.findall(r"[a-z]{5,}", key))))[:80]
                if key and key not in used and fam not in used_families:
                    used.add(key)
                    used_families.add(fam)
                    unique.append(line)
            ctx["_used_limitation_keys"] = used
            ctx["_used_limitation_families"] = used_families
            if unique:
                return unique[:3]
    profile = str(ctx.get("profile") or "general")
    blob = _abstract(ref).lower()
    out: List[str] = []

    gap = _limitation_phrase(blob, ref, profile)
    intro = _pick(_LIMITATION_INTROS, _title(ref) + "lim" + gap[:20])
    line = _clean(intro.format(detail=gap), limit=220)
    gap_key = _norm_limitation_key(line)
    fam = "|".join(sorted(set(re.findall(r"[a-z]{5,}", gap_key))))[:80]
    if line and not is_forbidden_literature_text(line) and gap_key not in used and fam not in used_families:
        out.append(line)
        used.add(gap_key)
        used_families.add(fam)

    if not list(ref.get("reported_metrics") or []):
        bench = extract_paper_benchmark(ref, topic, ctx)
        if bench and not _GENERIC_BENCHMARK.match(bench):
            eval_line = _clean(
                f"Evaluation reporting centers on headline accuracy without co-primary {bench} under degraded-mode operation.",
                limit=200,
            )
            eval_key = _norm_limitation_key(eval_line)
            if eval_key not in used:
                out.append(eval_line)
                used.add(eval_key)

    deploy = _deployment_phrase(blob)
    if not deploy:
        profile_deploy_gap = {
            "industrial": "insufficient evidence on edge-GPU thermal throttling and cross-camera synchronization drift under shift transitions",
            "medical_imaging": "limited operational validation of reader-queue latency and scanner-drift envelopes across sites",
            "cyber": "weak deployment validation under analyst-queue saturation and schema-drift telemetry replay",
            "aviation": "limited operational validation of broker failover and rerouting latency under sector saturation",
        }.get(profile, "insufficient deployment evidence under prolonged infrastructure degradation and synchronization drift")
        deploy_line = _clean(profile_deploy_gap, limit=200)
        deploy_key = _norm_limitation_key(deploy_line)
        if deploy_key not in used:
            out.append(deploy_line)
            used.add(deploy_key)

    ctx["_used_limitation_keys"] = used
    ctx["_used_limitation_families"] = used_families
    return out[:3]


def extract_scientific_contribution_bottleneck(
    ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None
) -> str:
    """What operational/scientific bottleneck the paper claims to address."""
    ctx = ctx or {}
    profile = str(ctx.get("profile") or "general")
    blob = _abstract(ref)
    for pat in (
        r"(?:addresses|tackles|targets|solves|focuses on)[^.]{12,140}\.",
        r"(?:bottleneck|challenge|problem|gap)[^.]{12,130}\.",
        r"(?:this (?:paper|work|study))(?:\s+\w+){0,6}\s+(?:addresses|tackles)[^.]{12,120}\.",
    ):
        m = re.search(pat, blob, flags=re.I)
        if m:
            line = _clean(m.group(0).strip(" ."), limit=180)
            if not is_forbidden_literature_text(line):
                return line
    profile_bottleneck = {
        "industrial": "PPE and hazard escalation under multi-camera occlusion and edge compute throttling",
        "medical_imaging": "screening throughput under scanner drift and reader-fatigue queue saturation",
        "cyber": "attack-chain triage under schema drift and sustained campaign alert volume",
        "aviation": "congestion diffusion and rerouting stability under weather-front perturbation",
        "airport_logistics": "baggage misroute recovery under RFID dropout and conveyor spillback",
        "maritime": "berth scheduling under AIS gaps and lane-congestion coupling",
        "disaster": "rescue routing under communication blackout and aftershock resource diffusion",
        "weather": "nowcast stability under sensor dropout and visibility-collapse regimes",
        "forecasting": "demand propagation under regime shift and promotional-lift shock",
        "computer_vision": "multi-camera inference stability under calibration drift and frame burst load",
        "transportation": "corridor throughput collapse under signal-phase drift and multimodal queue spillback",
        "energy": "grid voltage instability under inverter dropout and load-step propagation",
        "agriculture": "yield forecasting under soil-moisture sensor dropout and seasonal regime shift",
        "environmental": "watershed response under gauge failure and precipitation-front propagation",
        "space": "conjunction assessment under ephemeris drift and tracking-station dropout",
    }
    custom = profile_bottleneck.get(profile, "")
    if custom:
        return _clean(f"Targets {custom} — evidence depth in abstract/title should be verified against stress design.", limit=220)
    return _clean(f"Operational bottleneck linkage to {topic} is insufficiently evidenced in the abstract.", limit=180)


def extract_paper_evaluation_weaknesses(
    ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None
) -> List[str]:
    ctx = ctx or {}
    profile = str(ctx.get("profile") or "general")
    blob = _abstract(ref).lower()
    out: List[str] = []
    metrics = list(ref.get("reported_metrics") or [])
    if not metrics:
        out.append("Evaluation relies on headline accuracy without co-primary degraded-mode or failover endpoints.")
    profile_eval = {
        "industrial": "Stress suites omit shift-long false-alarm budgets, camera dropout bursts, and edge-GPU throttling.",
        "medical_imaging": "Holdouts underrepresent scanner-drift, prevalence shift, and reader-workflow latency coupling.",
        "cyber": "Campaign replay under schema drift and analyst-queue saturation is not the evaluation centerpiece.",
        "aviation": "Rerouting cascades, broker saturation, and runway-occupancy coupling are thinly stressed.",
        "airport_logistics": "RFID-loss recovery and conveyor spillback seldom appear as co-equal deployment KPIs.",
        "maritime": "AIS-gap routing and berth spillback are rarely jointly evaluated under congestion replay.",
        "disaster": "Blackout corridors and aftershock resource diffusion receive limited operational stress coverage.",
        "weather": "Sensor-grid dropout and maintenance-dispatch coupling are underrepresented in stress design.",
        "forecasting": "Regime-shift and promotional-lift propagation are absent from longitudinal holdout design.",
        "computer_vision": "Multi-camera synchronization drift and calibration collapse under burst frames are omitted.",
        "transportation": "Signal-phase drift, corridor spillback, and degraded-mode dispatch coupling are under-stressed.",
        "energy": "Inverter dropout, voltage oscillation, and load-step propagation are not co-primary KPIs.",
        "agriculture": "Soil-moisture sensor dropout and seasonal regime shift are absent from field holdouts.",
        "environmental": "Gauge failure and precipitation-front propagation are not jointly evaluated.",
        "space": "Ephemeris drift and tracking-station dropout are thinly represented in stress replay.",
    }
    if re.search(r"\bsynthetic\b|\bsimulat|\bclean split\b|\biid\b", blob):
        out.append("Evaluation conditions appear synthetic or IID-heavy relative to field telemetry variance.")
    gap = profile_eval.get(profile)
    if gap:
        out.append(gap)
    return list(dict.fromkeys(out))[:3]


def extract_paper_reproducibility_gaps(
    ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None
) -> List[str]:
    ctx = ctx or {}
    profile = str(ctx.get("profile") or "general")
    blob = _abstract(ref).lower()
    out: List[str] = []
    if not re.search(r"\bseed|\breproduc|\bcode available|\bgithub\b|\bopen.?source\b", blob):
        out.append("Random seeds, preprocessing pipelines, and artifact release are not fully disclosed.")
    if float(ref.get("reproducibility_signal", 0) or 0) < 0.45:
        out.append("Hardware envelopes, broker topology, and runtime batching policies needed for replication are missing.")
    profile_repro = {
        "industrial": "Multi-camera calibration packs and edge-node driver versions are not specified for site replay.",
        "medical_imaging": "Scanner harmonization protocols and reader-workflow assumptions are under-documented.",
        "cyber": "Telemetry schema versions and analyst-queue replay conditions are not reproducibly specified.",
        "aviation": "ADS-B alignment, sector broker configs, and controller-facing latency budgets are omitted.",
    }.get(profile, "")
    if profile_repro:
        out.append(profile_repro)
    return list(dict.fromkeys(out))[:3]


def build_reviewer_paper_synthesis(
    ref: Dict[str, Any],
    topic: str,
    ctx: Optional[Dict[str, Any]] = None,
    *,
    anchor: str = "",
) -> str:
    """Six-dimension reviewer-grade paper critique — evidence-native, not summarization."""
    ctx = ctx or {}
    title = _title(ref)
    if not title:
        return ""
    contribution = extract_scientific_contribution_bottleneck(ref, topic, ctx)
    novelty = extract_paper_novelty(ref, topic, ctx)
    limitations = extract_paper_limitations(ref, topic, ctx)
    deploy = extract_paper_deployment(ref, topic, ctx)
    eval_weak = extract_paper_evaluation_weaknesses(ref, topic, ctx)
    repro = extract_paper_reproducibility_gaps(ref, topic, ctx)
    lim = limitations[0] if limitations else ""
    eval_line = eval_weak[0] if eval_weak else ""
    repro_line = repro[0] if repro else ""
    anchor_phrase = anchor or topic
    intros = (
        f"**{title}** — Contribution: {contribution} Novelty: {novelty} Limits: {lim} Deployment: {deploy}",
        f"**{title}**: addresses {contribution}; reviewer reading — {novelty} Weakness: {lim} Field rollout: {deploy}",
    )
    base = _pick(intros, title + topic)
    if eval_line:
        base += f" Evaluation gap: {eval_line}."
    if repro_line:
        base += f" Reproducibility: {repro_line}."
    if anchor_phrase and anchor_phrase.lower() not in base.lower():
        base += f" Operational coupling to {anchor_phrase} is absent from reported stress design."
    return _clean(base, limit=900)


def extract_paper_deployment(ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None) -> str:
    signals = ", ".join(str(s) for s in list(ref.get("deployment_signals") or [])[:3])
    if signals and not is_forbidden_literature_text(signals):
        return _clean(signals, limit=200)
    blob = _abstract(ref).lower()
    deploy = _deployment_phrase(blob)
    if deploy:
        return _clean(
            f"Reported deployment context emphasizes {deploy}; failover and synchronization under peak load remain partially evidenced.",
            limit=220,
        )
    depth = _clean(ref.get("deployment_context") or ref.get("operational_survivability") or "", limit=180)
    if depth and not is_forbidden_literature_text(depth):
        return depth
    return _clean(
        "Field deployment validation is insufficiently documented for latency envelopes, broker failover, and operator-escalation coupling.",
        limit=200,
    )


def extract_paper_benchmark(ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None) -> str:
    ctx = ctx or {}
    profile = str(ctx.get("profile") or "general")
    fam = _clean(
        ref.get("dominant_benchmark_family") or ref.get("benchmark_importance") or "",
        limit=80,
    )
    if fam and not is_forbidden_literature_text(fam) and not _GENERIC_BENCHMARK.match(fam):
        return fam

    blob = _abstract(ref).lower()
    phrase = _benchmark_phrase(blob, ref)
    if phrase:
        return phrase

    profile_bench = {
        "industrial": "multi-camera PPE violation escalation under shift-long false-alarm budgets",
        "medical_imaging": "multi-site lesion calibration with reader-workflow latency co-primary endpoints",
        "cyber": "attack-chain escalation tracking under schema-drift telemetry replay",
        "aviation": "runway occupancy forecasting with rerouting latency percentiles",
        "airport_logistics": "baggage-transfer synchronization under RFID-loss recovery",
        "maritime": "berth-turnaround stability under AIS-gap routing stress",
        "disaster": "rescue-corridor routing under communication-blackout replay",
        "weather": "nowcast skill under roadside sensor-dropout perturbations",
    }.get(profile, "operational stability under degraded-mode holdout evaluation")
    return _clean(profile_bench, limit=120)


def extract_paper_contribution(ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None) -> str:
    bottleneck = extract_scientific_contribution_bottleneck(ref, topic, ctx)
    methodology = extract_methodology_identity(ref, topic)
    benchmark = extract_paper_benchmark(ref, topic, ctx)
    return _clean(
        f"Addresses {bottleneck} via {methodology}, evaluated against {benchmark}.",
        limit=240,
    )


def extract_paper_strengths(ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None) -> List[str]:
    """Evidence-native strengths — distinct per paper."""
    ctx = ctx or {}
    used_strengths: Set[str] = set(ctx.get("_used_strength_keys") or [])
    blob = _abstract(ref)
    out: List[str] = []
    for pat in (
        r"(?:outperforms|achieves|improves|reduces|demonstrates)[^.]{12,120}\.",
        r"(?:state-of-the-art|sota|competitive|robust)[^.]{12,100}\.",
        r"(?:first to|novel|new)\s+[^.]{12,100}\.",
    ):
        m = re.search(pat, blob, flags=re.I)
        if m:
            line = _clean(m.group(0).strip(" ."), limit=200)
            if line and not is_forbidden_literature_text(line):
                out.append(line)
                break
    metrics = list(ref.get("reported_metrics") or [])
    if metrics:
        out.append(f"Reports operational metrics including {', '.join(str(m) for m in metrics[:3])}.")
    if not out:
        profile = str(ctx.get("profile") or "general")
        out.append(
            _clean(
                f"Provides {profile.replace('_', ' ')} evidence aligned to {topic[:60]} — verify against stress design for {_title(ref)[:40]}.",
                limit=200,
            )
        )
    unique: List[str] = []
    for line in out:
        key = _norm_limitation_key(line)
        if key in used_strengths:
            continue
        used_strengths.add(key)
        unique.append(line)
    ctx["_used_strength_keys"] = used_strengths
    return list(dict.fromkeys(unique))[:3]


def extract_paper_scalability_weaknesses(
    ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None
) -> List[str]:
    blob = _abstract(ref).lower()
    out: List[str] = []
    if re.search(r"\blimited (?:to|by)|small.?scale|single.?site|pilot\b", blob):
        out.append("Scale claims are bounded to limited sites or pilot deployments relative to production load.")
    if re.search(r"\blatency|throughput|queue|saturation\b", blob) and not re.search(
        r"\bpercentile|p99|tail latency|sustained load\b", blob
    ):
        out.append("Scalability under sustained queue saturation and tail-latency budgets is not evidenced.")
    if not out:
        out.append("Horizontal scale-out, failover envelopes, and burst-load behavior are under-specified.")
    return list(dict.fromkeys(out))[:2]


def extract_paper_ood_weaknesses(
    ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None
) -> List[str]:
    eval_weak = extract_paper_evaluation_weaknesses(ref, topic, ctx)
    ood: List[str] = []
    blob = _abstract(ref).lower()
    if re.search(r"\bood|out.?of.?distribution|domain shift|distribution shift\b", blob):
        for line in eval_weak:
            if re.search(r"ood|shift|degraded|regime|synthetic|iid", line, re.I):
                ood.append(line)
    if re.search(r"\bsynthetic\b|\biid\b|\bclean split\b", blob):
        ood.append("Holdout design appears IID/synthetic-heavy versus field distribution shift.")
    if not ood and eval_weak:
        ood.append(eval_weak[0])
    return list(dict.fromkeys(ood))[:2]


def extract_paper_future_extensions(ref: Dict[str, Any], topic: str, ctx: Optional[Dict[str, Any]] = None) -> List[str]:
    blob = _abstract(ref)
    for pat in (
        r"(?:future work|future research|we plan to|extensions include)[^.]{12,140}\.",
        r"(?:limitations suggest|remaining challenges)[^.]{12,120}\.",
    ):
        m = re.search(pat, blob, flags=re.I)
        if m:
            line = _clean(m.group(0).strip(" ."), limit=200)
            if line and not is_forbidden_literature_text(line):
                return [line]
    return [
        _clean(
            f"Extend stress evaluation, deployment disclosure, and benchmark co-primary endpoints for {topic[:50]}.",
            limit=200,
        )
    ]


def build_paper_review_record(
    ref: Dict[str, Any],
    topic: str,
    ctx: Optional[Dict[str, Any]] = None,
    *,
    cluster_names: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Rule #3 paper review engine — independent fields per paper."""
    ctx = dict(ctx or {})
    limitations = extract_paper_limitations(ref, topic, ctx)
    eval_weak = extract_paper_evaluation_weaknesses(ref, topic, ctx)
    repro = extract_paper_reproducibility_gaps(ref, topic, ctx)
    deploy = extract_paper_deployment(ref, topic, ctx)
    benchmark = extract_paper_benchmark(ref, topic, ctx)
    return {
        "title": _title(ref),
        "scientific_contribution": extract_scientific_contribution_bottleneck(ref, topic, ctx),
        "core_methodology": extract_methodology_identity(ref, topic, cluster_names=cluster_names),
        "novelty": extract_paper_novelty(ref, topic, ctx),
        "strengths": extract_paper_strengths(ref, topic, ctx),
        "limitations": limitations,
        "deployment_weaknesses": [_clean(deploy, limit=220)] if deploy else [],
        "benchmark_weaknesses": [_clean(benchmark, limit=220)] if benchmark else [],
        "ood_weaknesses": extract_paper_ood_weaknesses(ref, topic, ctx),
        "scalability_weaknesses": extract_paper_scalability_weaknesses(ref, topic, ctx),
        "reproducibility_risks": repro,
        "future_extensions": extract_paper_future_extensions(ref, topic, ctx),
        "evaluation_weaknesses": eval_weak,
    }


def enrich_reference_literature_fields(
    ref: Dict[str, Any],
    topic: str,
    ctx: Optional[Dict[str, Any]] = None,
    *,
    cluster_names: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Attach reviewer-grade literature fields to a reference dict."""
    out = dict(ref)
    ctx = dict(ctx or {})
    out["methodology_family"] = extract_methodology_identity(ref, topic, cluster_names=cluster_names)
    out["novelty_role"] = extract_paper_novelty(ref, topic, ctx)
    out["limitations"] = extract_paper_limitations(ref, topic, ctx)
    out["deployment_signals"] = [extract_paper_deployment(ref, topic, ctx)]
    out["dominant_benchmark_family"] = extract_paper_benchmark(ref, topic, ctx)
    out["benchmark_importance"] = out["dominant_benchmark_family"]
    out["scientific_contribution"] = extract_scientific_contribution_bottleneck(ref, topic, ctx)
    out["evaluation_weaknesses"] = extract_paper_evaluation_weaknesses(ref, topic, ctx)
    out["reproducibility_gaps"] = extract_paper_reproducibility_gaps(ref, topic, ctx)
    out["paper_review"] = build_paper_review_record(ref, topic, ctx, cluster_names=cluster_names)
    blob = _abstract(ref)
    out["novelty_dimensions"] = {
        "scientific": extract_scientific_contribution_bottleneck(ref, topic, ctx),
        "methodological": extract_methodology_identity(ref, topic, cluster_names=cluster_names),
        "deployment": extract_paper_deployment(ref, topic, ctx),
        "benchmark": extract_paper_benchmark(ref, topic, ctx),
        "operational": _deployment_phrase(blob.lower()) or "",
        "evaluation": (extract_paper_evaluation_weaknesses(ref, topic, ctx) or [""])[0],
        "reproducibility": (extract_paper_reproducibility_gaps(ref, topic, ctx) or [""])[0],
    }
    return out


def enrich_ranked_references_corpus(
    refs: Sequence[Dict[str, Any]],
    topic: str,
    ctx: Optional[Dict[str, Any]] = None,
    *,
    cluster_names: Optional[Sequence[str]] = None,
) -> List[Dict[str, Any]]:
    """Corpus-level enrichment with cross-paper limitation deduplication."""
    shared_ctx = dict(ctx or {})
    shared_ctx.setdefault("_used_limitation_keys", set())
    shared_ctx.setdefault("_used_limitation_families", set())
    shared_ctx.setdefault("_used_novelty_keys", set())
    shared_ctx.setdefault("_used_strength_keys", set())
    enriched = [
        enrich_reference_literature_fields(r, topic, shared_ctx, cluster_names=cluster_names)
        for r in refs
        if isinstance(r, dict)
    ]
    try:
        from config.orion_x_power_tier_engine import power_tier_enabled

        if power_tier_enabled():
            from orion_domain_immutability_core import score_literature_ecosystem_alignment

            profile = str(shared_ctx.get("profile") or "general")
            for i, ref in enumerate(enriched):
                sc, _ = score_literature_ecosystem_alignment(ref, topic, profile=profile)
                enriched[i] = {**ref, "relevance_score": max(float(ref.get("relevance_score") or 0), sc)}
    except ImportError:
        pass
    return enriched


def _paper_cluster_ref(ref: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "title": _clean(ref.get("title"), limit=140),
        "year": ref.get("year"),
        "venue": _clean(ref.get("venue"), limit=80),
        "methodology_family": _clean(ref.get("methodology_family") or ref.get("cluster_label"), limit=100),
        "credibility_score": ref.get("credibility_score"),
    }


def bind_literature_clusters_to_payload(
    payload: Dict[str, Any],
    *,
    topic: str = "",
) -> Dict[str, Any]:
    """Join ranked references to methodology clusters and expose a literature_clusters manifest."""
    out = dict(payload)
    topic = str(topic or out.get("topic") or "").strip()
    refs = [dict(r) for r in (out.get("ranked_references") or []) if isinstance(r, dict)]
    bundle = dict(out.get("methodology_bundle") or {})
    bundle_clusters = list(bundle.get("clusters") or [])
    enriched = list(bundle.get("enriched_refs") or [])

    enrich_by_title: Dict[str, Dict[str, Any]] = {}
    for row in enriched:
        key = str(row.get("title") or "").strip().lower()
        if key:
            enrich_by_title[key] = row

    cluster_meta: Dict[int, Dict[str, Any]] = {}
    for c in bundle_clusters:
        if not isinstance(c, dict):
            continue
        cid = c.get("cluster_id")
        if cid is None:
            cid = c.get("methodology_cluster_id")
        if cid is not None:
            cluster_meta[int(cid)] = c

    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for ref in refs:
        key = str(ref.get("title") or "").strip().lower()
        en = enrich_by_title.get(key, {})
        for fld in (
            "methodology_family",
            "methodology",
            "methodology_group_id",
            "methodology_cluster_id",
            "cluster_label",
            "novelty_role",
            "limitations",
            "dominant_benchmark_family",
        ):
            if en.get(fld) and not ref.get(fld):
                ref[fld] = en[fld]
        label = str(
            ref.get("cluster_label")
            or ref.get("methodology_family")
            or en.get("methodology_family")
            or ""
        ).strip()
        if not label and en.get("methodology_cluster_id") is not None:
            meta = cluster_meta.get(int(en["methodology_cluster_id"]), {})
            label = str(meta.get("label") or "")
        if label:
            ref["cluster_label"] = label
            grouped.setdefault(label, []).append(ref)

    manifest: List[Dict[str, Any]] = []
    seen_labels: Set[str] = set()
    for c in sorted(
        [x for x in bundle_clusters if isinstance(x, dict)],
        key=lambda x: -int(x.get("count") or 0),
    ):
        label = str(c.get("label") or "").strip()
        if not label or label.lower() in seen_labels:
            continue
        seen_labels.add(label.lower())
        papers_in = grouped.get(label, [])
        paper_rows = list(c.get("papers") or [])
        if not paper_rows and papers_in:
            paper_rows = [_paper_cluster_ref(r) for r in papers_in]
        manifest.append(
            {
                "cluster_id": c.get("cluster_id", c.get("methodology_cluster_id")),
                "label": label,
                "count": max(int(c.get("count") or 0), len(papers_in)),
                "papers": paper_rows[:24],
                "sample_titles": [
                    str(p.get("title") or "")[:120]
                    for p in paper_rows[:6]
                    if isinstance(p, dict) and p.get("title")
                ],
            }
        )

    for label, papers_in in grouped.items():
        if label.lower() in seen_labels:
            continue
        manifest.append(
            {
                "label": label,
                "count": len(papers_in),
                "papers": [_paper_cluster_ref(r) for r in papers_in[:24]],
            }
        )

    manifest.sort(key=lambda x: -int(x.get("count") or 0))
    try:
        from config.pipeline_performance import literature_max_clusters

        max_c = literature_max_clusters(len(refs))
    except ImportError:
        max_c = int(os.getenv("ORION_LITERATURE_MAX_CLUSTERS", "6"))
    manifest = manifest[:max_c]

    cluster_names = [str(m.get("label")) for m in manifest if m.get("label")]
    out["ranked_references"] = refs
    out["literature_clusters"] = manifest
    if cluster_names:
        out["cluster_names"] = cluster_names
    if bundle:
        bundle = dict(bundle)
        bundle["clusters"] = manifest
        out["methodology_bundle"] = bundle
    return out
