import { connectWorkflowStream } from "./client";

export type DistributedHealth = {
  status: string;
  kafka_real?: boolean;
  kafka_backend?: string;
  mcp_server?: boolean;
  mcp_tools?: number;
  dlq_size?: number;
  swarm_enabled?: boolean;
  swarm_agents?: number;
};

export type McpInfo = {
  protocol: string;
  server: string;
  tools_count: number;
};

export async function fetchDistributedHealth(): Promise<DistributedHealth | null> {
  try {
    const res = await fetch("/api/distributed/health");
    if (!res.ok) return null;
    return (await res.json()) as DistributedHealth;
  } catch {
    return null;
  }
}

export async function fetchMcpInfo(): Promise<McpInfo | null> {
  try {
    const res = await fetch("/api/mcp/");
    if (!res.ok) return null;
    return (await res.json()) as McpInfo;
  } catch {
    return null;
  }
}

export { connectWorkflowStream };
