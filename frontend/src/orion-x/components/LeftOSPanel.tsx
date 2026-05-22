import { useState } from "react";
import type { ResearchSession } from "../../hooks/useResearchSessions";

const PLATFORM_LINKS = [
  { id: "memory", label: "Semantic research memory" },
  { id: "lineage", label: "Research lineage" },
  { id: "embeddings", label: "Knowledge embeddings" },
  { id: "agents", label: "Agent fabric" },
  { id: "org", label: "Organization cloud" },
  { id: "api", label: "API infrastructure" },
  { id: "billing", label: "Billing" },
  { id: "security", label: "Security" },
];

const TOPIC_SECTIONS = [
  "Overview",
  "Literature",
  "Experiments",
  "Agents",
  "Knowledge Graph",
  "Outputs",
  "Versions",
];

interface LeftOSPanelProps {
  topic: string;
  sessions: ResearchSession[];
  activeSessionId: string | null;
  onSelectSession: (id: string) => void;
  onNewResearch: () => void;
  activeSection: string;
  onSectionChange: (s: string) => void;
  versionTreeText: string | null;
}

export function LeftOSPanel({
  topic,
  sessions,
  activeSessionId,
  onSelectSession,
  onNewResearch,
  activeSection,
  onSectionChange,
  versionTreeText,
}: LeftOSPanelProps) {
  const [expandedTopic, setExpandedTopic] = useState(true);

  return (
    <aside className="ox-left">
      <div className="ox-left-scroll">
        <button type="button" className="ox-btn-primary" onClick={onNewResearch}>
          New autonomous research
        </button>

        <div className="ox-sidebar-section">
          <div className="ox-sidebar-label">Research sessions</div>
          {sessions.length === 0 && (
            <p className="ox-empty-hint">No sessions yet. Start a research run.</p>
          )}
          {sessions.map((ws) => (
            <button
              key={ws.id}
              type="button"
              className={`ox-workspace-card ${ws.id === activeSessionId ? "active" : ""}`}
              onClick={() => onSelectSession(ws.id)}
            >
              <p className="title">{ws.topic}</p>
              <p className="meta">{ws.status}</p>
            </button>
          ))}
        </div>

        {topic && (
          <div className="ox-sidebar-section">
            <button
              type="button"
              className="ox-sidebar-item active"
              onClick={() => setExpandedTopic((e) => !e)}
            >
              <span className="ox-chevron">{expandedTopic ? "−" : "+"}</span>
              {topic.length > 36 ? `${topic.slice(0, 36)}…` : topic}
            </button>
            {expandedTopic && (
              <div className="ox-nested-nav">
                {TOPIC_SECTIONS.map((s) => (
                  <button
                    key={s}
                    type="button"
                    className={`ox-sidebar-item ${activeSection === s ? "active" : ""}`}
                    onClick={() => onSectionChange(s)}
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        <div className="ox-sidebar-section">
          <div className="ox-sidebar-label">Version lineage</div>
          {versionTreeText ? (
            <pre className="ox-tree">{versionTreeText}</pre>
          ) : (
            <p className="ox-empty-hint">Version branches appear after research output is generated.</p>
          )}
        </div>

        <div className="ox-sidebar-section">
          <div className="ox-sidebar-label">Platform</div>
          {PLATFORM_LINKS.map((item) => (
            <button key={item.id} type="button" className="ox-sidebar-item">
              {item.label}
            </button>
          ))}
        </div>
      </div>
    </aside>
  );
}
