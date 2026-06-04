import type { LiteratureRef, OrionResult } from "../types/orion";
import { clusterDisplayName } from "./clusterLabels";
import { parseYear } from "./literatureGalaxyLayout";
import {
  literatureGraphFromResult,
  mergeContractIntoCytoscape,
} from "./literatureGraphContract";

export type CyElement = {
  data: Record<string, string | number>;
  classes?: string;
};

const MAX_PAPERS = 72;
const MAX_CLUSTERS = 8;

export const CLUSTER_PALETTE = [
  "#6366f1",
  "#22d3ee",
  "#34d399",
  "#fbbf24",
  "#fb7185",
  "#a78bfa",
  "#f472b6",
  "#38bdf8",
];

function refKey(r: LiteratureRef, i: number): string {
  const u = (r.url || "").trim();
  return u ? `p-${i}-${u.slice(-10)}` : `p-${i}`;
}

function clusterKey(r: LiteratureRef, labelMap?: Map<string, string>): string {
  return clusterDisplayName(r, labelMap).toLowerCase();
}

function topicCenterLabel(topic: string): string {
  const t = topic.trim() || "Research topic";
  return t.length > 44 ? `${t.slice(0, 42)}…` : t;
}

export function buildResearchCytoscapeElements(
  refs: LiteratureRef[],
  topic: string,
  yearMin: number,
  yearMax: number,
  labelMap?: Map<string, string>
): CyElement[] {
  const lo = Math.min(yearMin, yearMax);
  const hi = Math.max(yearMin, yearMax);
  const papers = refs
    .map((r, i) => ({ r, i, y: parseYear(r) }))
    .filter(({ y }) => y >= lo && y <= hi)
    .sort((a, b) => Number(b.r.relevance_score ?? 0) - Number(a.r.relevance_score ?? 0))
    .slice(0, MAX_PAPERS);

  const elements: CyElement[] = [];
  const missionId = "mission-root";
  elements.push({
    data: { id: missionId, label: topicCenterLabel(topic), kind: "mission" },
    classes: "node-mission",
  });

  const byCluster = new Map<string, typeof papers>();
  for (const item of papers) {
    const k = clusterKey(item.r, labelMap);
    const list = byCluster.get(k) ?? [];
    list.push(item);
    byCluster.set(k, list);
  }

  const clusters = [...byCluster.entries()]
    .sort((a, b) => b[1].length - a[1].length)
    .slice(0, MAX_CLUSTERS);

  clusters.forEach(([label, members], ci) => {
    const hubId = `hub-${ci}`;
    const color = CLUSTER_PALETTE[ci % CLUSTER_PALETTE.length];
    elements.push({
      data: {
        id: hubId,
        label,
        kind: "cluster",
        count: members.length,
        clusterName: label,
        clusterColor: color,
        clusterIndex: ci,
      },
      classes: `node-cluster node-cluster-${ci % CLUSTER_PALETTE.length}`,
    });
    elements.push({
      data: { id: `e-mh-${ci}`, source: missionId, target: hubId, kind: "RELATED_TO" },
      classes: "edge-hub",
    });

    members.forEach((item, pi) => {
      const id = refKey(item.r, item.i);
      const rel = Number(item.r.relevance_score ?? 0.5) || 0.5;
      const cit = parseInt(String(item.r.citations ?? "0"), 10) || 0;
      elements.push({
        data: {
          id,
          label: (item.r.title || "Untitled").trim(),
          kind: "paper",
          year: item.y,
          citations: cit,
          relevance: rel,
          family: label,
          clusterName: label,
        },
        classes: "node-paper",
      });
      elements.push({
        data: { id: `e-hp-${ci}-${pi}`, source: hubId, target: id, kind: "USES" },
        classes: "edge-paper",
      });
      if (pi > 0 && pi < 4) {
        const prev = refKey(members[pi - 1].r, members[pi - 1].i);
        elements.push({
          data: {
            id: `e-pp-${ci}-${pi}`,
            source: prev,
            target: id,
            kind: "CITES",
          },
          classes: "edge-citation",
        });
      }
    });
  });

  return elements;
}

export function buildResearchCytoscapeElementsFromResult(
  refs: LiteratureRef[],
  topic: string,
  yearMin: number,
  yearMax: number,
  result: OrionResult | null,
  labelMap?: Map<string, string>
): CyElement[] {
  const base = buildResearchCytoscapeElements(refs, topic, yearMin, yearMax, labelMap);
  const contract = literatureGraphFromResult(result);
  return mergeContractIntoCytoscape(base, contract);
}
