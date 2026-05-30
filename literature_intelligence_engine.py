"""
ORION — literature intelligence stabilization.

Duplicate-aware, ontology-native, benchmark-grounded evidence ranking with
stable credibility scoring and cross-paper consistency validation.
"""

from __future__ import annotations

import os
import re
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple

from evidence_intelligence import enrich_reference_evidence, extract_abstract


def _tokens(text: str) -> Set[str]:
    return set(re.findall(r"[a-zA-Z]{3,}", (text or "").lower()))


# Bibliographic fields that must survive scoring / re-ranking (UI + governance depend on these).
_REFERENCE_METADATA_KEYS: Tuple[str, ...] = (
    "title",
    "year",
    "published",
    "venue",
    "citations",
    "url",
    "abstract",
    "summary",
    "snippet",
    "description",
    "authors",
    "author",
    "doi",
    "paperId",
    "corpusId",
    "id",
    "source",
    "externalIds",
)


def normalize_reference_record(ref: Dict[str, Any]) -> Dict[str, Any]:
    """Canonical ref shape for API/UI; map common provider aliases to title/year/url."""
    out = dict(ref or {})
    title = str(out.get("title") or "").strip()
    if not title or title.lower() == "unknown":
        for alt in ("paperTitle", "paper_title", "name", "display_name", "Title"):
            val = out.get(alt)
            if val and str(val).strip():
                title = str(val).strip()
                out["title"] = title
                break
    if not str(out.get("year", "")).strip() or str(out.get("year")).lower() == "unknown":
        for alt in ("publication_year", "pub_year", "Year"):
            if out.get(alt) is not None:
                out["year"] = str(out[alt])
                break
        if not str(out.get("year", "")).strip() and out.get("published"):
            out["year"] = str(out["published"])[:4]
    if not str(out.get("url", "")).strip():
        for alt in ("link", "pdf_url", "openAccessPdf", "URL"):
            if out.get(alt):
                out["url"] = str(out[alt])
                break
    if not out.get("abstract") and out.get("summary"):
        out["abstract"] = out["summary"]
    cites = out.get("citations")
    if cites is None or cites == "":
        for alt in ("citationCount", "cited_by_count", "citation_count"):
            if out.get(alt) is not None:
                out["citations"] = str(out[alt])
                break
    return out


def merge_scored_reference(ref: Dict[str, Any], scores: Dict[str, Any]) -> Dict[str, Any]:
    """Preserve bibliographic metadata when attaching multidimensional scores."""
    meta = normalize_reference_record(ref)
    merged = dict(meta)
    merged.update(scores)
    for key in _REFERENCE_METADATA_KEYS:
        if key in meta and meta.get(key) not in (None, ""):
            merged[key] = meta[key]
    if not str(merged.get("title", "")).strip():
        merged["title"] = str(meta.get("title") or ref.get("title") or "Unknown")
    return merged


def hydrate_ranked_references_metadata(
    ranked: List[Dict[str, Any]],
    source_refs: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Re-attach title/year/url from raw retrieval when scoring dropped bibliographic fields."""
    if not ranked or not source_refs:
        return [normalize_reference_record(r) for r in (ranked or []) if isinstance(r, dict)]

    by_title: Dict[str, Dict[str, Any]] = {}
    by_fp: Dict[str, Dict[str, Any]] = {}
    for raw in source_refs:
        if not isinstance(raw, dict):
            continue
        norm = normalize_reference_record(raw)
        t = str(norm.get("title", "")).strip().lower()
        if t:
            by_title[t] = norm
        fp = title_fingerprint(str(norm.get("title", "")))
        if fp:
            by_fp[fp] = norm

    out: List[Dict[str, Any]] = []
    for idx, row in enumerate(ranked):
        if not isinstance(row, dict):
            continue
        merged = normalize_reference_record(row)
        t = str(merged.get("title", "")).strip().lower()
        fp = title_fingerprint(str(merged.get("title", "")))
        donor = None
        if t and t not in ("unknown",) and t in by_title:
            donor = by_title[t]
        elif fp and fp in by_fp:
            donor = by_fp[fp]
        elif idx < len(source_refs):
            donor = normalize_reference_record(source_refs[idx])
        if donor:
            merged = merge_scored_reference(donor, merged)
        if not str(merged.get("title", "")).strip() or str(merged.get("title")).lower() == "unknown":
            continue
        out.append(merged)
    return out


def normalize_title(title: str) -> str:
    t = re.sub(r"\s+", " ", (title or "").strip().lower())
    t = re.sub(r"^(a|an|the)\s+", "", t)
    t = re.sub(r"[^a-z0-9\s]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def title_fingerprint(title: str) -> str:
    return re.sub(r"[^a-z0-9]", "", normalize_title(title))[:140]


def extract_paper_id(ref: Dict[str, Any]) -> str:
    for key in ("paperId", "corpusId", "id", "openalex_id", "externalIds"):
        val = ref.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip().lower()
        if isinstance(val, dict):
            for sub in ("SemanticScholar", "CorpusId", "DOI", "OpenAlex"):
                if val.get(sub):
                    return str(val[sub]).strip().lower()
    return ""


def extract_citation_fingerprint(ref: Dict[str, Any]) -> Set[str]:
    """Shared citation / reference ids for graph-overlap dedupe."""
    fps: Set[str] = set()
    pid = extract_paper_id(ref)
    if pid:
        fps.add(f"paper:{pid}")
    doi = extract_doi(ref)
    if doi:
        fps.add(f"doi:{doi}")
    for key in ("references", "citations", "cited_paper_ids"):
        raw = ref.get(key)
        if isinstance(raw, list):
            for item in raw[:40]:
                if isinstance(item, str) and item.strip():
                    fps.add(f"cite:{item.strip().lower()[:80]}")
                elif isinstance(item, dict):
                    cid = str(item.get("paperId") or item.get("id") or "")[:80]
                    if cid:
                        fps.add(f"cite:{cid.lower()}")
    return fps


def extract_doi(ref: Dict[str, Any]) -> str:
    for key in ("doi", "DOI", "externalIds", "external_ids"):
        val = ref.get(key)
        if isinstance(val, str) and val.strip():
            d = val.strip().lower()
            d = d.replace("https://doi.org/", "").replace("http://doi.org/", "")
            return d
        if isinstance(val, dict) and val.get("DOI"):
            return str(val["DOI"]).strip().lower()
    url = str(ref.get("url", "") or "")
    m = re.search(r"doi\.org/([^\s?#]+)", url, re.I)
    return m.group(1).lower() if m else ""


def extract_authors(ref: Dict[str, Any]) -> Set[str]:
    authors: Set[str] = set()
    raw = ref.get("authors") or ref.get("author")
    if isinstance(raw, list):
        for a in raw:
            if isinstance(a, dict):
                name = str(a.get("name", ""))
            else:
                name = str(a)
            last = name.strip().split()[-1].lower() if name.strip() else ""
            if len(last) > 2:
                authors.add(last)
    elif isinstance(raw, str) and raw.strip():
        for part in re.split(r"[,;]", raw):
            last = part.strip().split()[-1].lower()
            if len(last) > 2:
                authors.add(last)
    return authors


def title_similarity(a: str, b: str) -> float:
    fa, fb = title_fingerprint(a), title_fingerprint(b)
    if not fa or not fb:
        return 0.0
    if fa == fb:
        return 1.0
    if fa in fb or fb in fa:
        return 0.95
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def abstract_similarity(ref_a: Dict[str, Any], ref_b: Dict[str, Any]) -> float:
    aa = extract_abstract(ref_a)
    ab = extract_abstract(ref_b)
    if len(aa) < 80 or len(ab) < 80:
        return 0.0
    ta, tb = _tokens(aa[:2000]), _tokens(ab[:2000])
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _representative_score(ref: Dict[str, Any]) -> float:
    return float(ref.get("credibility_score", 0) or 0) + float(ref.get("composite_rank_score", 0) or 0) * 0.5


def resolve_literature_duplicates(refs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Each scientific contribution appears once. Keeps best representative per duplicate cluster.
    """
    rows = [dict(r) for r in (refs or []) if isinstance(r, dict) and str(r.get("title", "")).strip()]
    if not rows:
        return {"unique_refs": [], "duplicate_groups": [], "duplicates_removed": 0}

    title_thr = float(os.getenv("ORION_LIT_DEDUPE_TITLE_SIM", "0.93"))
    title_hard_thr = float(os.getenv("ORION_LIT_DEDUPE_TITLE_HARD", "0.97"))
    abstract_thr = float(os.getenv("ORION_LIT_DEDUPE_ABSTRACT_SIM", "0.82"))
    n = len(rows)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    dois: Dict[str, int] = {}
    fps: Dict[str, int] = {}
    paper_ids: Dict[str, int] = {}
    cite_buckets: Dict[str, List[int]] = defaultdict(list)
    for i, ref in enumerate(rows):
        doi = extract_doi(ref)
        if doi:
            if doi in dois:
                union(i, dois[doi])
            else:
                dois[doi] = i
        fp = title_fingerprint(str(ref.get("title", "")))
        if fp:
            if fp in fps:
                union(i, fps[fp])
            else:
                fps[fp] = i
        pid = extract_paper_id(ref)
        if pid:
            if pid in paper_ids:
                union(i, paper_ids[pid])
            else:
                paper_ids[pid] = i
        for cf in extract_citation_fingerprint(ref):
            if cf.startswith("cite:"):
                cite_buckets[cf].append(i)

    # Citation-graph overlap: shared citation fingerprints across papers
    cite_thr = int(os.getenv("ORION_LIT_DEDUPE_CITE_OVERLAP", "4"))
    for _cf, members in cite_buckets.items():
        if len(members) < 2:
            continue
        unique_m = list(dict.fromkeys(members))
        if len(unique_m) < 2:
            continue
        anchor = unique_m[0]
        for other in unique_m[1:]:
            shared = len(
                extract_citation_fingerprint(rows[anchor])
                & extract_citation_fingerprint(rows[other])
            )
            if shared >= cite_thr:
                union(anchor, other)

    embed_thr = float(os.getenv("ORION_LIT_DEDUPE_EMBED_SIM", "0.96"))
    title_gate = float(os.getenv("ORION_LIT_DEDUPE_EMBED_TITLE_GATE", "0.58"))
    if os.getenv("ORION_LIT_EMBED_DEDUPE", "false").strip().lower() in {"1", "true", "yes", "on"}:
        try:
            import numpy as np

            from semantic_engine.embeddings import batch_cosine_similarity, embed_texts_batched

            texts = [
                f"{rows[i].get('title', '')}\n{extract_abstract(rows[i])[:500]}"
                for i in range(n)
            ]
            vecs = embed_texts_batched(texts)
            for i in range(n):
                for j in range(i + 1, n):
                    if find(i) == find(j):
                        continue
                    ti = title_similarity(str(rows[i].get("title", "")), str(rows[j].get("title", "")))
                    ab = abstract_similarity(rows[i], rows[j])
                    if ti < title_gate and ab < abstract_thr * 0.9:
                        continue
                    sim_arr = batch_cosine_similarity(vecs[i : i + 1], vecs[j : j + 1])
                    sim = float(np.asarray(sim_arr).reshape(-1)[0])
                    if sim >= embed_thr:
                        union(i, j)
        except Exception:
            pass

    for i in range(n):
        for j in range(i + 1, n):
            if find(i) == find(j):
                continue
            ti = title_similarity(str(rows[i].get("title", "")), str(rows[j].get("title", "")))
            if ti >= title_hard_thr:
                union(i, j)
                continue
            if ti >= title_thr:
                auth_i, auth_j = extract_authors(rows[i]), extract_authors(rows[j])
                ab = abstract_similarity(rows[i], rows[j])
                if (auth_i and auth_j and auth_i & auth_j) or ab >= abstract_thr * 0.85:
                    union(i, j)
                    continue
            if ti >= 0.75:
                auth_i, auth_j = extract_authors(rows[i]), extract_authors(rows[j])
                if auth_i and auth_j and len(auth_i & auth_j) >= max(1, min(len(auth_i), len(auth_j)) // 2):
                    yi = str(rows[i].get("year", "") or rows[i].get("published", ""))[:4]
                    yj = str(rows[j].get("year", "") or rows[j].get("published", ""))[:4]
                    if yi and yj and yi == yj:
                        union(i, j)
                        continue
            if abstract_similarity(rows[i], rows[j]) >= abstract_thr:
                union(i, j)

    clusters: Dict[int, List[int]] = defaultdict(list)
    for i in range(n):
        clusters[find(i)].append(i)

    unique: List[Dict[str, Any]] = []
    groups: List[Dict[str, Any]] = []
    removed = 0

    for _root, members in clusters.items():
        if len(members) == 1:
            unique.append(rows[members[0]])
            continue
        best_i = max(members, key=lambda idx: _representative_score(rows[idx]))
        rep = dict(rows[best_i])
        dup_titles = [str(rows[m].get("title", ""))[:100] for m in members if m != best_i]
        rep["duplicate_resolution"] = "representative"
        rep["duplicate_cluster_size"] = len(members)
        rep["duplicate_variants_merged"] = dup_titles[:5]
        unique.append(rep)
        groups.append({"size": len(members), "kept_title": rep.get("title", ""), "merged": dup_titles})
        removed += len(members) - 1

    return {
        "unique_refs": unique,
        "duplicate_groups": groups,
        "duplicates_removed": removed,
        "input_count": n,
        "output_count": len(unique),
    }


def benchmark_lineage_validator(
    ref: Dict[str, Any],
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Ontology-native benchmark consistency scoring."""
    from evidence_intelligence import infer_benchmark_lineage
    from vstrict_lite import BENCHMARK_REGISTRY, route_benchmarks_for_ontology

    blob = f"{ref.get('title', '')}\n{extract_abstract(ref)}"
    bench = infer_benchmark_lineage(blob, topic)
    lock = ontology_lock or {}
    route = lock.get("benchmark_routing") or route_benchmarks_for_ontology(lock)
    reg_key = str(lock.get("registry_key", ""))
    reg = BENCHMARK_REGISTRY.get(reg_key, {})

    native_datasets = set(d.lower() for d in (route.get("datasets") or []))
    native_metrics = set(m.lower() for m in (route.get("metrics") or []))
    paper_datasets = [str(d).lower() for d in (ref.get("mentioned_datasets") or [])]
    paper_metrics = [str(m).lower() for m in (ref.get("reported_metrics") or [])]

    dataset_hit = any(
        any(nd in pd or pd in nd for nd in native_datasets) for pd in paper_datasets
    ) or any(nd in blob.lower() for nd in native_datasets)
    metric_hit = any(
        any(nm in pm or pm in nm for nm in native_metrics) for pm in paper_metrics
    ) or any(nm in blob.lower() for nm in native_metrics)

    forbidden_hit = False
    for forbidden in reg.get("forbidden", []):
        frag = str(forbidden).lower().strip()
        if len(frag) < 4:
            if re.search(rf"\b{re.escape(frag)}\b", blob.lower()):
                forbidden_hit = True
                break
        elif frag in blob.lower():
            forbidden_hit = True
            break
    route_forbidden = (route.get("forbidden") or []) if isinstance(route, dict) else []
    for forbidden in route_forbidden:
        frag = str(forbidden).lower().strip()
        if len(frag) >= 4 and frag in blob.lower():
            forbidden_hit = True
            break

    consistency = float(bench.get("benchmark_lineage_confidence", 0.4))
    score = 0.25
    if dataset_hit:
        score += 0.35
    if metric_hit:
        score += 0.25
    score += 0.15 * consistency
    if forbidden_hit:
        score *= 0.35

    return {
        "benchmark_relevance_score": round(min(1.0, score), 4),
        "benchmark_lineage_confidence": consistency,
        "dataset_native": dataset_hit,
        "metric_native": metric_hit,
        "cross_domain_benchmark_leak": forbidden_hit,
        "dominant_benchmark_family": bench.get("dominant_benchmark_family", ""),
    }


def stabilize_credibility_score(ref: Dict[str, Any], topic: str) -> Dict[str, Any]:
    """Deterministic credibility from venue, rigor, reproducibility — not embedding similarity."""
    from literature_governance import score_paper_credibility

    base = score_paper_credibility(ref)
    title = str(ref.get("title", ""))
    venue = str(ref.get("venue", ""))
    blob = f"{title}\n{extract_abstract(ref)}"

    repro = float(base.get("reproducibility_signal", 0) or 0)
    rigor = float(base.get("experimental_rigor", 0) or 0)
    bench = float(base.get("benchmark_influence", 0) or 0)
    venue_s = float(base.get("venue_prestige", 0) or 0)

    clarity = 0.2
    if any(k in blob.lower() for k in ("we propose", "we present", "experiment", "evaluation", "dataset")):
        clarity += 0.35
    if len(extract_abstract(ref)) > 120:
        clarity += 0.25

    deployment = 0.15
    if any(k in blob.lower() for k in ("latency", "real-time", "edge", "deployment", "throughput", "memory")):
        deployment += 0.45

    statistical = rigor
    if any(k in blob.lower() for k in ("p-value", "confidence interval", "significance", "std", "variance")):
        statistical = min(1.0, statistical + 0.2)

    stabilized = round(
        0.28 * venue_s
        + 0.22 * bench
        + 0.18 * repro
        + 0.14 * rigor
        + 0.10 * clarity
        + 0.08 * deployment,
        4,
    )
    stabilized = max(stabilized, float(base.get("credibility_score", 0) or 0) * 0.85)
    stabilized = min(1.0, stabilized)

    out = dict(base)
    out["credibility_score"] = stabilized
    out["credibility_stabilized"] = True
    out["deployment_realism_score"] = round(min(1.0, deployment), 4)
    out["statistical_validity_score"] = round(min(1.0, statistical), 4)
    out["methodological_clarity_score"] = round(min(1.0, clarity), 4)
    return out


def score_paper_multidimensional(
    ref: Dict[str, Any],
    topic: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    topic_tokens: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    """Independent scientific scores — relevance > raw semantic overlap."""
    tks = topic_tokens or _tokens(topic)
    title = str(ref.get("title", ""))
    venue = str(ref.get("venue", ""))
    blob = f"{title} {venue}\n{extract_abstract(ref)}"
    overlap = len(_tokens(blob).intersection(tks))
    overlap_norm = min(1.0, overlap / 5.0)

    cred = stabilize_credibility_score(ref, topic)
    bench_val = benchmark_lineage_validator(ref, topic, ontology_lock)
    try:
        from config.orion_x_benchmark_firewall import audit_benchmark_firewall

        firewall = audit_benchmark_firewall(blob, topic, ontology_lock)
        if firewall.get("violations"):
            bench_val["cross_domain_benchmark_leak"] = True
            bench_val["firewall_violations"] = list(firewall.get("violations") or [])[:8]
            bench_val["benchmark_relevance_score"] = round(
                float(bench_val.get("benchmark_relevance_score", 0) or 0) * 0.4,
                4,
            )
    except Exception:
        pass

    mission = (ontology_lock or {}).get("mission_ontology") or {}
    reg_key = str((ontology_lock or {}).get("registry_key", ""))
    ont_align = 0.35
    fam = str(ref.get("methodology_family", "")).lower()
    if reg_key and reg_key.replace("_", " ") in fam:
        ont_align = 0.85
    elif overlap >= 2:
        ont_align = 0.65
    ont_align = min(1.0, ont_align + 0.1 * float(bench_val.get("benchmark_relevance_score", 0)))

    meth_rel = 0.4
    if ref.get("methodology_confidence"):
        meth_rel = 0.35 + 0.55 * float(ref.get("methodology_confidence", 0))
    elif overlap >= 1:
        meth_rel = 0.55

    repro = float(cred.get("reproducibility_signal", 0) or 0.2)
    deploy = float(cred.get("deployment_realism_score", 0.2))
    cite_q = float(cred.get("citation_strength", 0.1)) if cred.get("citation_strength") else 0.25

    family_size = int(ref.get("methodology_family_size", 1) or 1)
    arch_size = int(ref.get("architecture_family_size", 1) or 1)
    redundancy_penalty = 1.0 / (family_size ** 0.5) if family_size > 1 else 1.0
    if arch_size > 3:
        redundancy_penalty *= 0.75
    methodology_uniqueness = round(min(1.0, meth_rel * redundancy_penalty), 4)
    novelty_rel = min(
        1.0,
        (0.5 * bench_val["benchmark_relevance_score"] + 0.3 * methodology_uniqueness + 0.2 * deploy)
        * redundancy_penalty,
    )

    # Scientific evidence hierarchy (weights sum to 1.0)
    w = {
        "benchmark": float(os.getenv("ORION_LIT_W_BENCHMARK_RIGOR", "0.22")),
        "repro": float(os.getenv("ORION_LIT_W_REPRODUCIBILITY", "0.16")),
        "ontology": float(os.getenv("ORION_LIT_W_ONTOLOGY", "0.18")),
        "deploy": float(os.getenv("ORION_LIT_W_DEPLOYMENT", "0.12")),
        "statistical": float(os.getenv("ORION_LIT_W_STATISTICAL", "0.10")),
        "methodology": float(os.getenv("ORION_LIT_W_METHODOLOGY", "0.10")),
        "semantic": float(os.getenv("ORION_LIT_W_SEMANTIC", "0.06")),
        "novelty": float(os.getenv("ORION_LIT_W_NOVELTY", "0.06")),
    }

    evidence_strength = round(
        w["benchmark"] * bench_val["benchmark_relevance_score"]
        + w["repro"] * repro
        + w["ontology"] * ont_align
        + w["deploy"] * deploy
        + w["statistical"] * float(cred.get("statistical_validity_score", 0.2))
        + w["methodology"] * meth_rel
        + w["semantic"] * overlap_norm
        + w["novelty"] * novelty_rel,
        4,
    )

    composite = round(
        0.55 * evidence_strength + 0.45 * float(cred.get("credibility_score", 0)),
        4,
    )

    scores = {
        **cred,
        **bench_val,
        "ontology_alignment_score": round(ont_align, 4),
        "methodology_relevance_score": round(meth_rel, 4),
        "methodology_uniqueness_score": methodology_uniqueness,
        "reproducibility_score": round(repro, 4),
        "citation_quality_score": round(cite_q, 4),
        "novelty_relevance_score": round(novelty_rel, 4),
        "evidence_strength_score": evidence_strength,
        "composite_rank_score": composite,
        "semantic_similarity_score": round(overlap_norm, 4),
        "topic_overlap": overlap,
        "methodology_redundancy_penalty": round(redundancy_penalty, 4),
        "relevance_score": composite,
    }
    return merge_scored_reference(ref, scores)


def collapse_methodology_families(refs: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Suppress redundant scoring inflation from near-identical methodology families."""
    fam_counts: Counter = Counter()
    for r in refs:
        key = str(r.get("methodology_group_id") or r.get("methodology_family") or "unknown")
        fam_counts[key] += 1

    arch_collapse: Dict[str, int] = {}
    arch_pat = re.compile(
        r"\b(yolo|detr|vit|transformer|unet|resnet|lstm|gru|cnn|bert|gpt|diffusion|xgboost)\b",
        re.I,
    )
    arch_groups: Dict[str, List[int]] = defaultdict(list)
    for i, r in enumerate(refs):
        blob = f"{r.get('title', '')} {r.get('methodology', '')}".lower()
        hits = list(dict.fromkeys(x.lower() for x in arch_pat.findall(blob)))
        key = hits[0] if hits else "generic"
        arch_groups[key].append(i)

    out: List[Dict[str, Any]] = []
    for i, r in enumerate(refs):
        row = dict(r)
        fam = str(row.get("methodology_group_id") or row.get("methodology_family") or "unknown")
        size = fam_counts[fam]
        row["methodology_family_size"] = size
        blob = f"{row.get('title', '')} {row.get('methodology', '')}".lower()
        hits = list(dict.fromkeys(x.lower() for x in arch_pat.findall(blob)))
        arch_key = hits[0] if hits else "generic"
        arch_size = len(arch_groups.get(arch_key, []))
        if size > 2:
            row["methodology_saturation"] = "high"
            row["novelty_relevance_score"] = round(
                float(row.get("novelty_relevance_score", 0.5)) / (size ** 0.45), 4
            )
        if arch_size > 3:
            row["architecture_family_size"] = arch_size
            row["novelty_relevance_score"] = round(
                float(row.get("novelty_relevance_score", 0.5)) * 0.75, 4
            )
        out.append(row)

    return out, {
        "family_distribution": dict(fam_counts.most_common(8)),
        "saturated_families": [k for k, v in fam_counts.items() if v >= 3],
    }


def cross_paper_consistency_engine(refs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Validate consistency and redundancy across the literature graph."""
    n = len(refs)
    evidence_clusters: List[Dict[str, Any]] = []
    contradictions: List[str] = []
    redundant_pairs = 0

    for i in range(n):
        for j in range(i + 1, min(n, i + 40)):
            ti = title_similarity(str(refs[i].get("title", "")), str(refs[j].get("title", "")))
            if ti >= 0.85:
                redundant_pairs += 1
                if len(evidence_clusters) < 8:
                    evidence_clusters.append(
                        {
                            "papers": [
                                str(refs[i].get("title", ""))[:80],
                                str(refs[j].get("title", ""))[:80],
                            ],
                            "title_similarity": round(ti, 3),
                        }
                    )
            m1 = set(str(refs[i].get("reported_metrics") or []))
            m2 = set(str(refs[j].get("reported_metrics") or []))
            if m1 and m2 and m1 != m2 and ti > 0.6:
                if ("RMSE" in m1 and "F1" in m2) or ("F1" in m1 and "RMSE" in m2):
                    contradictions.append(
                        f"metric_family_mismatch:{refs[i].get('title', '')[:40]} vs {refs[j].get('title', '')[:40]}"
                    )

    meth_redundant = sum(1 for r in refs if int(r.get("methodology_family_size", 1) or 1) >= 3)

    return {
        "redundant_title_pairs": redundant_pairs,
        "evidence_clusters": evidence_clusters,
        "metric_contradictions": contradictions[:6],
        "methodology_redundancy_count": meth_redundant,
        "cross_paper_consistency_ok": redundant_pairs < max(5, n // 2),
    }


def _dedupe_with_overmerge_guard(refs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Run dedupe; if embedding pass collapses too many distinct papers, retry without it."""
    dedupe = resolve_literature_duplicates(refs)
    n_in = len(refs or [])
    n_out = int(dedupe.get("output_count") or 0)
    min_keep_ratio = float(os.getenv("ORION_LIT_DEDUPE_MIN_KEEP_RATIO", "0.35"))
    if (
        n_in >= 8
        and n_out < max(5, int(n_in * min_keep_ratio))
        and os.getenv("ORION_LIT_EMBED_DEDUPE", "false").strip().lower() in {"1", "true", "yes", "on"}
    ):
        prev = os.environ.get("ORION_LIT_EMBED_DEDUPE")
        os.environ["ORION_LIT_EMBED_DEDUPE"] = "false"
        try:
            dedupe = resolve_literature_duplicates(refs)
            dedupe["overmerge_guard"] = True
            dedupe["embed_dedupe_disabled_retry"] = True
        finally:
            if prev is None:
                os.environ.pop("ORION_LIT_EMBED_DEDUPE", None)
            else:
                os.environ["ORION_LIT_EMBED_DEDUPE"] = prev
    return dedupe


def stabilize_literature_corpus(
    topic: str,
    refs: List[Dict[str, Any]],
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    strict: bool = True,
) -> Dict[str, Any]:
    """
    Full pipeline: dedupe → enrich → multi-score → family collapse → consistency → rank.
    """
    dedupe = _dedupe_with_overmerge_guard(refs)
    unique = dedupe["unique_refs"]
    contamination_dropped: List[str] = []
    try:
        from config.orion_x_research_document_quality import (
            filter_literature_contamination,
            research_document_quality_enabled,
        )

        if research_document_quality_enabled():
            unique, contamination_dropped = filter_literature_contamination(unique, topic)
    except ImportError:
        pass
    topic_tokens = _tokens(topic)

    scored: List[Dict[str, Any]] = []
    for ref in unique:
        enriched = enrich_reference_evidence(dict(ref), topic)
        multi = score_paper_multidimensional(
            enriched, topic, ontology_lock=ontology_lock, topic_tokens=topic_tokens
        )
        scored.append(multi)

    scored, family_meta = collapse_methodology_families(scored)
    consistency = cross_paper_consistency_engine(scored)

    min_score = float(
        os.getenv("ORION_LITERATURE_RANK_MIN_SCORE_STRICT" if strict else "ORION_LITERATURE_RANK_MIN_SCORE_RELAXED", "0.28")
    )
    min_cred = float(os.getenv("ORION_LIT_MIN_CREDIBILITY", "0.32"))

    drop_leak = bool(ontology_lock)
    env_drop_leak = os.getenv("ORION_LIT_DROP_BENCHMARK_LEAK", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    drop_leak = drop_leak or env_drop_leak
    if not drop_leak:
        try:
            from config.orion_x_validator_first import literature_drop_benchmark_leaks_enabled

            drop_leak = literature_drop_benchmark_leaks_enabled()
        except ImportError:
            pass
    filtered: List[Dict[str, Any]] = []
    for r in scored:
        if float(r.get("composite_rank_score", 0)) < min_score * 0.85:
            continue
        if float(r.get("credibility_score", 0)) < min_cred * 0.75 and float(
            r.get("ontology_alignment_score", 0)
        ) < 0.5:
            continue
        if drop_leak and r.get("cross_domain_benchmark_leak"):
            continue
        if r.get("cross_domain_benchmark_leak"):
            r["benchmark_leak_advisory"] = True
            r["composite_rank_score"] = round(
                float(r.get("composite_rank_score", 0)) * 0.82, 4
            )
        r["relevance_score"] = r.get("composite_rank_score")
        filtered.append(r)

    try:
        from integrations.literature.deep_literature_intelligence import (
            filter_shallow_and_noncontributing,
        )

        filtered, depth_dropped = filter_shallow_and_noncontributing(
            filtered, topic
        )
        if depth_dropped:
            family_meta = {
                **(family_meta or {}),
                "depth_filtered_count": len(depth_dropped),
            }
    except ImportError:
        pass
    try:
        from config.orion_x_zero_contamination import filter_low_credibility_refs

        filtered, cred_dropped = filter_low_credibility_refs(filtered, topic)
        if cred_dropped:
            family_meta = {
                **(family_meta or {}),
                "low_credibility_dropped": len(cred_dropped),
            }
    except ImportError:
        pass

    try:
        from orion_domain_immutability_core import filter_refs_ecosystem_firewall

        profile = ""
        if ontology_lock:
            graph = ontology_lock.get("immutable_ontology_graph") or {}
            dil = graph.get("domain_intelligence_lock") or ontology_lock.get("domain_intelligence_lock") or {}
            profile = str(dil.get("canonical_family") or ontology_lock.get("registry_key") or "")
        blocked = list((ontology_lock or {}).get("domain_immutability_lock", {}).get("blocked_terms") or [])
        if not blocked:
            blocked = list((ontology_lock or {}).get("failure_memory_lock", {}).get("blocked_terms") or [])
        filtered, eco_dropped = filter_refs_ecosystem_firewall(
            filtered,
            topic,
            profile=profile,
            ontology_lock=ontology_lock,
            blocked_terms=blocked,
        )
        if eco_dropped:
            family_meta = {
                **(family_meta or {}),
                "ecosystem_firewall_dropped": len(eco_dropped),
            }
    except ImportError:
        pass

    filtered.sort(
        key=lambda x: (
            float(x.get("composite_rank_score", 0)),
            float(x.get("evidence_strength_score", 0)),
            float(x.get("credibility_score", 0)),
        ),
        reverse=True,
    )

    min_ranked = int(os.getenv("ORION_LITERATURE_MIN_RANKED", "15"))
    try:
        from config.pipeline_performance import literature_min_ranked_refs

        min_ranked = literature_min_ranked_refs()
    except ImportError:
        pass
    floor_n = min(min_ranked, len(scored)) if scored else min_ranked
    if strict:
        floor_n = min(min_ranked, max(min_ranked // 2, len(scored) // 2)) if scored else min_ranked
    if len(filtered) < floor_n and scored:
        scored_sorted = sorted(
            scored,
            key=lambda x: (
                float(x.get("composite_rank_score", 0)),
                float(x.get("evidence_strength_score", 0)),
            ),
            reverse=True,
        )
        have = {str(r.get("title", "")).strip().lower() for r in filtered}
        for r in scored_sorted:
            t = str(r.get("title", "")).strip().lower()
            if t and t in have:
                continue
            row = dict(r)
            row["ranking_fallback"] = "relaxed_scientific_floor"
            row["relevance_score"] = row.get("composite_rank_score")
            filtered.append(row)
            have.add(t)
            if len(filtered) >= floor_n:
                break

    filtered = hydrate_ranked_references_metadata(filtered, refs)

    tier_meta: Dict[str, Any] = {}
    try:
        from zero_flaw_governance import high_tier_scientific_evidence_engine, zero_flaw_enabled

        if zero_flaw_enabled():
            filtered, tier_meta = high_tier_scientific_evidence_engine(filtered, strict=strict)
        else:
            from strong_scoring_governance import high_tier_evidence_filter, strong_scoring_enabled

            if strong_scoring_enabled():
                filtered, tier_meta = high_tier_evidence_filter(filtered, strict=strict)
    except ImportError:
        pass

    return {
        "ranked_refs": filtered,
        "duplicate_resolution": dedupe,
        "contamination_dropped": contamination_dropped,
        "methodology_families": family_meta,
        "cross_paper_consistency": consistency,
        "high_tier_evidence": tier_meta,
        "scoring_mode": "scientific_hierarchy",
        "input_count": len(refs or []),
        "unique_count": len(unique),
        "ranked_count": len(filtered),
    }


def refresh_literature_rank_scores(
    topic: str,
    refs: List[Dict[str, Any]],
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Re-score after methodology QIPSR labels (family collapse + composite refresh)."""
    topic_tokens = _tokens(topic)
    scored: List[Dict[str, Any]] = []
    for ref in refs or []:
        multi = score_paper_multidimensional(
            dict(ref), topic, ontology_lock=ontology_lock, topic_tokens=topic_tokens
        )
        scored.append(multi)
    scored, family_meta = collapse_methodology_families(scored)
    consistency = cross_paper_consistency_engine(scored)
    scored.sort(
        key=lambda x: (
            float(x.get("composite_rank_score", 0)),
            float(x.get("evidence_strength_score", 0)),
        ),
        reverse=True,
    )
    for r in scored:
        r["relevance_score"] = r.get("composite_rank_score")
    return scored, {
        "methodology_families": family_meta,
        "cross_paper_consistency": consistency,
        "rescored_after_methodology": True,
    }


def rank_literature_stabilized(
    topic: str,
    refs: List[Dict[str, Any]],
    *,
    strict: bool = True,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Drop-in replacement path for rank_literature_relevance with full stabilization."""
    if os.getenv("ORION_LIT_STABILIZATION", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        from agents.scientific_intelligence import _rank_literature_relevance_base

        return _rank_literature_relevance_base(
            topic,
            refs,
            strict=strict,
            ontology_lock=ontology_lock,
        )  # type: ignore[arg-type]

    bundle = stabilize_literature_corpus(topic, refs, ontology_lock=ontology_lock, strict=strict)
    ranked = bundle.get("ranked_refs") or []
    if ranked:
        return ranked
    from agents.scientific_intelligence import _rank_literature_relevance_base

    return _rank_literature_relevance_base(
        topic,
        refs,
        strict=strict,
        ontology_lock=ontology_lock,
    )  # type: ignore[arg-type]
