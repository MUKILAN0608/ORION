import { useTheme } from "../../context/ThemeContext";
import type { ResearchSession } from "../../hooks/useResearchSessions";
import { WORKSPACE_SECTIONS, type WorkspaceSection } from "../navigation";

type Props = {
  sessions: ResearchSession[];
  activeSessionId: string | null;
  onSelectSession: (id: string) => void;
  onNewResearch: () => void;
  activeSection: WorkspaceSection;
  onSectionChange: (section: WorkspaceSection) => void;
  pinnedIds: string[];
  onTogglePin: (id: string) => void;
  apiOk: boolean | null;
  loading: boolean;
};

function statusBadge(status: ResearchSession["status"]) {
  if (status === "running") return "ox-badge-running";
  if (status === "complete") return "ox-badge-complete";
  if (status === "failed") return "ox-badge-failed";
  return "ox-badge-idle";
}

export function Sidebar({
  sessions,
  activeSessionId,
  onSelectSession,
  onNewResearch,
  activeSection,
  onSectionChange,
  pinnedIds,
  onTogglePin,
  apiOk,
  loading,
}: Props) {
  const { theme, toggleTheme } = useTheme();
  const pinned = sessions.filter((s) => pinnedIds.includes(s.id));
  const recent = sessions.filter((s) => !pinnedIds.includes(s.id));

  const apiLabel =
    apiOk === false ? "Offline" : loading ? "Running" : apiOk ? "Online" : "Connecting";
  const apiClass =
    apiOk === false ? "offline" : loading ? "busy" : "";

  return (
    <aside className="ox-sidebar">
      <div className="ox-sidebar-brand">
        <div className="ox-brand-icon">OX</div>
        <div className="ox-sidebar-brand-text">
          <strong>ORION X</strong>
          <span>Scientific intelligence cloud</span>
        </div>
        <span className={`ox-status-chip ${apiClass}`} title="API status">
          <span className="dot" />
          {apiLabel}
        </span>
      </div>

      <div className="ox-sidebar-scroll">
        <button
          type="button"
          className="ox-btn-primary ox-sidebar-new-btn"
          onClick={onNewResearch}
        >
          New research
        </button>

        <nav className="ox-sidebar-section" aria-label="Workspace">
          <div className="ox-sidebar-section-title">Workspace</div>
          {WORKSPACE_SECTIONS.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`ox-sidebar-nav-item ${activeSection === item.id ? "active" : ""}`}
              onClick={() => onSectionChange(item.id)}
              aria-current={activeSection === item.id ? "page" : undefined}
            >
              {item.label}
            </button>
          ))}
        </nav>

        {pinned.length > 0 && (
          <div className="ox-sidebar-section">
            <div className="ox-sidebar-section-title">Pinned</div>
            {pinned.map((s) => (
              <SessionCard
                key={s.id}
                session={s}
                active={s.id === activeSessionId}
                onSelect={() => onSelectSession(s.id)}
                onPin={() => onTogglePin(s.id)}
                pinned
              />
            ))}
          </div>
        )}

        <div className="ox-sidebar-section">
          <div className="ox-sidebar-section-title">Past results</div>
          {recent.length === 0 && pinned.length === 0 ? (
            <p className="ox-empty-hint">Completed runs appear here. Select one to view outputs.</p>
          ) : (
            recent.map((s) => (
              <SessionCard
                key={s.id}
                session={s}
                active={s.id === activeSessionId}
                onSelect={() => onSelectSession(s.id)}
                onPin={() => onTogglePin(s.id)}
                pinned={false}
              />
            ))
          )}
        </div>
      </div>

      <div className="ox-sidebar-footer">
        <button
          type="button"
          className={`ox-sidebar-item ox-sidebar-diagnostics ${activeSection === "activity" ? "active" : ""}`}
          onClick={() => onSectionChange("activity")}
          aria-current={activeSection === "activity" ? "page" : undefined}
        >
          Diagnostics
        </button>
        <button type="button" className="ox-sidebar-item" onClick={toggleTheme}>
          {theme === "dark" ? "Light theme" : "Dark theme"}
        </button>
      </div>
    </aside>
  );
}

function SessionCard({
  session,
  active,
  onSelect,
  onPin,
  pinned,
}: {
  session: ResearchSession;
  active: boolean;
  onSelect: () => void;
  onPin: () => void;
  pinned: boolean;
}) {
  return (
    <div className={`ox-session-card ${active ? "active" : ""}`}>
      <button type="button" className="ox-session-select" onClick={onSelect}>
        <p className="title">{session.topic}</p>
        <div className="ox-session-meta">
          <span className={`ox-badge ${statusBadge(session.status)}`}>{session.status}</span>
          <span className="ox-session-time">
            {new Date(session.updatedAt).toLocaleString(undefined, {
              month: "short",
              day: "numeric",
              hour: "2-digit",
              minute: "2-digit",
            })}
          </span>
        </div>
      </button>
      <button type="button" className="ox-chip ox-session-pin" onClick={onPin}>
        {pinned ? "Unpin" : "Pin"}
      </button>
    </div>
  );
}
