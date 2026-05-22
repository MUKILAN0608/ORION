
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import { PanelShell } from "../components/PanelShell";

interface Props {
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  loading: boolean;
  onLaunch: () => void;
  constraintInput: string;
  setConstraintInput: (v: string) => void;
  onAddConstraint: () => void;
  onRemoveConstraint: (i: number) => void;
}

export function ResearchInputEngine({
  config, setConfig, loading, onLaunch,
  constraintInput, setConstraintInput, onAddConstraint, onRemoveConstraint,
}: Props) {
  return (
    <PanelShell title="Research Input Engine" className="ox-col-4">
      <div className="ox-field">
        <label>Research topic</label>
        <textarea
          value={config.topic}
          onChange={(e) => setConfig((c) => ({ ...c, topic: e.target.value }))}
          placeholder="Define your scientific mission…"
          rows={3}
        />
      </div>
      <div className="ox-field">
        <label>Constraint engine</label>
        <div style={{ display: "flex", gap: "0.35rem" }}>
          <input
            value={constraintInput}
            onChange={(e) => setConstraintInput(e.target.value)}
            placeholder="Add constraint…"
            onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), onAddConstraint())}
          />
          <button type="button" className="ox-chip-btn" onClick={onAddConstraint}>
            Add
          </button>
        </div>
        <div style={{ marginTop: "0.35rem" }}>
          {config.constraints.map((c, i) => (
            <span key={i} className="ox-constraint-tag">{c}
              <button
                type="button"
                className="ox-tag-remove"
                onClick={() => onRemoveConstraint(i)}
              >
                Remove
              </button>
            </span>
          ))}
        </div>
      </div>
      <div className="ox-select-row">
        <div className="ox-field">
          <label>Research depth</label>
          <select value={config.depth} onChange={(e) => setConfig((c) => ({ ...c, depth: e.target.value }))}>
            <option value="standard">Standard</option>
            <option value="deep">Deep</option>
            <option value="exhaustive">Exhaustive</option>
          </select>
        </div>
        <div className="ox-field">
          <label>Novelty target</label>
          <select value={config.novelty} onChange={(e) => setConfig((c) => ({ ...c, novelty: e.target.value }))}>
            <option value="moderate">Moderate</option>
            <option value="high">High</option>
            <option value="breakthrough">Breakthrough</option>
          </select>
        </div>
        <div className="ox-field">
          <label>Agent strategy</label>
          <select value={config.agentStrategy} onChange={(e) => setConfig((c) => ({ ...c, agentStrategy: e.target.value }))}>
            <option value="multi-swarm">Multi-swarm</option>
            <option value="council">Scientific council</option>
            <option value="hybrid">Hybrid orchestration</option>
          </select>
        </div>
        <div className="ox-field">
          <label>Compute</label>
          <select value={config.compute} onChange={(e) => setConfig((c) => ({ ...c, compute: e.target.value }))}>
            <option value="cloud">Cloud cluster</option>
            <option value="edge">Edge</option>
            <option value="local">Local</option>
          </select>
        </div>
        <div className="ox-field">
          <label>Reasoning mode</label>
          <select value={config.reasoningMode} onChange={(e) => setConfig((c) => ({ ...c, reasoningMode: e.target.value, agentMode: e.target.value as PipelineConfig["agentMode"] }))}>
            <option value="hybrid">Hybrid</option>
            <option value="normal">Standard</option>
            <option value="powerful">Deep reasoning</option>
          </select>
        </div>
      </div>
      <button type="button" className="ox-btn-primary" disabled={loading} onClick={onLaunch} style={{ marginTop: "0.5rem" }}>
        {loading ? "Autonomous execution…" : "Launch autonomous research"}
      </button>
    </PanelShell>
  );
}
