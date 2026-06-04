import type { LiteratureRef, OrionResult } from "../types/orion";
import {
  knowledgeGraphFromContract,
  literatureGraphFromResult,
} from "./literatureGraphContract";

export type GraphNodeKind = "topic" | "paper" | "concept" | "hypothesis";

export type KnowledgeNode = {
  id: string;
  label: string;
  kind: GraphNodeKind;
  group?: string;
  hypothesis?: boolean;
  contradiction?: boolean;
  relevance?: number;
};

export type KnowledgeEdge = {
  id: string;
  source: string;
  target: string;
  kind: "mission" | "citation" | "methodology" | "semantic";
};

export type KnowledgeGraph = {
  nodes: KnowledgeNode[];
  edges: KnowledgeEdge[];
};

type CollapseBranch = {
  branch_id?: string;
  text?: string;
  ontology?: string;
  suppressed?: boolean;
  composite_confidence?: number;
  probability?: number;
};

function truncate(s: string, n: number): string {
  const t = s.trim();
  if (t.length <= n) return t;
  return `${t.slice(0, n - 1)}…`;
}

function branchesFromCollapse(result: OrionResult | null): CollapseBranch[] {
  const sc = result?.semantic_collapse as Record<string, unknown> | undefined;
  if (!sc) return [];
  const raw =
    (sc.survivors as CollapseBranch[] | undefined) ||
    (sc.branches as CollapseBranch[] | undefined) ||
    (sc.hypotheses as CollapseBranch[] | undefined);
  if (!Array.isArray(raw)) return [];
  const dominant = sc.dominant_interpretation;
  const list = raw.filter((b) => b && typeof b === "object" && !b.suppressed);
  if (list.length === 0 && typeof dominant === "string" && dominant.trim()) {
    return [{ text: dominant, composite_confidence: Number(sc.collapse_confidence ?? 0.7) }];
  }
  return list;
}

export function buildKnowledgeGraph(
  topic: string,
  refs: LiteratureRef[],
  result: OrionResult | null
): KnowledgeGraph {
  const nodes: KnowledgeNode[] = [];
  const edges: KnowledgeEdge[] = [];
  const mission = truncate(topic || result?.mission || "Research mission", 42);

  nodes.push({
    id: "topic",
    label: mission,
    kind: "topic",
  });

  const papers = refs.slice(0, Math.min(refs.length, 96));
  const groupMap = new Map<string, string[]>();

  papers.forEach((ref, i) => {
    const id = `paper-${i}`;
    const label = truncate(ref.title || "Untitled", 40);
    const group =
      (ref.methodology_group_id || ref.methodology_family || "general").trim() || "general";
    const methodology = String(ref.methodology || "").toLowerCase();
    const risk = String(ref.benchmark_importance || "").toLowerCase().includes("risk");

    nodes.push({
      id,
      label,
      kind: "paper",
      group,
      relevance: Number(ref.relevance_score ?? 0),
      hypothesis: methodology.includes("hypothesis"),
      contradiction: methodology.includes("contradict") || risk,
    });

    edges.push({
      id: `e-mission-${id}`,
      source: "topic",
      target: id,
      kind: "mission",
    });

    const list = groupMap.get(group) ?? [];
    list.push(id);
    groupMap.set(group, list);
  });

  for (const [, ids] of groupMap) {
    for (let i = 0; i < ids.length - 1; i++) {
      edges.push({
        id: `e-method-${ids[i]}-${ids[i + 1]}`,
        source: ids[i],
        target: ids[i + 1],
        kind: "methodology",
      });
    }
  }

  const branches = branchesFromCollapse(result).slice(0, 8);
  branches.forEach((br, i) => {
    const text = String(br.text || "").trim();
    if (!text) return;
    const id = `concept-${i}`;
    const conf = Number(br.composite_confidence ?? br.probability ?? 0);
    nodes.push({
      id,
      label: truncate(text, 44),
      kind: conf >= 0.6 ? "hypothesis" : "concept",
      group: String(br.ontology || "semantic"),
      hypothesis: conf >= 0.55,
    });
    edges.push({
      id: `e-semantic-topic-${id}`,
      source: "topic",
      target: id,
      kind: "semantic",
    });
    const paperIdx = i % Math.max(papers.length, 1);
    if (papers.length) {
      edges.push({
        id: `e-semantic-paper-${id}`,
        source: id,
        target: `paper-${paperIdx}`,
        kind: "semantic",
      });
    }
  });

  if (!branches.length && result?.hypotheses && typeof result.hypotheses === "string") {
    const chunks = result.hypotheses
      .split(/\n+/)
      .map((s) => s.replace(/^[-*•]\s*/, "").trim())
      .filter((s) => s.length > 12)
      .slice(0, 4);
    chunks.forEach((text, i) => {
      const id = `hyp-${i}`;
      nodes.push({ id, label: truncate(text, 44), kind: "hypothesis", hypothesis: true });
      edges.push({
        id: `e-hyp-${id}`,
        source: "topic",
        target: id,
        kind: "semantic",
      });
    });
  }

  const lit = (result?.literature_intelligence || {}) as Record<string, unknown>;
  const clusters = lit.semantic_clusters ?? lit.clusters;
  if (Array.isArray(clusters)) {
    clusters.slice(0, 4).forEach((c, i) => {
      const label =
        typeof c === "string"
          ? c
          : typeof c === "object" && c !== null
            ? String((c as { label?: string; name?: string }).label || (c as { name?: string }).name || `Cluster ${i + 1}`)
            : `Cluster ${i + 1}`;
      const id = `cluster-${i}`;
      if (nodes.some((n) => n.id === id)) return;
      nodes.push({ id, label: truncate(label, 36), kind: "concept", group: "literature" });
      edges.push({
        id: `e-cluster-${id}`,
        source: "topic",
        target: id,
        kind: "citation",
      });
    });
  }

  return { nodes, edges };
}

/** Prefer backend literature_graph contract when present (Sections 8–9). */
export function buildKnowledgeGraphFromResult(
  topic: string,
  refs: LiteratureRef[],
  result: OrionResult | null
): KnowledgeGraph {
  const contract = literatureGraphFromResult(result);
  if (contract) {
    const mapped = knowledgeGraphFromContract(topic, contract, refs, result);
    if (mapped.nodes.length >= 2) return mapped;
  }
  return buildKnowledgeGraph(topic, refs, result);
}
