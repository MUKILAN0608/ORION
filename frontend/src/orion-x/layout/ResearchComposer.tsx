import { useCallback, useRef } from "react";
import type { PipelineConfig } from "../../hooks/useOrionPipeline";

type Props = {
  config: PipelineConfig;
  setConfig: React.Dispatch<React.SetStateAction<PipelineConfig>>;
  loading: boolean;
  onLaunch: () => void;
};

export function ResearchComposer({ config, setConfig, loading, onLaunch }: Props) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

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
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, []);

  return (
    <footer className="ox-composer" role="form" aria-label="Research composer">
      <div className="ox-composer-inner">
        <div className="ox-composer-main">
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
            placeholder="Define your research mission — domain, objectives, and constraints…"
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

        <div className="ox-composer-toolbar">
          <div className="ox-composer-selects">
            <label className="ox-composer-field">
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
            <label className="ox-composer-field">
              <span>Depth</span>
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
          </div>
        </div>
      </div>
    </footer>
  );
}
