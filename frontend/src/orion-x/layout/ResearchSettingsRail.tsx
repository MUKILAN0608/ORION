import { useState } from "react";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import type { ResearchVersion } from "../../hooks/useResearchVersions";

type Props = {
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  loading: boolean;
  versions: ResearchVersion[];
  activeVersionId: string | null;
  onSelectVersion: (id: string) => void;
};

function Collapse({
  title,
  defaultOpen = true,
  children,
}: {
  title: string;
  defaultOpen?: boolean;
  children: React.ReactNode;
}) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className={`ox-rail-collapse ${open ? "open" : ""}`}>
      <button type="button" className="ox-rail-collapse-trigger" onClick={() => setOpen((o) => !o)}>
        <span>{title}</span>
        <span className="ox-rail-chevron" aria-hidden />
      </button>
      {open && <div className="ox-rail-collapse-body">{children}</div>}
    </div>
  );
}

/** Pre-run settings only — hidden after results (see OrionXApp). */
export function ResearchSettingsRail({
  config,
  setConfig,
  loading,
  versions,
  activeVersionId,
  onSelectVersion,
}: Props) {
  const currentYear = new Date().getFullYear();

  return (
    <aside className="ox-settings-rail" aria-label="Run settings">
      <p className="ox-rail-intro">Configure this run before launch. Settings hide once results are ready.</p>

      <Collapse title="Run parameters" defaultOpen>
        <label className="ox-rail-field">
          <span>Novelty</span>
          <select
            value={config.novelty}
            disabled={loading}
            onChange={(e) => setConfig((c) => ({ ...c, novelty: e.target.value }))}
          >
            <option value="moderate">Moderate</option>
            <option value="high">High</option>
            <option value="breakthrough">Breakthrough</option>
          </select>
        </label>
        <label className="ox-rail-field">
          <span>Research depth</span>
          <select
            value={config.depth}
            disabled={loading}
            onChange={(e) => setConfig((c) => ({ ...c, depth: e.target.value }))}
          >
            <option value="standard">Standard</option>
            <option value="deep">Deep</option>
            <option value="exhaustive">Exhaustive</option>
          </select>
        </label>
      </Collapse>

      <Collapse title="Literature years" defaultOpen>
        <p className="ox-rail-hint">Default: past 5 years</p>
        <div className="ox-rail-year-row">
          <label className="ox-rail-field">
            <span>From</span>
            <input
              type="number"
              min={1990}
              max={config.literatureYearMax}
              value={config.literatureYearMin}
              disabled={loading}
              onChange={(e) =>
                setConfig((c) => ({
                  ...c,
                  literatureYearMin: Math.min(Number(e.target.value) || currentYear - 5, c.literatureYearMax),
                }))
              }
            />
          </label>
          <label className="ox-rail-field">
            <span>To</span>
            <input
              type="number"
              min={config.literatureYearMin}
              max={currentYear + 1}
              value={config.literatureYearMax}
              disabled={loading}
              onChange={(e) =>
                setConfig((c) => ({
                  ...c,
                  literatureYearMax: Math.max(Number(e.target.value) || currentYear, c.literatureYearMin),
                }))
              }
            />
          </label>
        </div>
        <button
          type="button"
          className="ox-rail-link-btn"
          disabled={loading}
          onClick={() =>
            setConfig((c) => ({
              ...c,
              literatureYearMin: currentYear - 5,
              literatureYearMax: currentYear,
            }))
          }
        >
          Reset to last 5 years
        </button>
      </Collapse>

      {versions.length > 0 && (
        <Collapse title="Versions" defaultOpen>
          <ul className="ox-rail-version-list">
            {versions.map((v) => (
              <li key={v.id}>
                <button
                  type="button"
                  className={activeVersionId === v.id ? "active" : ""}
                  onClick={() => onSelectVersion(v.id)}
                >
                  <span className="ox-rail-version-icon" aria-hidden>
                    ◷
                  </span>
                  <span className="ox-rail-version-text">
                    <strong>{v.label}</strong>
                    <small>
                      {new Date(v.createdAt).toLocaleString(undefined, {
                        month: "short",
                        day: "numeric",
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </small>
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </Collapse>
      )}
    </aside>
  );
}
