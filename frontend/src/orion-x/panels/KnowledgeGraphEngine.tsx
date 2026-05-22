import { PanelShell } from "../components/PanelShell";
import type { GraphNode } from "../../utils/researchMetrics";

interface Props {
  loading: boolean;
  nodes: GraphNode[];
}

export function KnowledgeGraphEngine({ loading, nodes }: Props) {
  return (
    <PanelShell title="Knowledge Graph Engine" className="ox-col-8">
      <div className="ox-graph-viz">
        {nodes.length === 0 && !loading && (
          <p className="ox-graph-empty">Graph populates from indexed literature references.</p>
        )}
        {nodes.map((n) => (
          <span
            key={n.id}
            className={`ox-graph-node ${n.hypothesis ? "hypothesis" : ""} ${n.contradiction ? "contradiction" : ""}`}
            style={{ left: `${n.x}%`, top: `${n.y}%` }}
          >
            {n.label}
          </span>
        ))}
      </div>
      <p className="ox-graph-caption">
        {loading
          ? "Building semantic graph from retrieval and HGFC expansion"
          : `${nodes.length} nodes from literature graph`}
      </p>
    </PanelShell>
  );
}
