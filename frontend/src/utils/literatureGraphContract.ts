import type { LiteratureRef, OrionResult } from "../types/orion";
import type { KnowledgeEdge, KnowledgeGraph, KnowledgeNode } from "./knowledgeGraph";
import type { CyElement } from "./researchCytoscapeGraph";
import { CLUSTER_PALETTE } from "./researchCytoscapeGraph";

export type LiteratureGraphContract = {
  nodes?: Array<Record<string, unknown>>;
  edges?: Array<Record<string, unknown>>;
  cluster_count?: number;
  paper_count?: number;
  layout_hints?: {
    scale_mode?: string;
    avoid_overlap?: boolean;
    show_methodology_evolution?: boolean;
    show_temporal_lineage?: boolean;
    show_citation_influence?: boolean;
  };
};

function truncate(s: string, n: number): string {
  const t = s.trim();
  if (t.length <= n) return t;
  return `${t.slice(0, n - 1)}…`;
}

function contractEdgeKind(raw: string): KnowledgeEdge["kind"] {
  const t = raw.toLowerCase();
  if (t.includes("citation") || t.includes("influence")) return "citation";
  if (t.includes("methodology") || t.includes("evolution") || t.includes("cluster")) return "methodology";
  if (t.includes("temporal") || t.includes("lineage")) return "semantic";
  return "mission";
}

export function literatureGraphFromResult(result: OrionResult | null): LiteratureGraphContract | null {
  const g = result?.literature_graph;
  if (!g || !Array.isArray(g.nodes) || g.nodes.length < 2) return null;
  return g as LiteratureGraphContract;
}

/** Map backend literature_graph contract → knowledge graph for workspace panels. */
export function knowledgeGraphFromContract(
  topic: string,
  contract: LiteratureGraphContract | null,
  refs: LiteratureRef[],
  result: OrionResult | null
): KnowledgeGraph {
  if (!contract?.nodes?.length) {
    return { nodes: [], edges: [] };
  }

  const nodes: KnowledgeNode[] = [];
  const edges: KnowledgeEdge[] = [];
  const seen = new Set<string>();

  for (const raw of contract.nodes) {
    const id = String(raw.id || "").trim();
    if (!id || seen.has(id)) continue;
    seen.add(id);
    const type = String(raw.type || "paper").toLowerCase();
    const kind: KnowledgeNode["kind"] =
      type === "mission"
        ? "topic"
        : type === "cluster"
          ? "concept"
          : type === "paper"
            ? "paper"
            : "concept";
    const label = truncate(
      String(raw.label || raw.title || id),
      kind === "topic" ? 48 : 42
    );
    nodes.push({
      id,
      label,
      kind,
      group: type === "cluster" ? String(raw.label || "cluster") : undefined,
      relevance:
        typeof raw.relevance_score === "number"
          ? Number(raw.relevance_score)
          : undefined,
      hypothesis: Boolean(raw.novelty_contribution),
      contradiction: String(raw.limitations || "")
        .toLowerCase()
        .includes("contradict"),
    });
  }

  let edgeIdx = 0;
  for (const raw of contract.edges || []) {
    const source = String(raw.source || "").trim();
    const target = String(raw.target || "").trim();
    if (!source || !target || !seen.has(source) || !seen.has(target)) continue;
    const kind = contractEdgeKind(String(raw.type || ""));
    edges.push({
      id: `contract-e-${edgeIdx++}`,
      source,
      target,
      kind,
    });
  }

  if (nodes.length < 2) {
    return { nodes: [], edges: [] };
  }

  return { nodes, edges };
}

const CY_EDGE_CLASS: Record<string, string> = {
  "paper-membership": "edge-paper",
  "cluster-membership": "edge-hub",
  "cross-cluster-citation": "edge-citation",
  "methodology-evolution": "edge-citation",
  "temporal-lineage": "edge-citation",
  "citation-influence": "edge-citation",
};

/** Merge contract topology into cytoscape elements (fcose mindmap). */
export function mergeContractIntoCytoscape(
  elements: CyElement[],
  contract: LiteratureGraphContract | null
): CyElement[] {
  if (!contract?.nodes?.length) return elements;

  const existingIds = new Set(elements.map((e) => String(e.data.id)));
  const out = [...elements];
  let edgeIdx = 0;

  const clusterNodes = (contract.nodes || []).filter((n) => String(n.type) === "cluster");
  clusterNodes.forEach((raw, ci) => {
    const id = String(raw.id || `contract-cluster-${ci}`);
    if (existingIds.has(id)) return;
    const label = truncate(String(raw.label || "Cluster"), 56);
    const color = CLUSTER_PALETTE[ci % CLUSTER_PALETTE.length];
    out.push({
      data: {
        id,
        label,
        kind: "cluster",
        clusterName: label,
        clusterColor: color,
        clusterIndex: ci,
      },
      classes: `node-cluster node-cluster-${ci % CLUSTER_PALETTE.length}`,
    });
    existingIds.add(id);
  });

  for (const raw of contract.nodes || []) {
    if (String(raw.type) !== "paper") continue;
    const id = String(raw.id || "");
    if (!id || existingIds.has(id)) continue;
    out.push({
      data: {
        id,
        label: truncate(String(raw.label || raw.title || "Paper"), 120),
        kind: "paper",
        year: Number(raw.year) || 0,
        citations: Number(raw.citations) || 0,
        relevance: Number(raw.relevance_score) || 0.5,
        family: String(raw.cluster || ""),
        clusterName: String(raw.methodology || ""),
      },
      classes: "node-paper",
    });
    existingIds.add(id);
  }

  for (const raw of contract.edges || []) {
    const source = String(raw.source || "");
    const target = String(raw.target || "");
    if (!source || !target || !existingIds.has(source) || !existingIds.has(target)) continue;
    const edgeType = String(raw.type || "link");
    const eid = `contract-${edgeIdx++}`;
    if (out.some((e) => e.data.id === eid)) continue;
    out.push({
      data: { id: eid, source, target, kind: edgeType },
      classes: CY_EDGE_CLASS[edgeType] || "edge-citation",
    });
  }

  return out;
}

export function maxCorpusScale(contract: LiteratureGraphContract | null, refCount: number): number {
  const hints = contract?.layout_hints;
  const papers = contract?.paper_count ?? refCount;
  if (hints?.scale_mode === "dynamic_corpus") {
    return Math.max(1, Math.min(2.4, Math.sqrt(papers / 12)));
  }
  return Math.max(1, Math.min(1.8, Math.sqrt(refCount / 16)));
}
