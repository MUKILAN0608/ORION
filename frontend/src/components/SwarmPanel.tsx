import { useCallback, useEffect, useState } from "react";
import {
  fetchSwarmClusters,
  fetchSwarmHealth,
  startSwarmWorkflow,
  type SwarmCluster,
  type SwarmHealth,
} from "../api/swarm";
import type { OrionResult } from "../types/orion";

const SWARM_ADVANTAGES = [
  {
    title: "Parallel specialist clusters",
    detail:
      "Literature, semantic/QIPSR, planning, evaluation, governance, and performance agents run in parallel instead of one sequential planner.",
  },
  {
    title: "Hierarchical coordination",
    detail:
      "A queen coordinator delegates to cluster leads and specialists—scalable structure without a single orchestration bottleneck.",
  },
  {
    title: "Semantic consensus voting",
    detail:
      "Multiple hypotheses are merged with confidence-weighted voting, reducing single-agent bias and template drift.",
  },
  {
    title: "Confidence-aware pruning",
    detail:
      "Low-confidence branches decay early; high-confidence trajectories dominate synthesis and governance scoring.",
  },
  {
    title: "Fault-tolerant workflows",
    detail:
      "Tasks are isolated per agent. Failures in one specialist do not collapse the entire mission; events are replayable.",
  },
  {
    title: "Live distributed telemetry",
    detail:
      "Kafka streams coordination, task routing, and votes—observable multi-agent execution alongside MCP and WebSocket feeds.",
  },
  {
    title: "Native ORION integration",
    detail:
      "Extends vNext, LangGraph QIPSR, semantic memory, and MCP tools—it does not replace your existing scientific pipeline.",
  },
  {
    title: "Dynamic agent spawning",
    detail:
      "Runtime specialists are spawned per cluster and ontology, scaling evidence gathering to mission complexity.",
  },
] as const;

type Props = {
  topic?: string;
  running?: boolean;
  result?: OrionResult | null;
};

export function SwarmPanel({ topic, running, result }: Props) {
  const [health, setHealth] = useState<SwarmHealth | null>(null);
  const [clusters, setClusters] = useState<SwarmCluster[]>([]);
  const [showAdvantages, setShowAdvantages] = useState(true);
  const [swarmLoading, setSwarmLoading] = useState(false);
  const [swarmError, setSwarmError] = useState<string | null>(null);
  const [lastSwarm, setLastSwarm] = useState<{
    workflow_id: string;
    confidence?: number;
    branches?: number;
  } | null>(null);

  const swarmFromResult = result as
    | (OrionResult & {
        swarm_evidence?: Record<string, unknown>;
        distributed?: { swarm?: Record<string, unknown> };
      })
    | null;

  const embeddedSwarm =
    swarmFromResult?.swarm_evidence ||
    (swarmFromResult?.distributed?.swarm as Record<string, unknown> | undefined);

  const collaborative = embeddedSwarm?.collaborative_reasoning as
    | {
        mean_confidence?: number;
        branch_count?: number;
        merged_reasoning?: string;
      }
    | undefined;

  useEffect(() => {
    const load = async () => {
      const [h, c] = await Promise.all([fetchSwarmHealth(), fetchSwarmClusters()]);
      if (h) setHealth(h);
      setClusters(c);
    };
    void load();
    const t = setInterval(() => void load(), 20000);
    return () => clearInterval(t);
  }, []);

  const onRunSwarmOnly = useCallback(async () => {
    const t = (topic || "").trim();
    if (!t) {
      setSwarmError("Enter a research topic above to run swarm.");
      return;
    }
    setSwarmLoading(true);
    setSwarmError(null);
    try {
      const resp = await startSwarmWorkflow(t, true);
      const cr = resp.execution?.collaborative_reasoning;
      setLastSwarm({
        workflow_id: resp.workflow_id,
        confidence: cr?.mean_confidence,
        branches: cr?.branch_count,
      });
    } catch (e) {
      setSwarmError((e as Error).message);
    } finally {
      setSwarmLoading(false);
    }
  }, [topic]);

  const enabled = health?.swarm_enabled !== false;
  const agentCount = health?.registered_agents ?? 0;
  const clusterCount = clusters.length || health?.clusters?.length || 0;

  return (
    <section className="swarm-panel">
      <div className="swarm-panel-header">
        <h3>
          Distributed Swarm Intelligence
          {enabled && <span className="swarm-live-dot" title="Swarm layer active" />}
        </h3>
        <button
          type="button"
          className="swarm-toggle-advantages"
          onClick={() => setShowAdvantages((v) => !v)}
        >
          {showAdvantages ? "Hide advantages" : "Why use swarm?"}
        </button>
      </div>

      {showAdvantages && (
        <div className="swarm-advantages">
          <p className="swarm-advantages-lead">
            Swarm intelligence turns ORION from centralized orchestration into a{" "}
            <strong>distributed autonomous multi-agent ecosystem</strong>—better
            evidence breadth, consensus quality, and operational observability.
          </p>
          <ul className="swarm-advantage-list">
            {SWARM_ADVANTAGES.map((a) => (
              <li key={a.title}>
                <span className="swarm-advantage-title">{a.title}</span>
                <span className="swarm-advantage-detail">{a.detail}</span>
              </li>
            ))}
          </ul>
          <p className="swarm-advantages-foot">
            Enable full vNext integration with{" "}
            <code>ORION_SWARM_AUTO_ON_VNEXT=true</code> in <code>.env</code>, or run
            swarm-only below for fast multi-agent evidence passes.
          </p>
        </div>
      )}

      <div className="distributed-grid swarm-status-grid">
        <div className={`dist-pill ${enabled ? "ok" : ""}`}>
          <span className="dist-label">Swarm</span>
          <span className="dist-value">{enabled ? "active" : "off"}</span>
        </div>
        <div className="dist-pill">
          <span className="dist-label">Agents</span>
          <span className="dist-value">{agentCount}</span>
        </div>
        <div className="dist-pill">
          <span className="dist-label">Clusters</span>
          <span className="dist-value">{clusterCount}</span>
        </div>
        <div className="dist-pill">
          <span className="dist-label">Parallel</span>
          <span className="dist-value">{health?.max_parallel ?? 8}</span>
        </div>
        {(health?.use_celery || health?.use_ray) && (
          <div className="dist-pill ok">
            <span className="dist-label">Workers</span>
            <span className="dist-value">
              {[health.use_celery && "Celery", health.use_ray && "Ray"]
                .filter(Boolean)
                .join(" + ")}
            </span>
          </div>
        )}
      </div>

      {clusters.length > 0 && (
        <div className="swarm-cluster-chips">
          {clusters.map((c) => (
            <span key={c.cluster_id} className="swarm-chip" title={c.display_name}>
              {c.display_name}
            </span>
          ))}
        </div>
      )}

      <div className="swarm-actions">
        <button
          type="button"
          className="btn-swarm"
          disabled={swarmLoading || running || !enabled}
          onClick={() => void onRunSwarmOnly()}
        >
          {swarmLoading ? "Running swarm…" : "Run swarm evidence pass"}
        </button>
        {health?.auto_on_vnext && (
          <span className="swarm-badge">Auto on vNext</span>
        )}
      </div>

      {swarmError && <p className="dist-error">{swarmError}</p>}

      {lastSwarm && (
        <p className="dist-workflow">
          Swarm workflow <code>{lastSwarm.workflow_id.slice(0, 12)}…</code>
          {lastSwarm.confidence != null && (
            <> · confidence {lastSwarm.confidence.toFixed(2)}</>
          )}
          {lastSwarm.branches != null && <> · {lastSwarm.branches} branches</>}
        </p>
      )}

      {collaborative && (
        <div className="swarm-result-snippet">
          <span className="swarm-result-label">Swarm evidence (last vNext run)</span>
          <span className="swarm-result-meta">
            {collaborative.branch_count != null && (
              <>Branches: {collaborative.branch_count} · </>
            )}
            {collaborative.mean_confidence != null && (
              <>Confidence: {Number(collaborative.mean_confidence).toFixed(2)}</>
            )}
          </span>
          {typeof collaborative.merged_reasoning === "string" &&
            collaborative.merged_reasoning.length > 0 && (
              <pre className="swarm-merge-preview">
                {collaborative.merged_reasoning.slice(0, 480)}
                {collaborative.merged_reasoning.length > 480 ? "…" : ""}
              </pre>
            )}
        </div>
      )}
    </section>
  );
}

