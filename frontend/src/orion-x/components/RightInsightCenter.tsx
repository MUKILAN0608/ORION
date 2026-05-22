import { useState } from "react";
import type { OrionResult } from "../../types/orion";
import type { ServiceHealth } from "../../api/platform";

const TABS = ["Insights", "Reasoning", "Sources", "Agents", "Risks", "Memory", "Infrastructure"] as const;

interface Props {
  result: OrionResult | null;
  loading: boolean;
  workflowId: string | null;
  services: ServiceHealth[];
  routedAgents: string[];
}

export function RightInsightCenter({
  result,
  loading,
  workflowId,
  services,
  routedAgents,
}: Props) {
  const [tab, setTab] = useState<string>("Insights");
  const warnings = result?.research_pipeline_warnings ?? [];
  const summary = result?.executive_summary || result?.formatted_report?.slice(0, 500);

  return (
    <aside className="ox-right">
      <nav className="ox-tabs">
        {TABS.map((t) => (
          <button key={t} type="button" className={`ox-tab ${tab === t ? "active" : ""}`} onClick={() => setTab(t)}>
            {t}
          </button>
        ))}
      </nav>
      <div className="ox-right-scroll">
        {tab === "Insights" && (
          <>
            <div className="ox-insight-block">
              <h4>Live reasoning</h4>
              <p>
                {loading
                  ? "Orchestrating multi-agent research pipeline."
                  : summary || "Launch autonomous research to populate insights."}
              </p>
            </div>
            {workflowId && (
              <div className="ox-insight-block">
                <h4>Workflow ID</h4>
                <p className="ox-mono-line">{workflowId}</p>
              </div>
            )}
          </>
        )}
        {tab === "Reasoning" && (
          <div className="ox-insight-block">
            <h4>Explainability trace</h4>
            <p>{result?.explainability_trace || "No trace available."}</p>
          </div>
        )}
        {tab === "Sources" && (
          <div className="ox-insight-block">
            <h4>Sources</h4>
            <ul>
              {(result?.ranked_references ?? result?.literature_references ?? [])
                .slice(0, 8)
                .map((r, i) => (
                  <li key={i}>
                    {r.title || "Untitled"}
                    {r.year ? ` (${r.year})` : ""}
                  </li>
                ))}
            </ul>
            {!result && <p className="ox-empty-hint">No sources indexed.</p>}
          </div>
        )}
        {tab === "Risks" && (
          <>
            {warnings.length === 0 && !result?.hallucination_report && (
              <p className="ox-empty-hint">No active risks reported.</p>
            )}
            {warnings.map((w, i) => (
              <div key={i} className={`ox-risk ${i === 0 ? "high" : ""}`}>
                {w}
              </div>
            ))}
            {result?.integrity_report && (
              <div className="ox-insight-block">
                <h4>Integrity report</h4>
                <p>{String(result.integrity_report).slice(0, 400)}</p>
              </div>
            )}
          </>
        )}
        {tab === "Memory" && (
          <div className="ox-insight-block">
            <h4>Memory layer</h4>
            <p>Status: {result ? "context attached" : "standby"}</p>
            {result?.semantic_consistency_signal && (
              <p style={{ marginTop: "0.5rem" }}>{result.semantic_consistency_signal}</p>
            )}
          </div>
        )}
        {tab === "Infrastructure" && (
          <>
            {services.map((s) => (
              <div key={s.key} className="ox-infra-row">
                <span>{s.label}</span>
                <span className={`health health-${s.status}`}>{s.status}</span>
              </div>
            ))}
          </>
        )}
        {tab === "Agents" && (
          <div className="ox-insight-block">
            <h4>Routed agents</h4>
            {routedAgents.length === 0 ? (
              <p className="ox-empty-hint">{loading ? "Assigning agents…" : "No agents routed yet."}</p>
            ) : (
              <ul>
                {routedAgents.map((a) => (
                  <li key={a}>{a}</li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </aside>
  );
}
