import { useState } from "react";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import type { ResearchVersion } from "../../hooks/useResearchVersions";

type Props = {
  topicPreview: string;
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  versions: ResearchVersion[];
  activeVersionId: string | null;
  onSelectVersion: (id: string) => void;
  constraintInput: string;
  setConstraintInput: (v: string) => void;
  onAddConstraint: () => void;
};

export function TopicMissionBar({
  topicPreview,
  config,
  setConfig,
  versions,
  activeVersionId,
  onSelectVersion,
  constraintInput,
  setConstraintInput,
  onAddConstraint,
}: Props) {
  const [open, setOpen] = useState(false);
  const line = topicPreview.trim() || "Define your research mission below…";
  const short = line.length > 96 ? `${line.slice(0, 94)}…` : line;

  return (
    <div className="ox-mission-bar">
      <button
        type="button"
        className="ox-mission-bar-trigger"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
      >
        <span className="ox-mission-bar-label">Mission</span>
        <span className="ox-mission-bar-text">{short}</span>
        <span className="ox-mission-bar-meta">
          {versions.length > 0 ? `${versions.length} versions` : "No versions yet"}
          {config.constraints.length > 0 ? ` · ${config.constraints.length} constraints` : ""}
        </span>
        <span className={`ox-mission-bar-chevron ${open ? "open" : ""}`} aria-hidden />
      </button>

      {open && (
        <div className="ox-mission-bar-panel">
          <div className="ox-mission-bar-row">
            <div className="ox-mission-bar-block">
              <h4>Research versions</h4>
              {versions.length === 0 ? (
                <p className="ox-mission-bar-muted">Complete a run to capture version snapshots for this session.</p>
              ) : (
                <ul className="ox-mission-version-list">
                  {versions.map((v) => (
                    <li key={v.id}>
                      <button
                        type="button"
                        className={`ox-mission-version-btn ${activeVersionId === v.id ? "active" : ""}`}
                        onClick={() => onSelectVersion(v.id)}
                      >
                        <span className="v-label">{v.label}</span>
                        <span className="v-time">
                          {new Date(v.createdAt).toLocaleString(undefined, {
                            month: "short",
                            day: "numeric",
                            hour: "2-digit",
                            minute: "2-digit",
                          })}
                        </span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <div className="ox-mission-bar-block">
              <h4>Constraints</h4>
              <div className="ox-mission-constraint-add">
                <input
                  value={constraintInput}
                  onChange={(e) => setConstraintInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      onAddConstraint();
                    }
                  }}
                  placeholder="Add a constraint (press Enter)"
                />
                <button type="button" className="ox-btn ox-btn-sm" onClick={onAddConstraint}>
                  Add
                </button>
              </div>
              {config.constraints.length > 0 ? (
                <div className="ox-mission-constraint-tags">
                  {config.constraints.map((c, i) => (
                    <span key={i} className="ox-mission-tag">
                      {c}
                      <button
                        type="button"
                        aria-label="Remove constraint"
                        onClick={() =>
                          setConfig((prev) => ({
                            ...prev,
                            constraints: prev.constraints.filter((_, idx) => idx !== i),
                          }))
                        }
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              ) : (
                <p className="ox-mission-bar-muted">No constraints yet.</p>
              )}
              <label className="ox-mission-lock">
                <input
                  type="checkbox"
                  checked={config.strictDomainLock}
                  onChange={(e) =>
                    setConfig((c) => ({ ...c, strictDomainLock: e.target.checked }))
                  }
                />
                <span>Lock research domain (recommended)</span>
              </label>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
