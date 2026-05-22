
import { Card } from "../ui/Card";
import type { SwarmCluster } from "../../api/swarm";

type Props = { loading: boolean; clusters: SwarmCluster[]; routedAgents: string[] };

export function AgentsModule({ loading, clusters, routedAgents }: Props) {
  const agents = clusters.length
    ? clusters.map((c) => ({ id: c.cluster_id, name: c.display_name }))
    : routedAgents.map((a) => ({ id: a, name: a }));

  return (
    <Card title="Live agent fabric" className="ox-span-8" compact>
      {agents.length === 0 ? (
        <p className="ox-empty">Agent clusters load from the swarm API when available.</p>
      ) : (
        <div className="ox-agent-row">
          {agents.map((a) => (
            <div key={a.id} className={`ox-agent-tile ${loading ? "live" : ""}`}>
              <div className="name">{a.name}</div>
              <div className="status-row"><span className="pulse" />{loading ? "active" : "standby"}</div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
