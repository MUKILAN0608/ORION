import { useMemo, useState } from "react";
import type { OrionResult } from "../../types/orion";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import type { SwarmCluster } from "../../api/swarm";
import { ResearchInputEngine } from "../panels/ResearchInputEngine";
import { LiveAgentFabric } from "../panels/LiveAgentFabric";
import { KnowledgeGraphEngine } from "../panels/KnowledgeGraphEngine";
import { ResearchAnalytics } from "../panels/ResearchAnalytics";
import { LiteratureIntelligence } from "../panels/LiteratureIntelligence";
import { VersionEvolutionEngine } from "../panels/VersionEvolutionEngine";
import { ResearchOutputs } from "../panels/ResearchOutputs";
import type { LiteratureRef } from "../../types/orion";
import { buildAnalyticsMetrics } from "../../utils/researchMetrics";
import { buildKnowledgeGraphFromResult } from "../../utils/knowledgeGraph";

interface MainResearchGridProps {
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  loading: boolean;
  onLaunch: () => void;
  result: OrionResult | null;
  refs: LiteratureRef[];
  error: string | null;
  successMsg: string | null;
  workflowId: string | null;
  clusters: SwarmCluster[];
}

export function MainResearchGrid({
  config,
  setConfig,
  loading,
  onLaunch,
  result,
  refs,
  error,
  successMsg,
  workflowId,
  clusters,
}: MainResearchGridProps) {
  const [constraintInput, setConstraintInput] = useState("");

  const onAddConstraint = () => {
    const c = constraintInput.trim();
    if (!c) return;
    setConfig((prev) => ({
      ...prev,
      constraints: [...prev.constraints, c],
    }));
    setConstraintInput("");
  };

  const onRemoveConstraint = (i: number) => {
    setConfig((prev) => ({
      ...prev,
      constraints: prev.constraints.filter((_, idx) => idx !== i),
    }));
  };

  const metrics = useMemo(
    () => buildAnalyticsMetrics(result, refs.length),
    [result, refs.length]
  );
  const knowledgeGraph = useMemo(
    () => buildKnowledgeGraphFromResult(config.topic.trim() || result?.mission || "", refs, result),
    [config.topic, refs, result]
  );
  const routedAgents = result?.routed_domain_agents ?? [];
  const lit = (result?.literature_intelligence || {}) as Record<string, unknown>;
  const litNotes = Array.isArray(lit.notes)
    ? (lit.notes as string[])
    : typeof lit.notes === "string"
      ? [lit.notes]
      : [];

  const lineageText =
    result?.explainability_trace?.slice(0, 800) ||
    result?.novelty_validation?.slice(0, 400) ||
    null;

  return (
    <main className="ox-main">
      {error && !result && <div className="ox-alert ox-alert-error">{error}</div>}
      {successMsg && <div className="ox-alert ox-alert-success">{successMsg}</div>}

      <div className="ox-grid">
        <ResearchInputEngine
          config={config}
          setConfig={setConfig}
          loading={loading}
          onLaunch={onLaunch}
          constraintInput={constraintInput}
          setConstraintInput={setConstraintInput}
          onAddConstraint={onAddConstraint}
          onRemoveConstraint={onRemoveConstraint}
        />
        <LiveAgentFabric
          loading={loading}
          workflowId={workflowId}
          clusters={clusters}
          routedAgents={routedAgents}
        />
        <KnowledgeGraphEngine
          loading={loading}
          graph={knowledgeGraph}
          topic={config.topic.trim() || result?.mission || ""}
        />
        <ResearchAnalytics metrics={metrics} />
        <LiteratureIntelligence refs={refs} loading={loading} litNotes={litNotes} />
        <VersionEvolutionEngine
          lineageText={lineageText}
          canCompare={Boolean(result)}
        />
        <ResearchOutputs result={result} />
      </div>
    </main>
  );
}
