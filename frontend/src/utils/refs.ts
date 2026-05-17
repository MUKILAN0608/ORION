import type { LiteratureRef, RefTableRow } from "../types/orion";

export function refsToTableRows(refs: LiteratureRef[]): RefTableRow[] {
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
      title: ref.title || "Unknown",
      year: String(year),
      citations,
      relevanceScore: rel,
      methodology,
      benchmarkImportance: benchmark || benchmarkImportance,
      domainAlignment: domainAlign,
      url: ref.url || "",
    };
  });
}

export function getReferences(result: { ranked_references?: LiteratureRef[]; literature_references?: LiteratureRef[] }): LiteratureRef[] {
  return result.ranked_references || result.literature_references || [];
}
