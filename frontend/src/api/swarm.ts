const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");

export type SwarmHealth = {
  status: string;
  swarm_enabled?: boolean;
  clusters?: string[];
  registered_agents?: number;
  use_celery?: boolean;
  use_ray?: boolean;
  max_parallel?: number;
  auto_on_vnext?: boolean;
};

export type SwarmCluster = {
  cluster_id: string;
  display_name: string;
  ontology_tags: string[];
  lead_agent: string;
  specialists: string[];
};

export type SwarmStartResponse = {
  workflow_id: string;
  mcp_workflow_id?: string;
  phase: string;
  cluster_ids?: string[];
  task_count?: number;
  execution?: {
    collaborative_reasoning?: {
      mean_confidence?: number;
      mean_uncertainty?: number;
      branch_count?: number;
    };
    consensus?: unknown[];
    telemetry?: Record<string, number>;
  };
};

export async function fetchSwarmHealth(): Promise<SwarmHealth | null> {
  try {
    const res = await fetch(`${API_BASE}/api/swarm/health`);
    if (!res.ok) return null;
    return (await res.json()) as SwarmHealth;
  } catch {
    return null;
  }
}

export async function fetchSwarmClusters(): Promise<SwarmCluster[]> {
  try {
    const res = await fetch(`${API_BASE}/api/swarm/clusters`);
    if (!res.ok) return [];
    const data = (await res.json()) as { clusters?: SwarmCluster[] };
    return data.clusters ?? [];
  } catch {
    return [];
  }
}

export async function startSwarmWorkflow(
  topic: string,
  execute = true
): Promise<SwarmStartResponse> {
  const res = await fetch(`${API_BASE}/api/swarm/workflows/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic, execute }),
  });
  const data = await res.json();
  if (!res.ok) {
    const detail =
      typeof data.detail === "string"
        ? data.detail
        : data.detail?.error || `Swarm start failed (${res.status})`;
    throw new Error(detail);
  }
  return data as SwarmStartResponse;
}
