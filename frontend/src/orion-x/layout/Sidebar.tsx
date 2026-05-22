import { useState } from "react";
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

function IconPlus() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden>
      <path d="M12 5v14M5 12h14" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

function IconPin({ filled }: { filled?: boolean }) {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill={filled ? "currentColor" : "none"} aria-hidden>
      <path
        d="M12 17v5M8 3h8l-1 7h4l-5 8-5-8h4L8 3z"
        stroke="currentColor"
        strokeWidth="1.75"
        strokeLinejoin="round"
      />
    </svg>
  );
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
  const [pinnedOpen, setPinnedOpen] = useState(true);
  const [recentOpen, setRecentOpen] = useState(true);
  const pinned = sessions.filter((s) => pinnedIds.includes(s.id));
  const recent = sessions.filter((s) => !pinnedIds.includes(s.id));

  const apiLabel =
    apiOk === false ? "Offline" : loading ? "Running" : apiOk ? "Online" : "Connecting";
  const apiClass = apiOk === false ? "offline" : loading ? "busy" : "";

  return (
    <aside className="ox-sidebar">
      <div className="ox-sidebar-brand ox-sidebar-brand-hero">
        <div className="ox-brand-mark" aria-hidden>
          <span className="ox-brand-orbit" />
          <span className="ox-brand-core">O</span>
        </div>
        <div className="ox-sidebar-brand-text">
          <strong className="ox-brand-name">ORION</strong>
          <span className="ox-brand-tagline">Research intelligence</span>
        </div>
        <span className={`ox-status-chip ${apiClass}`} title="API status">
          <span className="dot" />
          {apiLabel}
        </span>
      </div>

      <div className="ox-sidebar-scroll">
        <button type="button" className="ox-btn-primary ox-sidebar-new-btn" onClick={onNewResearch}>
          <IconPlus />
          <span>New research</span>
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
          <div className="ox-sidebar-section ox-sidebar-collapsible">
            <button
              type="button"
              className="ox-sidebar-section-toggle"
              onClick={() => setPinnedOpen((o) => !o)}
              aria-expanded={pinnedOpen}
            >
              <span>Pinned</span>
              <span className="ox-sidebar-chevron" data-open={pinnedOpen} aria-hidden />
            </button>
            {pinnedOpen &&
              pinned.map((s) => (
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

        <div className="ox-sidebar-section ox-sidebar-collapsible">
          <button
            type="button"
            className="ox-sidebar-section-toggle"
            onClick={() => setRecentOpen((o) => !o)}
            aria-expanded={recentOpen}
          >
            <span>Past results</span>
            <span className="ox-sidebar-chevron" data-open={recentOpen} aria-hidden />
          </button>
          {recentOpen &&
            (recent.length === 0 && pinned.length === 0 ? (
              <p className="ox-empty-hint">Completed runs appear here.</p>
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
            ))}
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
      <button
        type="button"
        className={`ox-chip ox-session-pin ${pinned ? "pinned" : ""}`}
        onClick={onPin}
        title={pinned ? "Unpin" : "Pin"}
        aria-label={pinned ? "Unpin session" : "Pin session"}
      >
        <IconPin filled={pinned} />
      </button>
    </div>
  );
}
