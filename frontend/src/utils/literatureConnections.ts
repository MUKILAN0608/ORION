import type { LiteratureRef } from "../types/orion";
import { clusterDisplayName as resolveClusterName } from "./clusterLabels";

export function clusterDisplayName(
  ref: LiteratureRef,
  labelMap?: Map<string, string>
): string {
  return resolveClusterName(ref, labelMap);
}

/** Primary scientific focus of the paper (for literature table). */
export function paperTopicFocus(ref: LiteratureRef): string {
  const family = (ref.methodology_family || "").trim();
  if (family) return family;
  const meth = (ref.methodology || "").trim();
  if (meth && meth.length < 120) return meth;
  const title = (ref.title || "Untitled").trim();
  return title.length > 100 ? `${title.slice(0, 98)}…` : title;
}

/** Limitations / drawbacks for literature comparison column. */
export function paperDrawback(ref: LiteratureRef): string {
  const rel = Number(ref.relevance_score ?? 0);
  const parts: string[] = [];
  if (rel < 0.45) parts.push("Weak mission alignment — peripheral to core ontology.");
  else if (rel < 0.65) parts.push("Partial coverage of operational requirements.");
  const cites = parseInt(String(ref.citations ?? "0"), 10) || 0;
  if (cites < 8) parts.push("Limited citation impact or narrow venue.");
  if (!(ref.reported_metrics || []).length) parts.push("Evaluation metrics not clearly documented.");
  const bench = (ref.benchmark_importance || "").toLowerCase();
  if (bench === "emerging") parts.push("Benchmark lineage still maturing.");
  if (!parts.length) return "Suitable supporting evidence; validate claims against mission benchmarks.";
  return parts.join(" ");
}

export function paperConnectionSummary(
  ref: LiteratureRef,
  topic: string,
  labelMap?: Map<string, string>
): string {
  const cluster = clusterDisplayName(ref, labelMap);
  const rel = Number(ref.relevance_score ?? 0);
  const parts: string[] = [`Assigned to cluster “${cluster}”.`];
  if (rel >= 0.75) parts.push("Strong topical alignment.");
  else if (rel >= 0.5) parts.push("Moderate alignment with the research question.");
  else parts.push("Peripheral contextual evidence.");
  const meth = (ref.methodology || "").trim();
  if (meth) parts.push(`Method: ${meth.slice(0, 100)}`);
  const tw = topic.split(/\s+/).find((w) => w.length > 3)?.toLowerCase();
  if (tw && cluster.toLowerCase().includes(tw)) {
    parts.push("Lexical overlap with research topic.");
  }
  return parts.join(" ");
}

export type ClusterSummary = {
  id: string;
  name: string;
  count: number;
  description: string;
};

export function buildClusterSummaries(
  refs: LiteratureRef[],
  labelMap?: Map<string, string>
): ClusterSummary[] {
  const map = new Map<string, LiteratureRef[]>();
  for (const r of refs) {
    const k = clusterDisplayName(r, labelMap);
    const list = map.get(k) ?? [];
    list.push(r);
    map.set(k, list);
  }
  return [...map.entries()]
    .sort((a, b) => b[1].length - a[1].length)
    .map(([name, papers], i) => ({
      id: `cluster-${i}`,
      name,
      count: papers.length,
      description:
        labelMap?.get(`rationale::${name}`) ||
        `${papers.length} papers share methodology, operational objectives, and benchmark lineage in this strand — ontology-aligned to your mission, not semantic-neighbor expansion.`,
    }));
}

export const GRAPH_EDGE_LEGEND = [
  { kind: "mission-link", label: "Topic → cluster", desc: "Research topic to methodology cluster." },
  { kind: "cluster-link", label: "Cluster → paper", desc: "Cluster membership edges." },
  { kind: "citation-link", label: "Paper ↔ paper", desc: "Related-work chain within cluster." },
] as const;
