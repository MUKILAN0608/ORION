import { useState } from "react";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import { mergeUniqueConstraints, sentenceTokenize } from "../../utils/sentenceTokenize";

type Props = {
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  loading: boolean;
  compact?: boolean;
};

export function MissionConstraintsPanel({ config, setConfig, loading, compact }: Props) {
  const [draft, setDraft] = useState("");

  const add = () => {
    const parts = sentenceTokenize(draft);
    if (!parts.length) return;
    setConfig((c) => ({
      ...c,
      constraints: mergeUniqueConstraints(c.constraints, parts),
    }));
    setDraft("");
  };

  return (
    <section className={`ox-mission-constraints ${compact ? "compact" : ""}`}>
      <div className="ox-mission-constraints-head">
        <h3>Research constraints</h3>
        <p>Requirements are split into sentences automatically.</p>
      </div>
      <div className="ox-mission-constraint-add">
        <textarea
          value={draft}
          disabled={loading}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="e.g. Target IEEE venues. Must include real-world deployment metrics…"
          rows={compact ? 2 : 3}
        />
        <button type="button" className="ox-btn ox-btn-sm" disabled={loading || !draft.trim()} onClick={add}>
          Add
        </button>
      </div>
      {config.constraints.length > 0 ? (
        <ul className="ox-mission-constraint-tags">
          {config.constraints.map((c, i) => (
            <li key={i}>
              <span>{c}</span>
              <button
                type="button"
                aria-label="Remove"
                disabled={loading}
                onClick={() =>
                  setConfig((prev) => ({
                    ...prev,
                    constraints: prev.constraints.filter((_, idx) => idx !== i),
                  }))
                }
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      ) : (
        <p className="ox-mission-bar-muted">No constraints yet — optional but recommended for focused synthesis.</p>
      )}
    </section>
  );
}
