import type { LiteratureRef, OrionResult } from "../types/orion";
import { sanitizeResearchText } from "./sanitizeReport";

function str(v: unknown, max = 12000): string {
  if (v == null) return "";
  if (typeof v === "string") return sanitizeResearchText(v).slice(0, max);
  return sanitizeResearchText(String(v)).slice(0, max);
}

function refFinding(ref: LiteratureRef): string {
  for (const key of ["key_finding", "finding", "summary", "abstract", "mission_relevance_rationale"] as const) {
    const val = ref[key];
    if (typeof val === "string" && val.trim()) return val.trim().slice(0, 280);
  }
  const meth = (ref.methodology_family || ref.methodology || "").trim();
  const datasets = (ref.mentioned_datasets || []).slice(0, 3).join(", ");
  const metrics = (ref.reported_metrics || []).slice(0, 4).join(", ");
  const parts: string[] = [];
  if (meth) parts.push(`Demonstrates ${meth}`);
  if (datasets) parts.push(`on ${datasets}`);
  if (metrics) parts.push(`reporting ${metrics}`);
  return parts.join(" ").slice(0, 280);
}

function refLimitation(ref: LiteratureRef): string {
  for (const key of ["limitations", "weaknesses", "methodology_limitations"] as const) {
    const val = ref[key];
    if (typeof val === "string" && val.trim()) return val.trim().slice(0, 220);
    if (Array.isArray(val) && val.length) return val.map(String).join("; ").slice(0, 220);
  }
  const rel = Number(ref.relevance_score ?? 0);
  if (rel > 0 && rel < 0.55) return "Peripheral mission alignment; deployment evidence is limited.";
  if (!(ref.reported_metrics || []).length) return "Evaluation metrics are under-documented.";
  return "";
}

export function buildLiteratureFindingsBlock(result: OrionResult, topic: string): string {
  const dedicated = str((result as { literature_review_narrative?: string }).literature_review_narrative, 9000);
  if (dedicated.includes("[1]") && dedicated.toLowerCase().includes("key finding")) {
    return dedicated;
  }

  const refs = (result.ranked_references || result.literature_references || []) as LiteratureRef[];
  const clusters = (result.cluster_names || []).slice(0, 6);
  const lines: string[] = [
    `Literature review for ${topic}`,
    "",
    clusters.length ? `Evidence clusters: ${clusters.join(", ")}.` : "",
    `The ranked corpus contains ${refs.length} anchor papers selected for mission alignment.`,
    "",
  ].filter(Boolean);

  refs.slice(0, 14).forEach((ref, idx) => {
    const title = (ref.title || "Untitled").trim();
    const venue = (ref.venue || ref.journal || "").trim();
    const year = String(ref.year || ref.published || "n.d.");
    const cites = String(ref.citations ?? "0");
    const cluster = (ref.cluster_label || ref.methodology_group_id || "").trim();
    const finding = refFinding(ref);
    const limitation = refLimitation(ref);
    const meth = (ref.methodology_family || ref.methodology || "").trim();

    lines.push(`[${idx + 1}] ${title}`);
    lines.push(`    ${venue || "Venue n/a"} (${year}) · Citations: ${cites}${cluster ? ` · Cluster: ${cluster}` : ""}`);
    if (meth) lines.push(`    Methodology: ${meth}`);
    if (finding) lines.push(`    Key finding: ${finding}`);
    if (limitation) lines.push(`    Limitation: ${limitation}`);
    lines.push("");
  });

  if (dedicated && !lines.join("\n").includes(dedicated.slice(0, 80))) {
    lines.push("Reviewer synthesis:", dedicated);
  }
  return lines.join("\n").trim();
}

export function buildReferencesBlock(result: OrionResult): string {
  const section = str((result as { references_section?: string }).references_section, 12000);
  if (section.trim()) return section;

  const refs = (result.ranked_references || result.literature_references || []) as LiteratureRef[];
  if (!refs.length) return "No ranked references available for this run.";

  return refs
    .slice(0, 40)
    .map((ref, i) => {
      const title = (ref.title || "Untitled").trim();
      const venue = (ref.venue || ref.journal || "").trim();
      const year = String(ref.year || ref.published || "n.d.");
      const url = (ref.url || ref.doi || "").trim();
      return `[${i + 1}] ${title}. ${venue ? `*${venue}*, ` : ""}${year}.${url ? ` ${url}` : ""}`;
    })
    .join("\n");
}

export function buildNoveltyBlock(result: OrionResult): string {
  const nov = str(result.novelty || result.novelty_validation, 8000);
  if (nov.toLowerCase().includes("novelty relative to anchor literature")) return nov;
  const refs = (result.ranked_references || []).slice(0, 3) as LiteratureRef[];
  if (!refs.length) return nov;
  const extras = refs
    .map((ref) => {
      const title = (ref.title || "Untitled").slice(0, 90);
      const lim = refLimitation(ref);
      return lim ? `- Versus [${title}]: addresses ${lim}` : "";
    })
    .filter(Boolean);
  if (!extras.length) return nov;
  return [nov, "", "Novelty relative to anchor literature:", ...extras].join("\n");
}
