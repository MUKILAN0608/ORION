import { useEffect, useState } from "react";
import { PanelLeftOpen } from "lucide-react";
import { useLocation, useNavigate } from "react-router-dom";
import { useOrionPipeline } from "../hooks/useOrionPipeline";
import { useWorkflowActivity } from "../hooks/useWorkflowActivity";
import { useResearchVersions } from "../hooks/useResearchVersions";
import { Sidebar } from "./layout/Sidebar";
import { MobileBottomNav } from "./layout/MobileBottomNav";
import { WorkspaceView } from "./workspace/WorkspaceView";
import { StatusStrip } from "./layout/StatusStrip";
import { ResearchComposer } from "./layout/ResearchComposer";
import { ResearchSettingsRail } from "./layout/ResearchSettingsRail";
import { profilingStages } from "../utils/researchMetrics";
import { appSectionFromPath, appSectionPath } from "./routes";
import { sectionLabel } from "./navigation";
import type { WorkspaceSection } from "./navigation";

export default function OrionXApp() {
  const [pinnedIds, setPinnedIds] = useState<string[]>([]);
  const [activeVersionId, setActiveVersionId] = useState<string | null>(null);
  const [newVersionMode, setNewVersionMode] = useState(false);
  const [isMobile, setIsMobile] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const activeSection = appSectionFromPath(location.pathname);

  const pipeline = useOrionPipeline();
  const { listForSession, getVersion } = useResearchVersions();
  const events = useWorkflowActivity(pipeline.workflowId, pipeline.loading);
  const stages = profilingStages(pipeline.result);
  const versions = listForSession(pipeline.sessionId);

  const hasResult = Boolean(pipeline.result);
  const showComposer =
    activeSection === "frontpage" && (!hasResult || newVersionMode) && !pipeline.loading;
  const showSettingsRail =
    activeSection === "frontpage" && ((!hasResult && !pipeline.loading) || newVersionMode);
  const showNewVersionFab =
    activeSection === "frontpage" && hasResult && !newVersionMode && !pipeline.loading;

  useEffect(() => {
    const p = location.pathname.replace(/\/+$/, "") || "/";
    if (p === "/app" || p === "/app/") {
      navigate(appSectionPath("frontpage"), { replace: true });
    }
  }, [location.pathname, navigate]);

  useEffect(() => {
    if (pipeline.loading) setNewVersionMode(false);
  }, [pipeline.loading]);

  useEffect(() => {
    const onResize = () => setIsMobile(window.innerWidth <= 900);
    onResize();
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  useEffect(() => {
    if (!isMobile) setMobileNavOpen(false);
  }, [isMobile, activeSection]);

  const goToSection = (section: WorkspaceSection | "diagnostics") => {
    navigate(appSectionPath(section));
  };

  const onNewResearch = () => {
    pipeline.startNewSession();
    pipeline.setConfig((c) => ({ ...c, topic: "" }));
    pipeline.setError(null);
    navigate(appSectionPath("frontpage"));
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
    navigate(appSectionPath("frontpage"));
  };

  const workspaceSection =
    activeSection === "diagnostics" ? "frontpage" : activeSection;

  return (
    <div className="ox-app">
      {isMobile && mobileNavOpen && (
        <button
          type="button"
          className="ox-mobile-sidebar-backdrop"
          aria-label="Close navigation"
          onClick={() => setMobileNavOpen(false)}
        />
      )}
      <div className="ox-main-row">
        <Sidebar
          sessions={pipeline.sessions}
          activeSessionId={pipeline.sessionId}
          onSelectSession={(id) => {
            pipeline.selectSession(id);
            navigate(appSectionPath("frontpage"));
            setActiveVersionId(null);
            setNewVersionMode(false);
          }}
          onNewResearch={onNewResearch}
          activeSection={activeSection}
          onSectionChange={goToSection}
          pinnedIds={pinnedIds}
          onTogglePin={onTogglePin}
          apiOk={pipeline.apiOk}
          loading={pipeline.loading}
          mobileOpen={mobileNavOpen}
          onCloseMobile={() => setMobileNavOpen(false)}
        />

        <div className="ox-workspace-col">
          {isMobile && (
            <button
              type="button"
              className="ox-mobile-nav-toggle"
              onClick={() => setMobileNavOpen(true)}
              aria-label="Open navigation"
            >
              <PanelLeftOpen size={18} />
              <span>{sectionLabel(activeSection)}</span>
            </button>
          )}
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

      {isMobile && activeSection !== "diagnostics" && (
        <MobileBottomNav activeSection={workspaceSection} onSectionChange={goToSection} />
      )}

      {pipeline.loading && activeSection !== "frontpage" && (
        <div className="ox-loading-overlay" role="status" aria-live="polite">
          <img src="/orion_logo.svg" alt="" className="ox-loading-logo" width={72} height={72} />
          <span className="ox-loading-title">ORION</span>
          <span className="ox-spinner ox-spinner-lg" aria-hidden />
          <span className="ox-loading-caption">
            Generating research report…
            {pipeline.loadingElapsedSec > 0 ? ` (${pipeline.loadingElapsedSec}s)` : ""}
          </span>
          {pipeline.loadingElapsedSec >= 240 && (
            <span className="ox-loading-caption ox-loading-caption-sub">
              Finalizing report and packaging results — please wait.
            </span>
          )}
        </div>
      )}
    </div>
  );
}
