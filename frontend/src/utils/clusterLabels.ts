import type { LiteratureRef, OrionResult } from "../types/orion";

const INVALID_CLUSTER =
  /\b(qipsr_embedding|intelligent systems|smart analytics|generalized analytics|autonomous systems|advanced ai|predictive intelligence|edge intelligence|anomaly ecosystem|monitoring ai|literature cluster|methodology group \d)\b/i;

function cleanLabel(raw: string): string {
  const t = raw.trim();
  if (!t) return "";
  const lower = t.toLowerCase();
  if (lower === "general" || lower === "unknown" || lower === "method" || t.length < 4) return "";
  if (/^methodology_group_\d+$/i.test(t)) return "";
  if (INVALID_CLUSTER.test(t)) return "";
  return t.length > 72 ? `${t.slice(0, 70)}…` : t;
}

/** Build group_id / family key → display label from pipeline clusters. */
export function buildClusterLabelMap(result: OrionResult | null): Map<string, string> {
  const map = new Map<string, string>();
  if (!result) return map;

  const lit = (result.literature_intelligence || {}) as Record<string, unknown>;
  const families = lit.methodology_families as Record<string, unknown> | undefined;
  if (families && typeof families === "object") {
    for (const [key, val] of Object.entries(families)) {
      if (typeof val === "object" && val !== null) {
        const label = (val as { label?: string; name?: string }).label || (val as { name?: string }).name;
        if (label) map.set(key, cleanLabel(String(label)));
      }
    }
  }

  const bundle = (result as { methodology_bundle?: { clusters?: unknown[] } }).methodology_bundle;
  const clusters = bundle?.clusters ?? (lit.clusters as unknown[] | undefined);
  if (Array.isArray(clusters)) {
    for (const c of clusters) {
      if (!c || typeof c !== "object") continue;
      const row = c as Record<string, unknown>;
      const label = cleanLabel(String(row.label || row.name || ""));
      const gid = String(row.methodology_group_id || row.cluster_id || "");
      const rationale = String(row.cluster_rationale || "").trim();
      if (label && gid) map.set(gid, label);
      if (rationale && label) map.set(`rationale::${label}`, rationale);
      if (label) map.set(label.toLowerCase(), label);
    }
  }

  const evidence = lit.evidence_clusters as unknown[] | undefined;
  if (Array.isArray(evidence)) {
    for (const c of evidence) {
      if (!c || typeof c !== "object") continue;
      const row = c as Record<string, unknown>;
      const label = cleanLabel(String(row.label || row.theme || ""));
      if (label) map.set(String(row.id || label), label);
    }
  }

  return map;
}

export function clusterDisplayName(ref: LiteratureRef, labelMap?: Map<string, string>): string {
  const gid = (ref.methodology_group_id || "").trim();
  if (gid && labelMap?.has(gid)) return labelMap.get(gid)!;

  const fam = cleanLabel((ref.methodology_family || "").trim());
  if (fam) {
    const lk = fam.toLowerCase();
    if (labelMap?.has(lk)) return labelMap.get(lk)!;
    if (labelMap?.has(fam)) return labelMap.get(fam)!;
    return fam;
  }

  const meth = (ref.methodology || "").trim();
  if (meth.length > 12) {
    const short = meth.split(/[.—]/)[0]?.trim() || meth.slice(0, 48);
    const c = cleanLabel(short);
    if (c) return c;
  }

  const title = (ref.title || "").trim();
  if (title) {
    const words = title.split(/\s+/).slice(0, 4).join(" ");
    if (words.length > 8) return `${words}…`;
  }

  return "Thematic strand";
}
