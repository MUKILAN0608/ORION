import type { LiteratureRef } from "../types/orion";
import { clusterDisplayName as resolveClusterName } from "./clusterLabels";

export function clusterDisplayName(
  ref: LiteratureRef,
  labelMap?: Map<string, string>
): string {
  return resolveClusterName(ref, labelMap);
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
      description: `${papers.length} papers share methods and themes in this strand. They connect to your mission as a group, then cite or extend one another within the strand.`,
    }));
}

export const GRAPH_EDGE_LEGEND = [
  { kind: "mission-link", label: "Topic → cluster", desc: "Research topic to methodology cluster." },
  { kind: "cluster-link", label: "Cluster → paper", desc: "Cluster membership edges." },
  { kind: "citation-link", label: "Paper ↔ paper", desc: "Related-work chain within cluster." },
] as const;
