import type { LiteratureRef } from "../types/orion";

export type GalaxyNodeKind =
  | "paper"
  | "methodology"
  | "dataset"
  | "benchmark"
  | "domain"
  | "model"
  | "author";

export interface GalaxyNode {
  id: string;
  kind: GalaxyNodeKind;
  label: string;
  x: number;
  y: number;
  r: number;
  year: number;
  relevance: number;
  citations: number;
  novelty: number;
  pulse: number;
  contradiction: boolean;
  clusterId: number;
  refIndex: number;
}

export type GalaxyEdgeKind =
  | "citation"
  | "semantic"
  | "contradiction"
  | "dataset"
  | "methodology"
  | "benchmark";

export interface GalaxyEdge {
  id: string;
  from: string;
  to: string;
  kind: GalaxyEdgeKind;
}

function hashStr(s: string): number {
  let h = 0;
  for (let i = 0; i < s.length; i++) h = (Math.imul(31, h) + s.charCodeAt(i)) | 0;
  return Math.abs(h);
}

export function parseYear(ref: LiteratureRef): number {
  const y = ref.year;
  if (y != null && y !== "") {
    const n = parseInt(String(y).slice(0, 4), 10);
    if (!Number.isNaN(n)) return n;
  }
  const pub = ref.published;
  if (pub && /^\d{4}/.test(String(pub))) return parseInt(String(pub).slice(0, 4), 10);
  return 2020;
}

function clusterKey(ref: LiteratureRef): string {
  const parts = [
    ref.methodology_family,
    ref.methodology,
    ref.benchmark_family,
    ref.domain_alignment,
  ]
    .filter(Boolean)
    .map((s) => String(s).slice(0, 48).toLowerCase());
  return parts[0] || "general";
}

export function buildLiteratureGalaxy(
  refs: LiteratureRef[],
  yearMin: number,
  yearMax: number
): { nodes: GalaxyNode[]; edges: GalaxyEdge[] } {
  const lo = Math.min(yearMin, yearMax);
  const hi = Math.max(yearMin, yearMax);
  const filtered = refs
    .map((r, i) => ({ r, i, y: parseYear(r) }))
    .filter(({ y }) => y >= lo && y <= hi);

  const nodes: GalaxyNode[] = [];
  const edges: GalaxyEdge[] = [];

  const clusterKeys = [...new Set(filtered.map(({ r }) => clusterKey(r)))];
  const K = Math.max(6, Math.min(16, clusterKeys.length || 8));
  const clusterMap = new Map<string, number>();
  clusterKeys.forEach((key, idx) => clusterMap.set(key, idx % K));

  const clusterAngles = Array.from({ length: K }, (_, k) => (2 * Math.PI * k) / K - Math.PI / 2);
  const scale = Math.max(1, Math.sqrt(filtered.length / 12));

  filtered.forEach(({ r, i }) => {
    const cid = clusterMap.get(clusterKey(r)) ?? hashStr(clusterKey(r)) % K;
    const ca = clusterAngles[cid % K];
    const ringR = (200 + (cid % 4) * 55) * scale;
    const jitter = (hashStr((r.title || "") + String(i)) % 1000) / 1000;
    const spread = 65 + jitter * 45;
    const angle = ca + (jitter - 0.5) * 0.75;
    const cx = Math.cos(angle) * ringR;
    const cy = Math.sin(angle) * ringR;
    const rel = Number(r.relevance_score ?? 0.5) || 0.5;
    const cit = parseInt(String(r.citations ?? "0"), 10) || 0;
    const novelty = Math.min(1, rel * 0.7 + Math.min(cit, 200) / 400);
    const meth = String(r.methodology || "").toLowerCase();
    const contradiction = meth.includes("contradict") || meth.includes("inconsistent");
    const rPaper = 12 + rel * 20 + Math.min(cit / 80, 1) * 12;

    const paperId = `p-${i}`;
    nodes.push({
      id: paperId,
      kind: "paper",
      label: (r.title || "Untitled").slice(0, 88),
      x: cx,
      y: cy,
      r: rPaper,
      year: parseYear(r),
      relevance: rel,
      citations: cit,
      novelty,
      pulse: jitter,
      contradiction,
      clusterId: cid,
      refIndex: i,
    });

    const midX = cx + Math.cos(angle + Math.PI / 2) * (rPaper + 32);
    const midY = cy + Math.sin(angle + Math.PI / 2) * (rPaper + 32);
    if (r.methodology_family || r.methodology) {
      const mid = `m-${i}`;
      nodes.push({
        id: mid,
        kind: "methodology",
        label: (r.methodology_family || r.methodology || "Method").slice(0, 40),
        x: midX,
        y: midY,
        r: 7 + rel * 3,
        year: parseYear(r),
        relevance: rel * 0.9,
        citations: 0,
        novelty: novelty * 0.8,
        pulse: jitter * 0.5,
        contradiction: false,
        clusterId: cid,
        refIndex: i,
      });
      edges.push({
        id: `e-m-${i}`,
        from: paperId,
        to: mid,
        kind: "methodology",
      });
    }

    const datasets = r.mentioned_datasets || [];
    datasets.slice(0, 2).forEach((ds, di) => {
      const did = `d-${i}-${di}`;
      nodes.push({
        id: did,
        kind: "dataset",
        label: String(ds).slice(0, 36),
        x: cx - Math.cos(angle) * (rPaper + 40 + di * 18),
        y: cy - Math.sin(angle) * (rPaper + 40 + di * 18),
        r: 6 + di,
        year: parseYear(r),
        relevance: 0.4,
        citations: 0,
        novelty: 0.35,
        pulse: 0.3,
        contradiction: false,
        clusterId: cid,
        refIndex: i,
      });
      edges.push({ id: `e-ds-${i}-${di}`, from: paperId, to: did, kind: "dataset" });
    });

    const benchLabel = String(r.benchmark_family || r.reported_metrics?.[0] || "").trim();
    if (benchLabel || (r.benchmark_importance && cit > 10)) {
      const bid = `b-${i}`;
      nodes.push({
        id: bid,
        kind: "benchmark",
        label: (benchLabel || "Benchmark").slice(0, 36),
        x: cx + Math.cos(angle + 0.9) * (rPaper + 36),
        y: cy + Math.sin(angle + 0.9) * (rPaper + 36),
        r: 6 + Math.min(cit / 100, 1) * 4,
        year: parseYear(r),
        relevance: 0.55,
        citations: cit,
        novelty: 0.5,
        pulse: 0.4,
        contradiction: false,
        clusterId: cid,
        refIndex: i,
      });
      edges.push({ id: `e-b-${i}`, from: paperId, to: bid, kind: "benchmark" });
    }

    const domain = String(r.domain_alignment || "").toLowerCase();
    if (domain && domain !== "low") {
      const domId = `dom-${i}`;
      nodes.push({
        id: domId,
        kind: "domain",
        label: (r.domain_alignment || "Domain").slice(0, 28),
        x: cx + Math.cos(angle - 1.1) * (rPaper + 50),
        y: cy + Math.sin(angle - 1.1) * (rPaper + 50),
        r: 6,
        year: parseYear(r),
        relevance: 0.45,
        citations: 0,
        novelty: 0.4,
        pulse: 0.25,
        contradiction: false,
        clusterId: cid,
        refIndex: i,
      });
      edges.push({ id: `e-dom-${i}`, from: paperId, to: domId, kind: "semantic" });
    }
  });

  const papers = nodes.filter((n) => n.kind === "paper");
  const connectionThreshold = 140 * scale;
  for (let a = 0; a < papers.length; a++) {
    for (let b = a + 1; b < papers.length; b++) {
      const pa = papers[a];
      const pb = papers[b];
      const d = Math.hypot(pa.x - pb.x, pa.y - pb.y);
      const sameCluster = pa.clusterId === pb.clusterId;
      const yearClose = Math.abs(pa.year - pb.year) <= 4;
      if (sameCluster && d < connectionThreshold) {
        edges.push({
          id: `sem-${pa.id}-${pb.id}`,
          from: pa.id,
          to: pb.id,
          kind: "semantic",
        });
      } else if (yearClose && d < connectionThreshold * 0.65 && pa.relevance > 0.6 && pb.relevance > 0.6) {
        edges.push({
          id: `cit-${pa.id}-${pb.id}`,
          from: pa.id,
          to: pb.id,
          kind: "citation",
        });
      }
    }
  }

  return { nodes, edges };
}
