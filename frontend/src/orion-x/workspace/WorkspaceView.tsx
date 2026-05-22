import { useMemo, useState } from "react";
import type { OrionResult } from "../../types/orion";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import type { ActivityEvent } from "../../hooks/useWorkflowActivity";
import {
  buildAnalyticsMetrics,
  profilingStages,
} from "../../utils/researchMetrics";
import { GALAXY_YEAR_MAX, GALAXY_YEAR_MIN } from "../../utils/literatureGalaxyLayout";
import type { WorkspaceSection } from "../navigation";
import { sectionLabel } from "../navigation";
import { OverviewPanel } from "./OverviewPanel";
import { AnalyticsModule } from "./AnalyticsModule";
import { LiteratureExplorer } from "./LiteratureExplorer";
import { MethodologyModule } from "./MethodologyModule";
import { OutputsModule } from "./OutputsModule";
import { ActivityModule } from "./ActivityModule";
import { LiteratureYearSpanBar } from "./LiteratureYearSpanBar";

type Props = {
  activeSection: WorkspaceSection;
  config: PipelineConfig;
  loading: boolean;
  result: OrionResult | null;
  refs: import("../../types/orion").LiteratureRef[];
  error: string | null;
  successMsg: string | null;
  apiOk: boolean | null;
  events: ActivityEvent[];
  workflowId: string | null;
};

export function WorkspaceView({
  activeSection,
  config,
  loading,
  result,
  refs,
  error,
  successMsg,
  apiOk,
  events,
  workflowId,
}: Props) {
  const [litYearMin, setLitYearMin] = useState(GALAXY_YEAR_MIN);
  const [litYearMax, setLitYearMax] = useState(GALAXY_YEAR_MAX);

  const metrics = useMemo(() => buildAnalyticsMetrics(result, refs.length), [result, refs.length]);
  const stages = useMemo(() => profilingStages(result), [result]);
  const hasPastResult = Boolean(result);
  const topic = config.topic.trim() || result?.mission || "Research";

  const showYearSpan = activeSection === "literature";

  const setLitYearSpan = (span: { min: number; max: number }) => {
    setLitYearMin(span.min);
    setLitYearMax(span.max);
  };

  return (
    <div className="ox-workspace-scroll">
      <header className="ox-workspace-header">
        <h1 className="ox-workspace-title">{sectionLabel(activeSection)}</h1>
        {config.topic && <p className="ox-workspace-subtitle">{config.topic}</p>}
      </header>

      {showYearSpan && (
        <LiteratureYearSpanBar yearMin={litYearMin} yearMax={litYearMax} onChange={setLitYearSpan} />
      )}

      {error && activeSection !== "activity" && (
        <div className="ox-alert ox-alert-soft">
          Something needs attention — open Diagnostics in the sidebar footer for details.
        </div>
      )}

      {activeSection === "overview" && (
        <OverviewPanel
          result={result}
          metrics={metrics}
          refCount={refs.length}
          apiOk={apiOk}
          successMsg={successMsg}
          hasPastResult={hasPastResult}
          topic={topic}
          refs={refs}
          loading={loading}
        />
      )}

      {activeSection === "literature" && (
        <LiteratureExplorer
          refs={refs}
          loading={loading}
          topic={topic}
          yearMin={litYearMin}
          yearMax={litYearMax}
        />
      )}

      {activeSection === "methodology" && (
        <MethodologyModule result={result} loading={loading} />
      )}

      {activeSection === "analytics" && (
        <AnalyticsModule metrics={metrics} stages={stages} />
      )}

      {activeSection === "outputs" && (
        <OutputsModule result={result} topic={topic} refs={refs} />
      )}

      {activeSection === "activity" && (
        <ActivityModule
          events={events}
          loading={loading}
          result={result}
          workflowId={workflowId}
          apiOk={apiOk}
          error={error}
          metrics={metrics}
        />
      )}
    </div>
  );
}
