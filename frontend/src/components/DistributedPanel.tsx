import { useEffect, useRef, useState } from "react";
import {
  connectWorkflowStream,
  fetchDistributedHealth,
  fetchMcpInfo,
  type DistributedHealth,
  type McpInfo,
} from "../api/distributed";

type Props = {
  workflowId?: string | null;
  running?: boolean;
};

export function DistributedPanel({ workflowId, running }: Props) {
  const [health, setHealth] = useState<DistributedHealth | null>(null);
  const [mcp, setMcp] = useState<McpInfo | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);
  const [events, setEvents] = useState<string[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const poll = async () => {
      const h = await fetchDistributedHealth();
      if (h) {
        setHealth(h);
        setApiError(null);
      } else {
        setApiError("API unreachable (backend may still be starting)");
      }
      const m = await fetchMcpInfo();
      if (m) setMcp(m);
    };
    void poll();
    const t = setInterval(() => void poll(), 15000);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    wsRef.current?.close();
    wsRef.current = null;
    if (!workflowId || !running) return;

    const ws = connectWorkflowStream(workflowId, (data) => {
      const line =
        typeof data.type === "string"
          ? `${data.type}${data.stage ? ` · ${String(data.stage)}` : ""}`
          : JSON.stringify(data).slice(0, 120);
      setEvents((prev) => [line, ...prev].slice(0, 12));
    });
    wsRef.current = ws;
    return () => ws.close();
  }, [workflowId, running]);

  const kafkaOn = Boolean(health?.kafka_real && health?.kafka_backend);

  return (
    <section className="distributed-panel">
      <h3>Distributed · Kafka · MCP</h3>
      {apiError && <p className="dist-error">{apiError}</p>}
      <div className="distributed-grid">
        <div className={`dist-pill ${kafkaOn ? "ok" : ""}`}>
          <span className="dist-label">Kafka</span>
          <span className="dist-value">{health?.kafka_backend ?? "—"}</span>
        </div>
        <div className={`dist-pill ${health?.mcp_server ? "ok" : ""}`}>
          <span className="dist-label">MCP</span>
          <span className="dist-value">
            {mcp?.tools_count ?? health?.mcp_tools ?? 0} tools
          </span>
        </div>
        <div className="dist-pill">
          <span className="dist-label">DLQ</span>
          <span className="dist-value">{health?.dlq_size ?? 0}</span>
        </div>
        {health?.swarm_enabled && (
          <div className="dist-pill ok">
            <span className="dist-label">Swarm</span>
            <span className="dist-value">{health.swarm_agents ?? 0} agents</span>
          </div>
        )}
      </div>
      {workflowId && (
        <p className="dist-workflow">
          Workflow <code>{workflowId.slice(0, 8)}…</code>
        </p>
      )}
      {events.length > 0 && (
        <ul className="dist-events">
          {events.map((e, i) => (
            <li key={`${i}-${e}`}>{e}</li>
          ))}
        </ul>
      )}
    </section>
  );
}
