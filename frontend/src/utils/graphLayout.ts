import type { KnowledgeEdge, KnowledgeNode } from "./knowledgeGraph";

export type LayoutNode = KnowledgeNode & { px: number; py: number };
export type LayoutEdge = {
  id: string;
  source: string;
  target: string;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  kind: KnowledgeEdge["kind"];
};

/** Semantic layout: topic center, concepts inner ring, papers outer ring. */
export function layoutKnowledgeGraph(
  nodes: KnowledgeNode[],
  edges: KnowledgeEdge[]
): { nodes: LayoutNode[]; edges: LayoutEdge[] } {
  if (!nodes.length) return { nodes: [], edges: [] };

  const byId = new Map<string, LayoutNode>();
  const cx = 50;
  const cy = 50;

  const topic = nodes.find((n) => n.kind === "topic");
  const concepts = nodes.filter((n) => n.kind === "concept" || n.kind === "hypothesis");
  const papers = nodes.filter((n) => n.kind === "paper");
  const scale = Math.max(1, Math.min(1.6, Math.sqrt(papers.length / 14)));

  if (topic) {
    byId.set(topic.id, { ...topic, px: cx, py: cy });
  }

  const placeRing = (items: KnowledgeNode[], radius: number, startAngle = -Math.PI / 2) => {
    const n = items.length;
    if (!n) return;
    items.forEach((node, i) => {
      const angle = startAngle + (2 * Math.PI * i) / n;
      const jitter = ((node.id.length * 7) % 11) / 110;
      byId.set(node.id, {
        ...node,
        px: cx + radius * scale * Math.cos(angle + jitter),
        py: cy + radius * scale * Math.sin(angle + jitter),
      });
    });
  };

  placeRing(concepts, 22);
  placeRing(papers, 38 + Math.min(8, concepts.length));

  const laid = [...byId.values()];
  const pos = (id: string) => byId.get(id);

  const layoutEdges: LayoutEdge[] = [];
  for (const e of edges) {
    const a = pos(e.source);
    const b = pos(e.target);
    if (!a || !b) continue;
    layoutEdges.push({
      id: e.id,
      source: e.source,
      target: e.target,
      x1: a.px,
      y1: a.py,
      x2: b.px,
      y2: b.py,
      kind: e.kind,
    });
  }

  return { nodes: laid, edges: layoutEdges };
}

/** @deprecated Use layoutKnowledgeGraph — kept for compatibility. */
export function layoutGraphRing(
  nodes: Array<{ id: string } & Record<string, unknown>>
): { nodes: LayoutNode[]; edges: LayoutEdge[] } {
  const knowledgeNodes = nodes.map((n) => ({
    id: n.id,
    label: String((n as { label?: string }).label ?? n.id),
    kind: "paper" as const,
    hypothesis: Boolean((n as { hypothesis?: boolean }).hypothesis),
    contradiction: Boolean((n as { contradiction?: boolean }).contradiction),
  }));
  const edges: KnowledgeEdge[] = [];
  for (let i = 0; i < knowledgeNodes.length; i++) {
    edges.push({
      id: `ring-${i}`,
      source: knowledgeNodes[i].id,
      target: knowledgeNodes[(i + 1) % knowledgeNodes.length].id,
      kind: "methodology",
    });
  }
  return layoutKnowledgeGraph(knowledgeNodes, edges);
}
