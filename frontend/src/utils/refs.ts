import type { LiteratureRef, RefTableRow } from "../types/orion";
import {
  clusterDisplayName,
  paperConnectionSummary,
  paperDrawback,
  paperTopicFocus,
} from "./literatureConnections";

export function refsToTableRows(
  refs: LiteratureRef[],
  topic = "",
  labelMap?: Map<string, string>
): RefTableRow[] {
  return refs.map((ref) => {
    let year = ref.year;
    if (year === undefined || year === null || year === "" || year === "Unknown") {
      const pub = ref.published;
      if (pub) {
        const ys = String(pub).trim();
        year = ys.length >= 4 && /^\d{4}/.test(ys) ? ys.slice(0, 4) : ys;
      } else {
        year = "Unknown";
      }
    }
    const citations = parseInt(String(ref.citations ?? "0").trim() || "0", 10) || 0;
    const rel = Number(ref.relevance_score ?? 0) || 0;
    const domainAlign =
      ref.domain_alignment ||
      (rel >= 0.75 ? "High" : rel >= 0.5 ? "Moderate" : "Low");
    const benchmarkImportance =
      ref.benchmark_importance ||
      (citations >= 100 ? "High" : citations >= 25 ? "Medium" : "Emerging");

    const family = (ref.methodology_family || "").trim();
    const paper = (ref.methodology || "").trim();
    const methodology =
      family && paper && family !== paper
        ? `${family} — ${paper.slice(0, 100)}`
        : family || paper;
    const metrics = (ref.reported_metrics || []).join(", ");
    const datasets = (ref.mentioned_datasets || []).join(", ");
    const benchmark =
      [datasets, metrics].filter(Boolean).join(" · ") || benchmarkImportance;

    return {
      title: (ref.title || "Unknown").trim(),
      year: String(year),
      citations,
      relevanceScore: rel,
      methodology,
      benchmarkImportance: benchmark || benchmarkImportance,
      domainAlignment: domainAlign,
      url: ref.url || "",
      cluster: clusterDisplayName(ref, labelMap),
      connection: paperConnectionSummary(ref, topic, labelMap),
      paperTopic: paperTopicFocus(ref),
      drawback: paperDrawback(ref),
    };
  });
}

const REF_MERGE_CAP = 250;

function refDedupeKey(r: LiteratureRef): string {
  const u = (r.url || "").trim().toLowerCase();
  if (u) return `u:${u}`;
  const t = (r.title || "").trim().toLowerCase();
  return `t:${t.slice(0, 160)}`;
}

/** Ranked list only (legacy / single-source). */
export function getReferences(result: {
  ranked_references?: LiteratureRef[];
  literature_references?: LiteratureRef[];
}): LiteratureRef[] {
  return result.ranked_references || result.literature_references || [];
}

/**
 * Merges ranked + full literature lists, dedupes by URL/title, keeps higher relevance,
 * caps at {@link REF_MERGE_CAP} for UI performance.
 */
export function getMergedReferences(result: {
  ranked_references?: LiteratureRef[];
  literature_references?: LiteratureRef[];
}): LiteratureRef[] {
  const ranked = result.ranked_references || [];
  const lit = result.literature_references || [];
  const map = new Map<string, LiteratureRef>();
  const upsert = (r: LiteratureRef) => {
    const k = refDedupeKey(r);
    const prev = map.get(k);
    if (!prev) {
      map.set(k, r);
      return;
    }
    const a = Number(prev.relevance_score ?? 0) || 0;
    const b = Number(r.relevance_score ?? 0) || 0;
    map.set(k, b > a ? r : prev);
  };
  for (const r of ranked) upsert(r);
  for (const r of lit) upsert(r);
  return Array.from(map.values()).slice(0, REF_MERGE_CAP);
}
