const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");

export type ServiceHealth = {
  key: string;
  label: string;
  status: "ok" | "degraded" | "offline" | "unknown";
  detail?: string;
};

async function fetchJson<T>(path: string): Promise<T | null> {
  try {
    const res = await fetch(`${API_BASE}${path}`);
    if (!res.ok) return null;
    return (await res.json()) as T;
  } catch {
    return null;
  }
}

export async function fetchPlatformServices(): Promise<ServiceHealth[]> {
  const checks: Array<{
    key: string;
    label: string;
    path: string;
    parse: (d: Record<string, unknown>) => ServiceHealth;
  }> = [
    {
      key: "core",
      label: "API",
      path: "/health",
      parse: (d) => ({
        key: "core",
        label: "API",
        status: d.status === "ok" ? "ok" : "degraded",
        detail: String(d.service ?? ""),
      }),
    },
    {
      key: "distributed",
      label: "Distributed / Kafka",
      path: "/api/distributed/health",
      parse: (d) => ({
        key: "distributed",
        label: "Distributed / Kafka",
        status: d.status === "ok" ? "ok" : "degraded",
        detail: d.kafka_backend ? String(d.kafka_backend) : undefined,
      }),
    },
    {
      key: "memory",
      label: "Semantic memory",
      path: "/api/memory/health",
      parse: (d) => ({
        key: "memory",
        label: "Semantic memory",
        status: d.status === "ok" ? "ok" : "degraded",
      }),
    },
    {
      key: "cognition",
      label: "HGFC cognition",
      path: "/api/cognition/health",
      parse: (d) => ({
        key: "cognition",
        label: "HGFC cognition",
        status: d.status === "ok" ? "ok" : "degraded",
      }),
    },
    {
      key: "swarm",
      label: "Agent swarm",
      path: "/api/swarm/health",
      parse: (d) => ({
        key: "swarm",
        label: "Agent swarm",
        status: d.status === "ok" ? "ok" : "degraded",
        detail:
          d.registered_agents != null
            ? `${d.registered_agents} agents`
            : undefined,
      }),
    },
    {
      key: "expansion",
      label: "Expansion layer",
      path: "/api/expansion/health",
      parse: (d) => ({
        key: "expansion",
        label: "Expansion layer",
        status: d.status === "ok" || d.enabled ? "ok" : "degraded",
      }),
    },
    {
      key: "saas",
      label: "SaaS governance",
      path: "/api/saas/health",
      parse: (d) => ({
        key: "saas",
        label: "SaaS governance",
        status: d.status === "ok" ? "ok" : "degraded",
      }),
    },
  ];

  const results = await Promise.all(
    checks.map(async (c) => {
      const data = await fetchJson<Record<string, unknown>>(c.path);
      if (!data) {
        return {
          key: c.key,
          label: c.label,
          status: "offline" as const,
        };
      }
      return c.parse(data);
    })
  );
  return results;
}
