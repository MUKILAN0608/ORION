
import type { PipelineConfig } from "../../hooks/useOrionPipeline";

type Props = {
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  loading: boolean;
  onLaunch: () => void;
  constraintInput: string;
  setConstraintInput: (v: string) => void;
  onAddConstraint: () => void;
  onRemoveConstraint: (i: number) => void;
};

export function ResearchStudio({
  config, setConfig, loading, onLaunch,
  constraintInput, setConstraintInput, onAddConstraint, onRemoveConstraint,
}: Props) {
  return (
    <section className="ox-hero">
      <h2>Research studio</h2>
      <p>Configure and launch autonomous multi-agent scientific intelligence across literature, novelty, validation, and synthesis.</p>
      <div className="ox-hero-grid">
        <div className="ox-field" style={{ gridColumn: "1 / -1" }}>
          <label>Research mission</label>
          <textarea
            value={config.topic}
            onChange={(e) => setConfig((c) => ({ ...c, topic: e.target.value }))}
            placeholder="Define the scientific question, domain, and objectives…"
            rows={3}
          />
        </div>
        <div className="ox-field">
          <label>Constraints</label>
          <div className="ox-constraint-row">
            <input
              value={constraintInput}
              onChange={(e) => setConstraintInput(e.target.value)}
              placeholder="Add constraint"
              onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), onAddConstraint())}
            />
            <button type="button" className="ox-btn" onClick={onAddConstraint}>Add</button>
          </div>
          <div style={{ marginTop: 8 }}>
            {config.constraints.map((c, i) => (
              <span key={i} className="ox-tag">{c}<button type="button" onClick={() => onRemoveConstraint(i)}>Remove</button></span>
            ))}
          </div>
        </div>
      </div>
      <div className="ox-config-row">
        <div className="ox-field"><label>Depth</label>
          <select value={config.depth} onChange={(e) => setConfig((c) => ({ ...c, depth: e.target.value }))}>
            <option value="standard">Standard</option><option value="deep">Deep</option><option value="exhaustive">Exhaustive</option>
          </select></div>
        <div className="ox-field"><label>Novelty</label>
          <select value={config.novelty} onChange={(e) => setConfig((c) => ({ ...c, novelty: e.target.value }))}>
            <option value="moderate">Moderate</option><option value="high">High</option><option value="breakthrough">Breakthrough</option>
          </select></div>
        <div className="ox-field"><label>Agents</label>
          <select value={config.agentStrategy} onChange={(e) => setConfig((c) => ({ ...c, agentStrategy: e.target.value }))}>
            <option value="multi-swarm">Multi-swarm</option><option value="council">Council</option><option value="hybrid">Hybrid</option>
          </select></div>
        <div className="ox-field"><label>Reasoning</label>
          <select value={config.reasoningMode} onChange={(e) => setConfig((c) => ({ ...c, reasoningMode: e.target.value, agentMode: e.target.value as PipelineConfig["agentMode"] }))}>
            <option value="hybrid">Hybrid</option><option value="normal">Standard</option><option value="powerful">Deep</option>
          </select></div>
      </div>
      <div className="ox-hero-actions">
        <button type="button" className="ox-btn-primary" disabled={loading} onClick={onLaunch}>
          {loading ? "Executing pipeline…" : "Launch autonomous research"}
        </button>
        <span style={{ fontSize: 11, color: "var(--ox-text-muted)" }}>Strict domain lock {config.strictDomainLock ? "on" : "off"}</span>
      </div>
    </section>
  );
}
