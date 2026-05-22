import { useMemo } from "react";
import type { LiteratureRef } from "../../types/orion";
import { buildClusterSummaries, GRAPH_EDGE_LEGEND } from "../../utils/literatureConnections";

type Props = { refs: LiteratureRef[]; topic: string };

export function LiteratureConnectionsPanel({ refs, topic }: Props) {
  const clusters = useMemo(() => buildClusterSummaries(refs).slice(0, 12), [refs]);

  return (
    <section className="ox-lit-connections-panel">
      <h3 className="ox-lit-connections-title">How the corpus connects</h3>
      <p className="ox-lit-connections-intro">
        Your mission <strong>{topic || "—"}</strong> anchors methodology clusters. Papers sit inside clusters;
        lines on the map show membership and related-work chains—not duplicate paper titles on cluster nodes.
      </p>
      <div className="ox-lit-legend-grid">
        {GRAPH_EDGE_LEGEND.map((e) => (
          <div key={e.kind} className="ox-lit-legend-item">
            <span className={`ox-lit-legend-line ${e.kind}`} />
            <div>
              <strong>{e.label}</strong>
              <p>{e.desc}</p>
            </div>
          </div>
        ))}
      </div>
      {clusters.length > 0 && (
        <div className="ox-lit-cluster-list">
          <h4>Methodology clusters</h4>
          <ul>
            {clusters.map((c) => (
              <li key={c.id}>
                <span className="ox-lit-cluster-name">{c.name}</span>
                <span className="ox-lit-cluster-count">{c.count} papers</span>
                <p className="ox-lit-cluster-desc">{c.description}</p>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
