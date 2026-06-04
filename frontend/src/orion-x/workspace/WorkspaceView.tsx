import { useEffect, useMemo } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import type { OrionResult } from "../../types/orion";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import type { ActivityEvent } from "../../hooks/useWorkflowActivity";
import { buildAnalyticsMetrics } from "../../utils/researchMetrics";
import type { WorkspaceSection } from "../navigation";
import { sectionLabel } from "../navigation";
import { appSectionPath, isLegacyAppPath } from "../routes";
import { OverviewPanel } from "./OverviewPanel";
import { LiteratureExplorer } from "./LiteratureExplorer";
import { MethodologyModule } from "./MethodologyModule";
import { OutputsModule } from "./OutputsModule";
import { ActivityModule } from "./ActivityModule";

type Props = {
  activeSection: WorkspaceSection | "diagnostics";
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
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
  setConfig: _setConfig,
  loading,
  result,
  refs,
  error,
  successMsg,
  apiOk,
  events,
  workflowId,
}: Props) {
  const navigate = useNavigate();
  const location = useLocation();
  const metrics = useMemo(() => buildAnalyticsMetrics(result, refs.length), [result, refs.length]);
  const hasPastResult = Boolean(result);
  const topic = config.topic.trim() || result?.mission || "Research";
  const hideHeader = activeSection === "frontpage";

  useEffect(() => {
    if (isLegacyAppPath(location.pathname)) {
      navigate(appSectionPath("summary"), { replace: true });
    }
  }, [location.pathname, navigate]);

  return (
    <div
      className={`ox-workspace-scroll ${
        activeSection === "frontpage" ? "ox-workspace-scroll-overview" : ""
      }`}
    >
      {!hideHeader && (
        <header className="ox-workspace-header">
          <h1 className="ox-workspace-title">{sectionLabel(activeSection)}</h1>
          {config.topic && <p className="ox-workspace-subtitle">{config.topic}</p>}
        </header>
      )}

      {error && activeSection !== "diagnostics" && !result && !/quota|Storage/i.test(error) && (
        <div className="ox-alert ox-alert-soft">Something needs attention — see Diagnostics.</div>
      )}

      {activeSection === "frontpage" && (
        <OverviewPanel
          result={result}
          hasPastResult={hasPastResult}
          topic={topic}
          loading={loading}
          successMsg={successMsg}
          constraints={config.constraints}
        />
      )}

      {activeSection === "literature" && (
        <LiteratureExplorer
          refs={refs}
          loading={loading}
          topic={topic}
          yearMin={config.literatureYearMin}
          yearMax={config.literatureYearMax}
          result={result}
        />
      )}

      {activeSection === "methodology" && <MethodologyModule result={result} loading={loading} />}

      {activeSection === "summary" && (
        <OutputsModule result={result} topic={topic} refs={refs} />
      )}

      {activeSection === "diagnostics" && (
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
