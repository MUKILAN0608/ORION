import { useCallback, useEffect, useRef, useState } from "react";
import type { AgentMode, OrionResult } from "./types/orion";
import { checkHealth, runVNextPipeline } from "./api/client";
import { getMergedReferences } from "./utils/refs";
import { MetricsRow } from "./components/MetricsRow";
import { ProgressBars } from "./components/ProgressBars";
import { ResultTabs } from "./components/ResultTabs";
import { JsonBlock } from "./components/JsonBlock";
import { DistributedPanel } from "./components/DistributedPanel";
import { SwarmPanel } from "./components/SwarmPanel";

export default function App() {
  const [topic, setTopic] = useState("");
  const [constraints, setConstraints] = useState("");
  const [strictDomainLock, setStrictDomainLock] = useState(true);
  const [agentMode, setAgentMode] = useState<AgentMode>("hybrid");
  const [showRawJson, setShowRawJson] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [result, setResult] = useState<OrionResult | null>(null);
  const [apiOk, setApiOk] = useState<boolean | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    checkHealth().then(setApiOk);
  }, []);

  const onRun = useCallback(async () => {
    const t = topic.trim();
    if (!t) {
      setError("Enter a research topic.");
      return;
    }
    abortRef.current?.abort();
    const ac = new AbortController();
    abortRef.current = ac;
    setLoading(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const resp = await runVNextPipeline(
        {
          topic: t,
          constraints: constraints.trim(),
          strict_domain_lock: strictDomainLock,
          agent_mode: agentMode,
        },
        ac.signal
      );
      if (resp.status === "error" || !resp.result) {
        setError(resp.error || "Pipeline failed.");
        return;
      }
      setResult(resp.result);
      setSuccessMsg(
        `Finished in ${resp.elapsed_seconds != null ? `${resp.elapsed_seconds}s` : "—"}.`
      );
    } catch (e) {
      if ((e as Error).name === "AbortError") return;
      setError((e as Error).message || String(e));
    } finally {
      setLoading(false);
    }
  }, [topic, constraints, strictDomainLock, agentMode]);

  const refs = result ? getMergedReferences(result) : [];
  const litIntel = (result?.literature_intelligence || {}) as Record<string, unknown>;
  const warnings = result?.research_pipeline_warnings || [];
  const stages = result?.profiling?.stage_seconds || {};
  const totalS = stages.total ?? null;
  const saturation = litIntel.research_saturation_estimate as number | string | null;
  const bench = result?.benchmark_intelligence;
  const baselineCount = bench?.mandatory_baselines?.length ?? 0;
  const satF = Number(saturation ?? 0) || 0;
  const workflowId =
    (result as { distributed?: { workflow_id?: string } } | null)?.distributed
      ?.workflow_id ?? null;

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>
          ORION vNext
          {apiOk !== null && (
            <span className={`status-pill ${apiOk ? "ok" : "err"}`}>
              API {apiOk ? "connected" : "offline"}
            </span>
          )}
        </h1>
        <p className="caption">
          Outputs refresh only after each run; nothing here is a fixed demo narrative.
        </p>
      </header>

      <DistributedPanel workflowId={workflowId} running={loading} />
      <SwarmPanel topic={topic} running={loading} result={result} />

      <section className="panel">
        <h2>Controls</h2>
        <div className="controls-grid">
          <div className="field toggle-row">
            <label>
              <input
                type="checkbox"
                checked={strictDomainLock}
                onChange={(e) => setStrictDomainLock(e.target.checked)}
              />
              Strict domain lock
            </label>
          </div>
          <div className="field">
            <label htmlFor="agent-mode">Agent mode</label>
            <select
              id="agent-mode"
              value={agentMode}
              onChange={(e) => setAgentMode(e.target.value as AgentMode)}
            >
              <option value="hybrid">hybrid</option>
              <option value="normal">normal</option>
              <option value="powerful">powerful</option>
            </select>
          </div>
          <div className="field toggle-row">
            <label>
              <input
                type="checkbox"
                checked={showRawJson}
                onChange={(e) => setShowRawJson(e.target.checked)}
              />
              Show raw JSON
            </label>
          </div>
        </div>
      </section>

      <section className="panel">
        <h2>Inputs</h2>
        <div className="field" style={{ marginBottom: "1rem" }}>
          <label htmlFor="topic">Research topic / mission</label>
          <textarea
            id="topic"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Describe the scientific question or objective."
            rows={4}
          />
        </div>
        <div className="field" style={{ marginBottom: "1rem" }}>
          <label htmlFor="constraints">Constraints (comma-separated optional)</label>
          <textarea
            id="constraints"
            value={constraints}
            onChange={(e) => setConstraints(e.target.value)}
            placeholder="e.g. low compute, public data only"
            rows={3}
          />
        </div>
        <button
          type="button"
          className="btn-primary"
          disabled={loading}
          onClick={() => void onRun()}
        >
          {loading ? "Running pipeline…" : "Run pipeline"}
        </button>
      </section>

      {loading && (
        <div className="spinner-overlay">
          <span className="spinner" aria-hidden />
          <span>Running ORION vNext… This may take several minutes.</span>
        </div>
      )}

      {error && <div className="alert alert-error">{error}</div>}
      {successMsg && <div className="alert alert-success">{successMsg}</div>}

      {!result && !loading && (
        <div className="alert alert-info">Run the pipeline to populate this dashboard.</div>
      )}

      {result && (
        <>
          <h2 style={{ marginTop: "1.5rem", fontSize: "1.1rem" }}>Run snapshot</h2>
          <MetricsRow
            refCount={refs.length}
            totalSeconds={totalS != null ? Number(totalS) : null}
            saturation={saturation}
            warningCount={warnings.length}
          />

          {warnings.length > 0 && (
            <section className="panel">
              <h2>Pipeline warnings</h2>
              <ul className="warnings-list">
                {warnings.map((w, i) => (
                  <li key={i}>{w}</li>
                ))}
              </ul>
            </section>
          )}

          <ProgressBars
            refCount={refs.length}
            saturation={satF}
            baselineCount={baselineCount}
          />

          <ResultTabs result={result} />

          {showRawJson && (
            <section className="panel" style={{ marginTop: "1.25rem" }}>
              <h2>Raw result JSON</h2>
              <JsonBlock data={result} maxHeight={600} />
            </section>
          )}
        </>
      )}
    </div>
  );
}
