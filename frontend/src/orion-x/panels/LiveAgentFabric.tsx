import { useEffect, useRef, useState } from "react";
import { connectWorkflowStream } from "../../api/distributed";
import type { SwarmCluster } from "../../api/swarm";
import { PanelShell } from "../components/PanelShell";

interface Props {
  loading: boolean;
  workflowId: string | null;
  clusters: SwarmCluster[];
  routedAgents: string[];
}

export function LiveAgentFabric({ loading, workflowId, clusters, routedAgents }: Props) {
  const [logs, setLogs] = useState<string[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  const agents =
    clusters.length > 0
      ? clusters.map((c) => ({
          id: c.cluster_id,
          name: c.display_name,
        }))
      : routedAgents.map((a) => ({ id: a, name: a }));

  useEffect(() => {
    if (!loading) return;
    setLogs((prev) =>
      prev.length ? prev : ["Workflow execution started"]
    );
  }, [loading]);

  useEffect(() => {
    wsRef.current?.close();
    wsRef.current = null;
    if (!workflowId || !loading) return;
    const ws = connectWorkflowStream(workflowId, (data) => {
      const line =
        typeof data.type === "string"
          ? [data.type, data.stage].filter(Boolean).join(" · ")
          : JSON.stringify(data).slice(0, 160);
      setLogs((prev) => [line, ...prev].slice(0, 12));
    });
    wsRef.current = ws;
    return () => ws.close();
  }, [workflowId, loading]);

  return (
    <PanelShell title="Live Agent Fabric" className="ox-col-8">
      {agents.length === 0 ? (
        <p className="ox-empty-hint">Agent clusters load from /api/swarm/clusters when the API is available.</p>
      ) : (
        <div className="ox-agent-grid">
          {agents.map((a) => (
            <div key={a.id} className={`ox-agent-card ${loading ? "running" : ""}`}>
              <div className="name">{a.name}</div>
              <div className="state">
                <span className="pulse" />
                {loading ? "active" : "standby"}
              </div>
            </div>
          ))}
        </div>
      )}
      <div className="ox-field" style={{ marginTop: "0.75rem" }}>
        <label>Activity stream</label>
        <div className="ox-log-stream">
          {logs.length === 0 && (
            <div className="ox-log-line">No events yet.</div>
          )}
          {logs.map((l, i) => (
            <div key={i} className="ox-log-line">{l}</div>
          ))}
        </div>
      </div>
    </PanelShell>
  );
}
