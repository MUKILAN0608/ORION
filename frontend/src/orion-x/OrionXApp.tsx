import { useEffect, useState } from "react";
import { ThemeProvider } from "../context/ThemeContext";
import { useOrionPipeline } from "../hooks/useOrionPipeline";
import { useWorkflowActivity } from "../hooks/useWorkflowActivity";
import { useResearchVersions } from "../hooks/useResearchVersions";
import { Sidebar } from "./layout/Sidebar";
import { WorkspaceView } from "./workspace/WorkspaceView";
import { StatusStrip } from "./layout/StatusStrip";
import { ResearchComposer } from "./layout/ResearchComposer";
import { ResearchSettingsRail } from "./layout/ResearchSettingsRail";
import { profilingStages } from "../utils/researchMetrics";
import type { WorkspaceSection } from "./navigation";

export default function OrionXApp() {
  const [activeSection, setActiveSection] = useState<WorkspaceSection>("overview");
  const [pinnedIds, setPinnedIds] = useState<string[]>([]);
  const [activeVersionId, setActiveVersionId] = useState<string | null>(null);
  const [newVersionMode, setNewVersionMode] = useState(false);

  const pipeline = useOrionPipeline();
  const { listForSession, getVersion } = useResearchVersions();
  const events = useWorkflowActivity(pipeline.workflowId, pipeline.loading);
  const stages = profilingStages(pipeline.result);
  const versions = listForSession(pipeline.sessionId);

  const hasResult = Boolean(pipeline.result);
  const showComposer =
    activeSection === "overview" && (!hasResult || newVersionMode) && !pipeline.loading;
  const showSettingsRail =
    activeSection === "overview" && ((!hasResult && !pipeline.loading) || newVersionMode);
  const showNewVersionFab =
    activeSection === "overview" && hasResult && !newVersionMode && !pipeline.loading;

  useEffect(() => {
    if (pipeline.loading) setNewVersionMode(false);
  }, [pipeline.loading]);

  const onNewResearch = () => {
    pipeline.startNewSession();
    pipeline.setConfig((c) => ({ ...c, topic: "" }));
    pipeline.setError(null);
    setActiveSection("overview");
    setActiveVersionId(null);
    setNewVersionMode(false);
  };

  const onTogglePin = (id: string) => {
    setPinnedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const onSelectVersion = (versionId: string) => {
    const v = getVersion(versionId);
    if (!v) return;
    setActiveVersionId(versionId);
    pipeline.applySnapshot(v.sessionId, v.topic, v.result);
    setNewVersionMode(false);
  };

  const openNewVersion = () => {
    setNewVersionMode(true);
    setActiveSection("overview");
  };

  return (
    <ThemeProvider>
      <div className="ox-app">
        <div className="ox-main-row">
          <Sidebar
            sessions={pipeline.sessions}
            activeSessionId={pipeline.sessionId}
            onSelectSession={(id) => {
              pipeline.selectSession(id);
              setActiveSection("overview");
              setActiveVersionId(null);
              setNewVersionMode(false);
            }}
            onNewResearch={onNewResearch}
            activeSection={activeSection}
            onSectionChange={setActiveSection}
            pinnedIds={pinnedIds}
            onTogglePin={onTogglePin}
            apiOk={pipeline.apiOk}
            loading={pipeline.loading}
          />

          <div className="ox-workspace-col">
            <WorkspaceView
              activeSection={activeSection}
              config={pipeline.config}
              setConfig={pipeline.setConfig}
              loading={pipeline.loading}
              result={pipeline.result}
              refs={pipeline.refs}
              error={pipeline.error}
              successMsg={pipeline.successMsg}
              apiOk={pipeline.apiOk}
              events={events}
              workflowId={pipeline.workflowId}
            />
            {showComposer && (
              <ResearchComposer
                config={pipeline.config}
                setConfig={pipeline.setConfig}
                loading={pipeline.loading}
                onLaunch={() => void pipeline.launch()}
                defaultExpanded
              />
            )}
            {pipeline.loading && (
              <StatusStrip
                loading={pipeline.loading}
                workflowId={pipeline.workflowId}
                stages={stages}
              />
            )}
            {showNewVersionFab && (
              <button
                type="button"
                className="ox-new-version-fab"
                onClick={openNewVersion}
                title="Run a new version with updated mission"
              >
                <span className="ox-new-version-icon" aria-hidden>
                  +
                </span>
                <span className="ox-new-version-text">New version</span>
              </button>
            )}
          </div>

          {showSettingsRail && (
            <ResearchSettingsRail
              config={pipeline.config}
              setConfig={pipeline.setConfig}
              loading={pipeline.loading}
              versions={versions}
              activeVersionId={activeVersionId}
              onSelectVersion={onSelectVersion}
            />
          )}
        </div>

        {pipeline.loading && (
          <div className="ox-loading-overlay" role="status" aria-live="polite">
            <img src="/orion_logo.png" alt="" className="ox-loading-logo" width={72} height={72} />
            <span className="ox-loading-title">ORION</span>
            <span className="ox-spinner ox-spinner-lg" aria-hidden />
            <span className="ox-loading-caption">
              Running discovery… {pipeline.loadingElapsedSec > 0 ? `(${pipeline.loadingElapsedSec}s)` : ""}
            </span>
            {pipeline.loadingElapsedSec >= 240 && (
              <span className="ox-loading-caption ox-loading-caption-sub">
                Finalizing report and packaging results — please wait.
              </span>
            )}
          </div>
        )}
      </div>
    </ThemeProvider>
  );
}
