import { useEffect, useState } from "react";
import { fetchPlatformServices, type ServiceHealth } from "../api/platform";
import { fetchSwarmClusters, type SwarmCluster } from "../api/swarm";

export function usePlatformStatus() {
  const [services, setServices] = useState<ServiceHealth[]>([]);
  const [clusters, setClusters] = useState<SwarmCluster[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      const [svc, cl] = await Promise.all([
        fetchPlatformServices(),
        fetchSwarmClusters(),
      ]);
      if (cancelled) return;
      setServices(svc);
      setClusters(cl);
      setLoading(false);
    };
    void load();
    const t = setInterval(() => void load(), 30000);
    return () => {
      cancelled = true;
      clearInterval(t);
    };
  }, []);

  return { services, clusters, loading };
}
