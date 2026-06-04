import { useCallback, useEffect, useRef, useState } from "react";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";
import { mergeUniqueConstraints, sentenceTokenize } from "../../utils/sentenceTokenize";

type Props = {
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  loading: boolean;
  onLaunch: () => void;
  defaultExpanded?: boolean;
};

export function ResearchComposer({
  config,
  setConfig,
  loading,
  onLaunch,
  defaultExpanded = true,
}: Props) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const [constraintDraft, setConstraintDraft] = useState("");
  const [constraintsOpen, setConstraintsOpen] = useState(false);
  const [expanded, setExpanded] = useState(defaultExpanded);

  useEffect(() => {
    const onFocus = () => {
      setExpanded(true);
      requestAnimationFrame(() => textareaRef.current?.focus());
    };
    window.addEventListener("orion:focus-composer", onFocus);
    return () => window.removeEventListener("orion:focus-composer", onFocus);
  }, []);

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (!loading && config.topic.trim()) onLaunch();
    }
  };

  const resize = useCallback(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 200)}px`;
  }, []);

  const addConstraints = () => {
    const parts = sentenceTokenize(constraintDraft);
    if (!parts.length) return;
    setConfig((c) => ({
      ...c,
      constraints: mergeUniqueConstraints(c.constraints, parts),
    }));
    setConstraintDraft("");
    setConstraintsOpen(false);
  };

  return (
    <footer
      className={`ox-composer ox-composer-dock ${expanded ? "expanded" : "collapsed"}`}
      role="form"
      aria-label="Research composer"
    >
      <button
        type="button"
        className="ox-composer-collapse-toggle"
        onClick={() => setExpanded((e) => !e)}
        aria-expanded={expanded}
        aria-label={expanded ? "Collapse chat bar" : "Expand chat bar"}
      >
        <span className="ox-composer-collapse-label">
          {expanded ? "Hide mission bar" : "Mission & launch"}
        </span>
        <svg
          className={`ox-composer-chevron ${expanded ? "up" : ""}`}
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          aria-hidden
        >
          <path
            d="M6 9l6 6 6-6"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </button>

      {expanded && (
        <div className="ox-composer-inner">
          {config.constraints.length > 0 && (
            <div className="ox-composer-constraints">
              {config.constraints.map((c, i) => (
                <span key={i} className="ox-composer-chip">
                  {c}
                  <button
                    type="button"
                    aria-label="Remove constraint"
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
                </span>
              ))}
            </div>
          )}

          <div className="ox-composer-main">
            <button
              type="button"
              className={`ox-composer-add ${constraintsOpen ? "active" : ""}`}
              disabled={loading}
              onClick={() => setConstraintsOpen((o) => !o)}
              aria-label="Add constraints"
              aria-expanded={constraintsOpen}
              title="Add constraints"
            >
              <span aria-hidden>+</span>
            </button>
            <textarea
              ref={textareaRef}
              className="ox-composer-input"
              value={config.topic}
              onChange={(e) => {
                setConfig((c) => ({ ...c, topic: e.target.value }));
                resize();
              }}
              onKeyDown={onKeyDown}
              onInput={resize}
              placeholder="Research mission — objectives, domain, and success criteria…"
              rows={1}
              disabled={loading}
              aria-label="Research mission"
            />
            <button
              type="button"
              className="ox-composer-send"
              disabled={loading || !config.topic.trim()}
              onClick={onLaunch}
              aria-label="Launch research"
            >
              {loading ? (
                <span className="ox-spinner ox-spinner-sm" aria-hidden />
              ) : (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden>
                  <path
                    d="M5 12h14M13 6l6 6-6 6"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              )}
            </button>
          </div>

          {constraintsOpen && (
            <div className="ox-composer-constraints-popover" role="dialog" aria-label="Add constraints">
              <p className="ox-composer-popover-hint">
                Constraints are applied separately from the problem statement in your report.
              </p>
              <div className="ox-composer-constraint-row">
                <textarea
                  className="ox-composer-constraint-input"
                  value={constraintDraft}
                  disabled={loading}
                  onChange={(e) => setConstraintDraft(e.target.value)}
                  placeholder="Scope, datasets, baselines, evaluation requirements…"
                  rows={2}
                  autoFocus
                />
                <button
                  type="button"
                  className="ox-btn ox-btn-sm ox-btn-primary"
                  disabled={loading || !constraintDraft.trim()}
                  onClick={addConstraints}
                >
                  Apply
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </footer>
  );
}
