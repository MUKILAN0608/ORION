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

  const clusterOf = (ref: LiteratureRef) => {
    const fam = (ref.methodology_family || ref.methodology || "general").slice(0, 48);
    return hashStr(fam) % 8;
  };

  const K = 8;
  const clusterAngles = Array.from({ length: K }, (_, k) => (2 * Math.PI * k) / K - Math.PI / 2);

  filtered.forEach(({ r, i }) => {
    const cid = clusterOf(r);
    const ca = clusterAngles[cid % K];
    const ringR = 180 + (cid % 3) * 40;
    const jitter = (hashStr((r.title || "") + String(i)) % 1000) / 1000;
    const spread = 55 + jitter * 35;
    const angle = ca + (jitter - 0.5) * 0.85;
    const cx = Math.cos(angle) * ringR;
    const cy = Math.sin(angle) * ringR;
    const rel = Number(r.relevance_score ?? 0.5) || 0.5;
    const cit = parseInt(String(r.citations ?? "0"), 10) || 0;
    const novelty = Math.min(1, rel * 0.7 + Math.min(cit, 200) / 400);
    const meth = String(r.methodology || "").toLowerCase();
    const contradiction = meth.includes("contradict") || meth.includes("inconsistent");
    const rPaper = 14 + rel * 22 + Math.min(cit / 80, 1) * 10;

    const paperId = `p-${i}`;
    nodes.push({
      id: paperId,
      kind: "paper",
      label: (r.title || "Untitled").slice(0, 72),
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

    const midX = cx + Math.cos(angle + Math.PI / 2) * (rPaper + 28);
    const midY = cy + Math.sin(angle + Math.PI / 2) * (rPaper + 28);
    if (r.methodology_family || r.methodology) {
      const mid = `m-${i}`;
      nodes.push({
        id: mid,
        kind: "methodology",
        label: (r.methodology_family || "Method").slice(0, 32),
        x: midX,
        y: midY,
        r: 8,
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
    datasets.slice(0, 1).forEach((ds, di) => {
      const did = `d-${i}-${di}`;
      nodes.push({
        id: did,
        kind: "dataset",
        label: String(ds).slice(0, 28),
        x: cx - Math.cos(angle) * (rPaper + 36),
        y: cy - Math.sin(angle) * (rPaper + 36),
        r: 7,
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

    if (r.benchmark_importance && cit > 20) {
      const bid = `b-${i}`;
      nodes.push({
        id: bid,
        kind: "benchmark",
        label: "Benchmark",
        x: cx + Math.cos(angle + 0.9) * (rPaper + 32),
        y: cy + Math.sin(angle + 0.9) * (rPaper + 32),
        r: 7,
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
        label: (r.domain_alignment || "Domain").slice(0, 20),
        x: cx + Math.cos(angle - 1.1) * (rPaper + 44),
        y: cy + Math.sin(angle - 1.1) * (rPaper + 44),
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
  for (let a = 0; a < papers.length; a++) {
    for (let b = a + 1; b < papers.length; b++) {
      const pa = papers[a];
      const pb = papers[b];
      const d = Math.hypot(pa.x - pb.x, pa.y - pb.y);
      if (pa.clusterId === pb.clusterId && d < 120) {
        edges.push({
          id: `sem-${pa.id}-${pb.id}`,
          from: pa.id,
          to: pb.id,
          kind: "semantic",
        });
      }
      if (d < 95 && (pa.citations > 50 || pb.citations > 50)) {
        edges.push({
          id: `cit-${pa.id}-${pb.id}`,
          from: pa.id,
          to: pb.id,
          kind: "citation",
        });
      }
      if (pa.contradiction && pb.contradiction && d < 200) {
        edges.push({
          id: `con-${pa.id}-${pb.id}`,
          from: pa.id,
          to: pb.id,
          kind: "contradiction",
        });
      }
    }
  }

  return { nodes, edges };
}

export const GALAXY_YEAR_MIN = 1995;
export const GALAXY_YEAR_MAX = new Date().getFullYear();
