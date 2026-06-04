import { Link } from "react-router-dom";
import { useMemo, useState } from "react";
import {
  BookOpen,
  FileText,
  FlaskConical,
  SearchCheck,
  ShieldAlert,
} from "lucide-react";
import type { ResearchSession } from "../../types/researchSession";
import { WORKSPACE_SECTIONS, type WorkspaceSection } from "../navigation";

type Props = {
  sessions: ResearchSession[];
  activeSessionId: string | null;
  onSelectSession: (id: string) => void;
  onNewResearch: () => void;
  activeSection: WorkspaceSection | "diagnostics";
  onSectionChange: (section: WorkspaceSection | "diagnostics") => void;
  pinnedIds: string[];
  onTogglePin: (id: string) => void;
  apiOk: boolean | null;
  loading: boolean;
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
};

const SECTION_ICONS: Record<WorkspaceSection, typeof FileText> = {
  frontpage: FileText,
  literature: BookOpen,
  methodology: FlaskConical,
  summary: SearchCheck,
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
  mobileOpen = false,
  onCloseMobile,
}: Props) {
  const [pinnedOpen, setPinnedOpen] = useState(true);
  const [recentOpen, setRecentOpen] = useState(true);
  const pinned = sessions.filter((s) => pinnedIds.includes(s.id));
  const recent = sessions.filter((s) => !pinnedIds.includes(s.id));
  const progress = useMemo(() => {
    if (activeSection === "diagnostics") return 0;
    const idx = WORKSPACE_SECTIONS.findIndex((item) => item.id === activeSection);
    return idx >= 0 ? ((idx + 1) / WORKSPACE_SECTIONS.length) * 100 : 0;
  }, [activeSection]);

  const apiLabel =
    apiOk === false ? "Offline" : loading ? "Busy" : apiOk ? "Online" : "Ready";
  const apiClass = apiOk === false ? "offline" : loading ? "busy" : "";

  return (
    <aside className={`ox-sidebar ${mobileOpen ? "mobile-open" : ""}`}>
      <div className="ox-sidebar-brand ox-sidebar-brand-hero">
        <img src="/orion_logo.svg" alt="" className="ox-sidebar-logo" width={40} height={40} />
        <div className="ox-sidebar-brand-text">
          <strong className="ox-brand-name">ORION</strong>
          <span className="ox-brand-tagline">Scientific intelligence</span>
        </div>
        <span className={`ox-status-chip ${apiClass}`} title="API status">
          <span className="dot" />
          {apiLabel}
        </span>
        <button type="button" className="ox-sidebar-mobile-close" onClick={onCloseMobile}>
          Close
        </button>
      </div>

      <div className="ox-sidebar-progress">
        <span>Research workspace progress</span>
        <div className="ox-sidebar-progress-bar">
          <div className="ox-sidebar-progress-fill" style={{ width: `${progress}%` }} />
        </div>
      </div>

      <div className="ox-sidebar-scroll">
        <button type="button" className="ox-btn-primary ox-sidebar-new-btn" onClick={onNewResearch}>
          <IconPlus />
          <span>New research</span>
        </button>

        <nav className="ox-sidebar-section" aria-label="Workspace">
          <div className="ox-sidebar-section-title">Workspace</div>
          {WORKSPACE_SECTIONS.map((item) => (
            (() => {
              const Icon = SECTION_ICONS[item.id];
              return (
                <button
                  key={item.id}
                  type="button"
                  className={`ox-sidebar-nav-item ${activeSection === item.id ? "active" : ""}`}
                  onClick={() => {
                    onSectionChange(item.id);
                    onCloseMobile?.();
                  }}
                  aria-current={activeSection === item.id ? "page" : undefined}
                >
                  <Icon size={15} />
                  <span>{item.label}</span>
                </button>
              );
            })()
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
        <Link to="/" className="ox-sidebar-item ox-sidebar-home">
          Home
        </Link>
        <button
          type="button"
          className={`ox-sidebar-item ox-sidebar-diagnostics ${activeSection === "diagnostics" ? "active" : ""}`}
          onClick={() => {
            onSectionChange("diagnostics");
            onCloseMobile?.();
          }}
          aria-current={activeSection === "diagnostics" ? "page" : undefined}
        >
          <ShieldAlert size={15} />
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
