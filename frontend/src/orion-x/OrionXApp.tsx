import { useState } from "react";
import { ThemeProvider } from "../context/ThemeContext";
import { useOrionPipeline } from "../hooks/useOrionPipeline";
import { useWorkflowActivity } from "../hooks/useWorkflowActivity";
import { useResearchVersions } from "../hooks/useResearchVersions";
import { Sidebar } from "./layout/Sidebar";
import { WorkspaceView } from "./workspace/WorkspaceView";
import { StatusStrip } from "./layout/StatusStrip";
import { ResearchComposer } from "./layout/ResearchComposer";
import { TopicMissionBar } from "./layout/TopicMissionBar";
import { profilingStages } from "../utils/researchMetrics";
import type { WorkspaceSection } from "./navigation";

export default function OrionXApp() {
  const [activeSection, setActiveSection] = useState<WorkspaceSection>("overview");
  const [pinnedIds, setPinnedIds] = useState<string[]>([]);
  const [constraintInput, setConstraintInput] = useState("");
  const [activeVersionId, setActiveVersionId] = useState<string | null>(null);

  const pipeline = useOrionPipeline();
  const { listForSession, getVersion } = useResearchVersions();
  const events = useWorkflowActivity(pipeline.workflowId, pipeline.loading);
  const stages = profilingStages(pipeline.result);
  const versions = listForSession(pipeline.sessionId);
  const topicPreview = pipeline.config.topic.trim() || pipeline.result?.mission || "";

  const onNewResearch = () => {
    pipeline.startNewSession();
    pipeline.setConfig((c) => ({ ...c, topic: "" }));
    pipeline.setError(null);
    setActiveSection("overview");
    setActiveVersionId(null);
  };

  const onTogglePin = (id: string) => {
    setPinnedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const onAddConstraint = () => {
    const c = constraintInput.trim();
    if (!c) return;
    pipeline.setConfig((prev) => ({ ...prev, constraints: [...prev.constraints, c] }));
    setConstraintInput("");
  };

  const onSelectVersion = (versionId: string) => {
    const v = getVersion(versionId);
    if (!v) return;
    setActiveVersionId(versionId);
    pipeline.applySnapshot(v.sessionId, v.topic, v.result);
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
            <TopicMissionBar
              topicPreview={topicPreview}
              config={pipeline.config}
              setConfig={pipeline.setConfig}
              versions={versions}
              activeVersionId={activeVersionId}
              onSelectVersion={onSelectVersion}
              constraintInput={constraintInput}
              setConstraintInput={setConstraintInput}
              onAddConstraint={onAddConstraint}
            />
            <WorkspaceView
              activeSection={activeSection}
              config={pipeline.config}
              loading={pipeline.loading}
              result={pipeline.result}
              refs={pipeline.refs}
              error={pipeline.error}
              successMsg={pipeline.successMsg}
              apiOk={pipeline.apiOk}
              events={events}
              workflowId={pipeline.workflowId}
            />
            <ResearchComposer
              config={pipeline.config}
              setConfig={pipeline.setConfig}
              loading={pipeline.loading}
              onLaunch={() => void pipeline.launch()}
            />
            <StatusStrip
              loading={pipeline.loading}
              workflowId={pipeline.workflowId}
              stages={stages}
            />
          </div>
        </div>

        {pipeline.loading && (
          <div className="ox-loading-overlay" role="status" aria-live="polite">
            <span className="ox-spinner" aria-hidden />
            <span>Running discovery…</span>
          </div>
        )}
      </div>
    </ThemeProvider>
  );
}
