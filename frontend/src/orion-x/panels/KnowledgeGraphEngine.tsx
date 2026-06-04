import { useMemo, useState } from "react";
import { PanelShell } from "../components/PanelShell";
import { layoutKnowledgeGraph } from "../../utils/graphLayout";
import type { KnowledgeGraph } from "../../utils/knowledgeGraph";

interface Props {
  loading: boolean;
  graph: KnowledgeGraph;
  topic?: string;
}

const KIND_COLORS: Record<string, string> = {
  topic: "var(--ox-accent)",
  paper: "var(--ox-cyan)",
  concept: "var(--ox-violet)",
  hypothesis: "var(--ox-success)",
};

const EDGE_COLORS: Record<string, string> = {
  mission: "rgba(99, 102, 241, 0.55)",
  citation: "rgba(34, 197, 94, 0.45)",
  methodology: "rgba(34, 211, 238, 0.5)",
  semantic: "rgba(167, 139, 250, 0.45)",
};

export function KnowledgeGraphEngine({ loading, graph, topic }: Props) {
  const [activeId, setActiveId] = useState<string | null>(null);
  const { nodes, edges } = useMemo(
    () => layoutKnowledgeGraph(graph.nodes, graph.edges),
    [graph]
  );

  const connected = useMemo(() => {
    if (!activeId) return null;
    const set = new Set<string>([activeId]);
    for (const e of graph.edges) {
      if (e.source === activeId) set.add(e.target);
      if (e.target === activeId) set.add(e.source);
    }
    return set;
  }, [activeId, graph.edges]);

  const paperCount = graph.nodes.filter((n) => n.kind === "paper").length;
  const clusterCount = graph.nodes.filter((n) => n.kind === "concept").length;

  return (
    <PanelShell title="Knowledge graph observability" className="ox-col-8 ox-panel-enterprise">
      <div className="ox-kg-enterprise">
        {nodes.length === 0 && !loading ? (
          <p className="ox-graph-empty">
            Graph populates from ontology-native literature contract after a pipeline run.
          </p>
        ) : (
          <>
            <svg className="ox-kg-svg" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet">
              <defs>
                <radialGradient id="ox-kg-glow" cx="50%" cy="50%" r="50%">
                  <stop offset="0%" stopColor="rgba(99, 102, 241, 0.12)" />
                  <stop offset="100%" stopColor="transparent" />
                </radialGradient>
              </defs>
              <rect width="100" height="100" fill="url(#ox-kg-glow)" />
              {edges.map((e) => {
                const highlighted =
                  !connected || (connected.has(e.source) && connected.has(e.target));
                return (
                  <line
                    key={e.id}
                    x1={e.x1}
                    y1={100 - e.y1}
                    x2={e.x2}
                    y2={100 - e.y2}
                    stroke={EDGE_COLORS[e.kind] ?? EDGE_COLORS.methodology}
                    strokeOpacity={highlighted ? 0.85 : 0.1}
                    strokeWidth={e.kind === "citation" ? 0.55 : 0.4}
                  />
                );
              })}
              {nodes.map((n) => {
                const dimmed = connected && !connected.has(n.id);
                const active = activeId === n.id;
                const r = n.kind === "topic" ? 4.2 : n.kind === "paper" ? 2.4 : 2.8;
                const color = KIND_COLORS[n.kind] ?? "var(--ox-text-muted)";
                return (
                  <g
                    key={n.id}
                    opacity={dimmed ? 0.2 : 1}
                    style={{ cursor: "pointer" }}
                    onClick={() => setActiveId(activeId === n.id ? null : n.id)}
                  >
                    {active && (
                      <circle
                        cx={n.px}
                        cy={100 - n.py}
                        r={r + 2.5}
                        fill="none"
                        stroke={color}
                        strokeWidth={0.5}
                        opacity={0.7}
                      />
                    )}
                    <circle
                      cx={n.px}
                      cy={100 - n.py}
                      r={r}
                      fill={color}
                      stroke="var(--ox-surface-elevated)"
                      strokeWidth={0.35}
                    />
                  </g>
                );
              })}
            </svg>
            <div className="ox-kg-label-layer" aria-hidden>
              {nodes
                .filter((n) => n.kind === "topic" || activeId === n.id)
                .slice(0, 12)
                .map((n) => (
                  <span
                    key={`lbl-${n.id}`}
                    className={`ox-kg-label kind-${n.kind}`}
                    style={{ left: `${n.px}%`, top: `${100 - n.py}%` }}
                    title={n.label}
                  >
                    {n.label}
                  </span>
                ))}
            </div>
          </>
        )}
      </div>
      <div className="ox-graph-legend ox-kg-legend">
        <span className="topic">Mission</span>
        <span className="paper">Papers ({paperCount})</span>
        <span className="hyp">Clusters ({clusterCount})</span>
        <span className="semantic">Lineage & influence</span>
      </div>
      <p className="ox-graph-caption">
        {loading
          ? "Binding literature_graph contract — methodology evolution, temporal lineage, citation influence"
          : topic
            ? `${nodes.length} nodes · ${edges.length} edges · ${topic.slice(0, 64)}`
            : `${nodes.length} nodes · ${edges.length} edges`}
      </p>
    </PanelShell>
  );
}
