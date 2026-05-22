import { useMemo, useState } from "react";
import {
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { Card } from "../ui/Card";
import { layoutKnowledgeGraph } from "../../utils/graphLayout";
import type { KnowledgeGraph } from "../../utils/knowledgeGraph";
import { downloadBlob } from "../../utils/reportExport";

type Props = {
  graph: KnowledgeGraph;
  loading: boolean;
  topic: string;
};

type ChartNode = {
  id: string;
  label: string;
  kind: string;
  x: number;
  y: number;
  hypothesis?: boolean;
  contradiction?: boolean;
};

const KIND_COLORS: Record<string, string> = {
  topic: "var(--ox-accent)",
  paper: "var(--ox-cyan)",
  concept: "var(--ox-text-secondary)",
  hypothesis: "var(--ox-violet)",
};

export function GraphModule({ graph, loading, topic }: Props) {
  const [activeId, setActiveId] = useState<string | null>(null);
  const { nodes, edges } = useMemo(
    () => layoutKnowledgeGraph(graph.nodes, graph.edges),
    [graph]
  );

  const chartData: ChartNode[] = useMemo(
    () =>
      nodes.map((n) => ({
        id: n.id,
        label: n.label,
        kind: n.kind,
        x: n.px,
        y: 100 - n.py,
        hypothesis: n.hypothesis,
        contradiction: n.contradiction,
      })),
    [nodes]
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

  const onExportJson = () => {
    downloadBlob(
      `orion-graph-${topic.slice(0, 32).replace(/\W+/g, "-") || "export"}.json`,
      JSON.stringify({ topic, ...graph }, null, 2),
      "application/json;charset=utf-8"
    );
  };

  const paperCount = graph.nodes.filter((n) => n.kind === "paper").length;
  const conceptCount = graph.nodes.filter(
    (n) => n.kind === "concept" || n.kind === "hypothesis"
  ).length;

  return (
    <Card
      title="Knowledge graph"
      className="ox-span-12"
      compact
      action={
        nodes.length > 0 ? (
          <button type="button" className="ox-btn ox-btn-sm" onClick={onExportJson}>
            Export graph
          </button>
        ) : undefined
      }
    >
      <div className="ox-recharts-graph">
        {nodes.length === 0 ? (
          <p className="ox-empty ox-graph-empty">
            {loading
              ? "Building ontology-native graph from literature and semantic collapse…"
              : "Run research or open a past result to populate the graph."}
          </p>
        ) : (
          <>
            <svg className="ox-recharts-edges" viewBox="0 0 100 100" preserveAspectRatio="none">
              {edges.map((e) => {
                const highlighted =
                  !connected || (connected.has(e.source) && connected.has(e.target));
                const colors: Record<string, string> = {
                  mission: "rgba(91,141,239,0.45)",
                  methodology: "rgba(34,211,238,0.3)",
                  semantic: "rgba(139,92,246,0.4)",
                  citation: "rgba(34,197,94,0.35)",
                };
                return (
                  <line
                    key={e.id}
                    x1={e.x1}
                    y1={100 - e.y1}
                    x2={e.x2}
                    y2={100 - e.y2}
                    stroke={colors[e.kind] ?? colors.methodology}
                    strokeOpacity={highlighted ? 1 : 0.12}
                    strokeWidth={0.4}
                  />
                );
              })}
            </svg>
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 8, right: 8, bottom: 8, left: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--ox-border)" />
                <XAxis type="number" dataKey="x" domain={[0, 100]} hide />
                <YAxis type="number" dataKey="y" domain={[0, 100]} hide />
                <Tooltip
                  cursor={false}
                  content={({ active, payload }) => {
                    if (!active || !payload?.length) return null;
                    const d = payload[0].payload as ChartNode;
                    return (
                      <div className="ox-graph-tooltip">
                        <strong>{d.label}</strong>
                        <span>{d.kind}</span>
                      </div>
                    );
                  }}
                />
                <Scatter
                  data={chartData}
                  onClick={(d) => {
                    const pt = d as unknown as ChartNode;
                    setActiveId(activeId === pt.id ? null : pt.id);
                  }}
                  shape={(props: {
                    cx?: number;
                    cy?: number;
                    payload?: ChartNode;
                  }) => {
                    const { cx = 0, cy = 0, payload } = props;
                    if (!payload) return <g />;
                    const dimmed = connected && !connected.has(payload.id);
                    const active = activeId === payload.id;
                    const color =
                      payload.contradiction
                        ? "var(--ox-danger)"
                        : KIND_COLORS[payload.kind] ?? "var(--ox-text-muted)";
                    const r = payload.kind === "topic" ? 10 : 6;
                    return (
                      <g opacity={dimmed ? 0.25 : 1}>
                        {active && (
                          <circle cx={cx} cy={cy} r={r + 6} fill="none" stroke={color} strokeWidth={1.5} opacity={0.6} />
                        )}
                        <circle cx={cx} cy={cy} r={r} fill={color} stroke="var(--ox-surface)" strokeWidth={1.5} />
                      </g>
                    );
                  }}
                />
              </ScatterChart>
            </ResponsiveContainer>
            <div className="ox-recharts-labels">
              {chartData.map((n) => {
                const dimmed = connected && !connected.has(n.id);
                return (
                  <span
                    key={n.id}
                    className={`ox-recharts-label kind-${n.kind} ${dimmed ? "dimmed" : ""} ${activeId === n.id ? "active" : ""}`}
                    style={{ left: `${n.x}%`, bottom: `${n.y}%` }}
                    title={n.label}
                  >
                    {n.label}
                  </span>
                );
              })}
            </div>
          </>
        )}
      </div>
      <div className="ox-graph-legend">
        <span className="topic">Mission</span>
        <span className="paper">Papers ({paperCount})</span>
        <span className="hyp">Concepts ({conceptCount})</span>
        <span className="con">Risk signals</span>
        <span className="semantic">Semantic links</span>
      </div>
    </Card>
  );
}
